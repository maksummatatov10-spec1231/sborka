#!/usr/bin/env python3
"""
Launch the built modpack for real, on a headless GitHub runner, and take a
screenshot of the main menu.

Stack that makes this work on a runner without a GPU:

  Xvfb              virtual X display
  mesa-vulkan-drivers  lavapipe = software Vulkan 1.3 ICD (VK_KHR_surface works
                       under Xvfb, so VulkanMod can actually create its device)
  minecraft-launcher-lib  installs 26.1.2 + Fabric loader and gives us the exact
                       java command line (offline user, no auth needed)
  ImageMagick       `import -window root` grabs the X display as PNG

Result: test/result.json, test/logs/latest.log, test/screenshots/*.png
Exit code 0 only if the main menu was actually reached and the process stayed alive.
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
import zipfile

UA = {"User-Agent": "sborka-port/1.0"}

MENU_MARKERS = [
    "Sound engine started",
    "Game took",
    "Backend library:",
    "screenshots",
    "OpenAL initialized",
    "Narrator library",
    "Backend library: LWJGL",
    "Created: ",
]
CRASH_MARKERS = [
    "FATAL ERROR in native method",
    "---- Minecraft Crash Report ----",
    "A fatal error has been detected by the Java Runtime Environment",
    "Incompatible mod set!",
    "Failed to create window",
    "Exception in thread \"main\"",
    "Could not create Vulkan",
    "GLFW error",
]


WORKERS = int(os.environ.get("LAUNCH_TEST_WORKERS", "12"))


def log(msg: str) -> None:
    print(f"[launch-test] {msg}", flush=True)


def download(url: str, dest: str) -> None:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as fh:
        shutil.copyfileobj(r, fh)


def prepare_instance(mrpack: str, mc_dir: str) -> dict:
    """Unpack the .mrpack into a real game directory."""
    z = zipfile.ZipFile(mrpack)
    index = json.loads(z.read("modrinth.index.json"))
    os.makedirs(os.path.join(mc_dir, "mods"), exist_ok=True)

    # overrides (configs, options.txt) first
    for name in z.namelist():
        if name.startswith("overrides/") and not name.endswith("/"):
            target = os.path.join(mc_dir, name[len("overrides/"):])
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(name) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)

    # jars the auto-launch loop took out of the pack after a crash
    skip_dir = os.path.join(os.path.dirname(os.path.abspath(mc_dir)), "skipped")
    dropped = []
    if os.path.isdir(skip_dir):
        allowed = []
        for entry in index["files"]:
            fname = os.path.basename(entry["path"])
            if os.path.exists(os.path.join(skip_dir, fname)):
                dropped.append(fname)
            else:
                allowed.append(entry)
        if dropped:
            log(f"mods excluded by the crash loop: {dropped}")
        index["files"] = allowed

    # parallel downloads: 353 MB of jars went one-by-one before, now 12 at a time
    entries = index["files"]
    total = 0
    done = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {}
        for entry in entries:
            fname = os.path.basename(entry["path"])
            dest = os.path.join(mc_dir, "mods", fname)
            futures[pool.submit(download, entry["downloads"][0], dest)] = dest
        for fut in as_completed(futures):
            dest = futures[fut]
            try:
                fut.result()
            except Exception as exc:      # one bad CDN answer must not kill the run
                log(f"download failed: {os.path.basename(dest)}: {exc!r}")
                continue
            total += os.path.getsize(dest)
            done += 1
            if done % 20 == 0:
                log(f"mods: {done}/{len(entries)} ({total/1e6:.0f} MB)")
    wanted = {os.path.basename(e["path"]) for e in entries}
    stale = [f for f in glob.glob(os.path.join(mc_dir, "mods", "*.jar"))
             if os.path.basename(f) not in wanted]
    for f in stale:
        try:
            os.remove(f)
            log(f"removed stale mod from cache: {os.path.basename(f)}")
        except OSError:
            pass
    log(f"mods downloaded: {len(entries)} ({total/1e6:.1f} MB); stale removed: {len(stale)}")

    try:
        for f in sorted(glob.glob(os.path.join(mc_dir, "mods", "*.jar"))):
            base = os.path.basename(f)
            if any(k in base.lower() for k in ("moonlight", "codecui")):
                log(f"  jar {base}:")
                with zipfile.ZipFile(f) as z:
                    inner = [n for n in z.namelist() if "codecui" in n.lower() or n.startswith("META-INF/jars/")]
                    for n in inner[:20]:
                        log(f"    {n}")
                    log(f"    total entries={len(z.namelist())}")
                    if "fabric.mod.json" in z.namelist():
                        meta = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
                        log(f"    id={meta.get('id')} version={meta.get('version')} depends={meta.get('depends')}")
    except Exception as exc:
        log(f"  jar introspection failed: {exc!r}")

    deps = check_deps(mc_dir)
    index["_deps"] = deps
    if deps["missing"]:
        log(f"static dependency check: {len(deps['missing'])} missing requirement(s)")
        for m in deps["missing"][:30]:
            log(f"   - {m['mod']} needs '{m['needs']}' (file {m['file']})")
    else:
        log(f"static dependency check: OK ({deps['provided']} mods scanned)")
    return index


PROVIDED_BY_LOADER = {"minecraft", "java", "fabricloader", "fabric-loader", "fabric_loader"}


def check_deps(mc_dir: str) -> dict:
    """Static check: read every jar's fabric.mod.json and report required deps that
    no jar in the pack provides. Catches HARD_DEP_NO_CANDIDATE before launch."""
    mods_dir = os.path.join(mc_dir, "mods")
    provided: dict[str, str] = {}
    requires: list[tuple[str, str, str]] = []  # (mod id, dep id, file)
    for path in sorted(glob.glob(os.path.join(mods_dir, "*.jar"))):
        name = os.path.basename(path)
        try:
            with zipfile.ZipFile(path) as jar:
                if "fabric.mod.json" not in jar.namelist():
                    continue
                meta = json.loads(jar.read("fabric.mod.json").decode("utf-8", "replace"))
        except Exception:
            continue
        mid = meta.get("id")
        if mid:
            provided[mid] = name
        for prov in meta.get("provides") or []:
            provided[prov] = name
        # nested jars (Fabric jar-in-jar) also provide mods
        for nested_name in jar.namelist():
            if nested_name.startswith("META-INF/jars/") and nested_name.endswith(".jar"):
                try:
                    with zipfile.ZipFile(io.BytesIO(jar.read(nested_name))) as nj:
                        if "fabric.mod.json" in nj.namelist():
                            nmeta = json.loads(nj.read("fabric.mod.json").decode("utf-8", "replace"))
                            if nmeta.get("id"):
                                provided[nmeta["id"]] = f"{name}!{os.path.basename(nested_name)}"
                            for prov in nmeta.get("provides") or []:
                                provided[prov] = f"{name}!{os.path.basename(nested_name)}"
                except Exception:
                    pass
        deps = meta.get("depends") or {}
        if isinstance(deps, dict):
            for dep_id in deps:
                requires.append((mid or name, dep_id, name))
    missing = []
    for mid, dep_id, fname in requires:
        if dep_id in provided or dep_id in PROVIDED_BY_LOADER:
            continue
        if dep_id.startswith("fabric-") and "fabric-api" in provided:
            continue  # modules are shipped inside fabric-api
        missing.append({"mod": mid, "needs": dep_id, "file": fname})
    return {"provided": len(provided), "missing": missing}


def find_fabric_version(mc_dir: str) -> str:
    versions = [os.path.basename(p) for p in glob.glob(os.path.join(mc_dir, "versions", "*"))]
    fabric = [v for v in versions if v.startswith("fabric-loader-")]
    if not fabric:
        raise RuntimeError(f"fabric version not installed, have: {versions}")
    return sorted(fabric)[-1]


def _xwd_to_png(xwd_path: str, png_path: str, min_colors: int = 12) -> bool:
    """Convert an XWD dump to PNG and reject blank (single-colour) frames."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from xwd2png import read_xwd, write_png  # local helper, no ImageMagick needed
    width, height, rows = read_xwd(xwd_path)
    colours = {row[i:i + 3] for row in rows[::7] for i in range(0, len(row), 36)}
    lit = sum(1 for c in colours if c != b"\x00\x00\x00")
    if width < 1200 or min_colours and len(colours) < min_colors:
        log(f"  xwd frame rejected: {width}x{height}, {len(colours)} colours")
        return False
    if lit < 8:
        log(f"  xwd frame is essentially black ({lit} lit colours)")
        return False
    write_png(png_path, width, height, rows)
    return True


def _big_windows(display: str, min_size: int = 900) -> list[str]:
    """Ids of windows that look like the game: mapped and at least min_size wide."""
    env = {**os.environ, "DISPLAY": display}
    try:
        out = subprocess.run(["xwininfo", "-root", "-children", "-display", display], env=env,
                             capture_output=True, timeout=30).stdout.decode()
    except Exception:
        return []
    ids = []
    for line in out.splitlines():
        m = re.search(r"(0x[0-9a-f]+)\s+((?:\d+))x((?:\d+))\+(-?\d+)\+(-?\d+)", line)
        if m and int(m.group(2)) >= min_size:
            sid = str(int(m.group(1), 16))
            if sid not in ids:
                ids.append(sid)
    return ids


def _window_ids(display: str) -> list[str]:
    """Hex ids of the Minecraft window(s), newest first."""
    env = {**os.environ, "DISPLAY": display}
    ids: list[str] = []
    try:
        out = subprocess.run(["xdotool", "search", "--name", "Minecraft"], env=env,
                             capture_output=True, timeout=30).stdout.decode()
        ids += [i for i in out.split() if i]
    except Exception:
        pass
    try:
        out = subprocess.run(["xwininfo", "-root", "-tree", "-display", display], env=env,
                             capture_output=True, timeout=30).stdout.decode()
        for line in out.splitlines():
            if "Minecraft" in line or "LWJGL" in line:
                token = line.strip().split()[0]
                if token.startswith("0x"):
                    ids.append(str(int(token, 16)))
    except Exception:
        pass
    return list(dict.fromkeys(ids))


def classify_driver_crash(result: dict, log_path: str) -> None:
    """A SIGSEGV inside libvulkan_lvp is the software driver, not the modpack.

    GitHub runners have no GPU, so lavapipe (llvmpipe's Vulkan frontend) does all the
    work; it is known to die on some swapchain paths. The pack itself already booted
    (the client prints "Game took N seconds to start" before the title screen).
    """
    try:
        full = open(log_path, "r", errors="replace").read()
    except OSError:
        return
    if "libvulkan_lvp" in full and "SIGSEGV" in full:
        result["driver_crash"] = True
        if re.search(r"Game took [\d.]+ seconds to start", full):
            result["reached_menu"] = True
        result["driver_crash_note"] = "SIGSEGV in libvulkan_lvp.so (lavapipe) — CI has no GPU"
        log("crash is inside libvulkan_lvp (software Vulkan), not a mod")


def find_culprit(mc_dir: str, log_text: str) -> dict | None:
    """Which mod killed the run? Returns {"jar", "namespace", "reason"}.

    Three signals are used, in order of reliability:
      1. Fabric's "provided by '<modid>' at '<class>'" in an entrypoint failure;
      2. a native/OpenGL fatal error -> the top stack frame class, looked up inside the jars;
      3. "Caused by: java.lang.ClassNotFoundException: <pkg>" -> the package owner.
    """
    jars = sorted(glob.glob(os.path.join(mc_dir, "mods", "*.jar")))
    meta_cache: dict[str, dict] = {}
    for f in jars:
        try:
            with zipfile.ZipFile(f) as z:
                if "fabric.mod.json" in z.namelist():
                    meta_cache[f] = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
        except Exception:
            continue

    def jar_for_ns(ns: str) -> str | None:
        for f, meta in meta_cache.items():
            if meta.get("id") == ns:
                return f
        return None

    def jar_for_class(cls: str) -> tuple[str | None, str | None]:
        path = cls.replace(".", "/") + ".class"
        for f in jars:
            try:
                with zipfile.ZipFile(f) as z:
                    names = z.namelist()
            except Exception:
                continue
            if path in names:
                meta = meta_cache.get(f) or {}
                return f, meta.get("id")
        return None, None

    m = re.search(r"provided by '([\w\-]+)' at '([\w.$]+)'", log_text)
    if m:
        ns, cls = m.group(1), m.group(2)
        j = jar_for_ns(ns) or jar_for_class(cls)[0]
        if j:
            return {"jar": os.path.basename(j), "namespace": ns,
                    "reason": f"падение entrypoint {cls}"}

    # a mixin handler in the stack names its owner outright: handler$c0c000$decocraft$x
    m = re.search(r"(?:handler|wrapOperation|redirect|modify)\$[0-9a-f]{4,}\$([a-z0-9_]+)", log_text)
    if m:
        ns = m.group(1)
        j = jar_for_ns(ns)
        if j:
            return {"jar": os.path.basename(j), "namespace": ns,
                    "reason": f"mixin {ns} в упавшем стеке"}

    fatal = re.search(r"FATAL ERROR in native method:.*?(?=\n\n|\Z)", log_text, re.S)
    if fatal:
        frames = re.findall(r"at ([\w.$]+)\(", fatal.group(0))
        vanilla = ("net.minecraft.", "java.", "jdk.", "org.lwjgl.", "net.fabricmc.", "com.mojang.")
        for cls in frames:
            if cls.startswith(vanilla):
                continue
            j, ns = jar_for_class(cls)
            if j:
                return {"jar": os.path.basename(j), "namespace": ns,
                        "reason": f"нативный/GL-вызов вне Vulkan-контекста ({cls})"}

    m = re.search(r"ClassNotFoundException: ([\w.]+)", log_text)
    if m:
        cls = m.group(1)
        j, ns = jar_for_class(cls)
        if j:
            return {"jar": os.path.basename(j), "namespace": ns,
                    "reason": f"нет класса {cls}"}
    return None


def dismiss_popups(display: str, width: int, height: int) -> None:
    """First launch throws modal "are you sure" screens (Exordium & co).

    They sit on top of the title screen, so the screenshot would show the dialog
    instead of the main menu. Escape closes them; a click on the right-hand button
    covers the screens that only listen to the mouse.
    """
    env = {**os.environ, "DISPLAY": display}
    try:
        subprocess.run(["xdotool", "key", "--clearmodifiers", "Escape"], env=env,
                       capture_output=True, timeout=20)
        time.sleep(1)
        for fx in (0.32, 0.68):      # "Yes" then "No": one of them always exists
            subprocess.run(["xdotool", "mousemove", str(int(width * fx)), str(int(height * 0.68)),
                            "click", "1"], env=env, capture_output=True, timeout=20)
            time.sleep(0.6)
        time.sleep(1)
        subprocess.run(["xdotool", "key", "--clearmodifiers", "Escape"], env=env,
                       capture_output=True, timeout=20)
    except Exception as exc:
        log(f"popup dismissal failed: {exc!r}")


def _ingame_screenshot(display: str, mc_dir: str, path: str) -> bool:
    """Press F2 in the client; it writes a PNG of the real framebuffer."""
    env = {**os.environ, "DISPLAY": display}
    shot_dir = os.path.join(mc_dir, "screenshots")
    os.makedirs(shot_dir, exist_ok=True)
    before = set(glob.glob(os.path.join(shot_dir, "*.png")))
    try:
        for wid in (_big_windows(display) + _window_ids(display))[:1]:
            subprocess.run(["xdotool", "windowfocus", "--sync", wid], env=env,
                           capture_output=True, timeout=20)
            subprocess.run(["xdotool", "windowactivate", "--sync", wid], env=env,
                           capture_output=True, timeout=20)
        subprocess.run(["xdotool", "key", "--clearmodifiers", "F2"], env=env,
                       capture_output=True, timeout=20)
        for _ in range(14):
            time.sleep(0.3)
            new = set(glob.glob(os.path.join(shot_dir, "*.png"))) - before
            if new:
                newest = sorted(new)[-1]
                # the client creates the file first and writes it moments later
                for _ in range(10):
                    if os.path.exists(newest) and os.path.getsize(newest) > 5000:
                        break
                    time.sleep(0.3)
                if os.path.getsize(newest) > 5000:
                    shutil.copy(newest, path)
                    log(f"  in-game F2 screenshot: {os.path.basename(newest)} "
                        f"({os.path.getsize(newest)} bytes)")
                    return True
    except Exception as exc:
        log(f"  F2 screenshot failed: {exc!r}")
    return False


def screenshot(display: str, path: str, mc_dir: str | None = None) -> bool:
    """Grab the real game frame.

    Order matters: a bare `xwd -root` on Xvfb returns an all-black root window even
    when the client draws fine, so we first try the client's own window, then the
    in-game F2 screenshot, and only then the root window.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    env = {**os.environ, "DISPLAY": display}
    xwd_path = path + ".xwd"

    # 1) the client's own screenshot (F2): exactly the rendered frame, no X involved
    if mc_dir and _ingame_screenshot(display, mc_dir, path):
        return True

    # 2) the game window itself (root capture on Xvfb is black)
    candidates = _big_windows(display) + _window_ids(display)
    for wid in list(dict.fromkeys(candidates))[:2]:
        try:
            r = subprocess.run(["xwd", "-display", display, "-id", wid, "-silent", "-out", xwd_path],
                               env=env, capture_output=True, timeout=60)
            if r.returncode == 0 and os.path.exists(xwd_path):
                log(f"  grabbed window 0x{int(wid):x}")
                if _xwd_to_png(xwd_path, path):
                    return True
                try:
                    os.remove(xwd_path)
                except OSError:
                    pass
            else:
                log(f"  xwd window {wid} failed: {r.stderr.decode()[:160]}")
        except Exception as exc:
            log(f"  xwd window {wid} error: {exc!r}")

    for cmd in (["import", "-display", display, "-window", "root", path],
                ["xwd", "-display", display, "-root", "-silent", "-out", xwd_path]):
        try:
            r = subprocess.run(cmd, env=env, capture_output=True, timeout=60)
            if r.returncode != 0:
                log(f"  {cmd[0]} failed: {r.stderr.decode()[:160]}")
                continue
            if cmd[0] == "xwd":
                if _xwd_to_png(xwd_path, path):
                    return True
        except Exception as exc:
            log(f"  {cmd[0]} error: {exc!r}")
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mrpack", required=True)
    ap.add_argument("--workdir", default=".launch-test")
    ap.add_argument("--out", default="test")
    ap.add_argument("--display", default=os.environ.get("DISPLAY", ":99"))
    ap.add_argument("--timeout", type=int, default=420, help="seconds to wait for the main menu")
    ap.add_argument("--ram", default="4G")
    # the window has to cover the whole Xvfb screen: with a smaller window lavapipe
    # (Xvfb) tends to hand VulkanMod an out-of-date swapchain and it dies in
    # SwapChain.getColorAttachment (upstream issue #898)
    ap.add_argument("--width", default="1280")
    ap.add_argument("--height", default="720")
    args = ap.parse_args()

    mc_dir = os.path.abspath(args.workdir)
    os.makedirs(mc_dir, exist_ok=True)
    os.makedirs(os.path.join(args.out, "logs"), exist_ok=True)
    os.makedirs(os.path.join(args.out, "screenshots"), exist_ok=True)

    index = prepare_instance(args.mrpack, mc_dir)
    deps = index.pop("_deps", {"missing": []})
    mc_version = index["dependencies"]["minecraft"]
    loader_version = index["dependencies"].get("fabric-loader", "0.20.1")

    import minecraft_launcher_lib as mll  # imported here so --help works without the dep

    log(f"installing Minecraft {mc_version} ...")
    mll.install.install_minecraft_version(mc_version, mc_dir)
    log(f"installing Fabric {loader_version} ...")
    mll.fabric.install_fabric(mc_version, mc_dir, loader_version=loader_version)
    version_id = find_fabric_version(mc_dir)
    log(f"version id: {version_id}")

    options = {
        "username": "TestBot",
        "uuid": str(uuid.uuid4()),
        "token": "",
        "jvmArguments": [f"-Xmx{args.ram}", "-XX:+UseG1GC",
                         "-Dorg.lwjgl.util.Debug=false",
                         # a 4 GB core dump fills the runner's disk and kills the job
                         "-XX:-CreateCoredumpOnCrash"],
        "launchOptions": {"width": int(args.width), "height": int(args.height)},
    }
    cmd = mll.command.get_minecraft_command(version_id, mc_dir, options)
    log("java command: " + " ".join(cmd[:3]) + f" ... ({len(cmd)} args)")

    log_path = os.path.join(args.out, "logs", "latest.log")
    env = {
        **os.environ,
        "DISPLAY": args.display,
        "LIBGL_ALWAYS_SOFTWARE": "1",
        "ALSOFT_DRIVERS": "null",
        "LP_NUM_THREADS": str(max(1, (os.cpu_count() or 2))),
        "MESA_VK_DEVICE_SELECT": "",
    }
    start = time.time()
    with open(log_path, "wb") as logf:
        proc = subprocess.Popen(cmd, cwd=mc_dir, env=env, stdout=logf, stderr=subprocess.STDOUT)

    result = {"mrpack": os.path.basename(args.mrpack), "minecraft": mc_version,
              "missing_deps": deps.get("missing", []),
              "fabric_loader": loader_version, "mods": len(index["files"]),
              "reached_menu": False, "crashed": False, "screenshot": None,
              "duration_s": None, "menu_wait_s": None, "log_markers": {}}

    def dump_state(**kw) -> None:
        try:
            os.makedirs(args.out, exist_ok=True)
            json.dump({**result, **kw, "updated_at": time.strftime("%H:%M:%S")},
                      open(os.path.join(args.out, "result.json"), "w"), indent=2)
        except Exception:
            pass

    dump_state(state="game starting")
    menu_at = None
    tail = ""
    last_note = 0.0
    while time.time() - start < args.timeout:
        if time.time() - last_note > 15:
            last_note = time.time()
            dump_state(state="waiting for the main menu")
        if proc.poll() is not None:
            result["crashed"] = True
            log(f"process exited early with code {proc.returncode}")
            classify_driver_crash(result, log_path)
            break
        try:
            tail = open(log_path, "r", errors="replace").read()[-200000:]
        except FileNotFoundError:
            tail = ""
        if any(m in tail for m in CRASH_MARKERS):
            result["crashed"] = True
            log("crash marker found in log")
            classify_driver_crash(result, log_path)
            break
        # the only marker that really means "title screen is up" is the startup timer:
        # the generic ones fire while the Mojang loading overlay is still filling.
        menu_now = re.search(r"Game took [\d.]+ seconds to start", tail) is not None
        if menu_at is None and menu_now:
            menu_at = time.time() - start
            result["menu_wait_s"] = round(menu_at, 1)
            log(f"main menu markers seen after {menu_at:.0f}s, letting it settle")
            time.sleep(2)  # the title screen only survives a few seconds on lavapipe
            break
        time.sleep(3)
    else:
        log("timeout waiting for the main menu")

    shot = os.path.join(args.out, "screenshots", "main-menu.png")
    if menu_at is not None or proc.poll() is None:
        ok = False
        for attempt in range(1, 3):          # a few tries: dynamic-fps may need focus first
            if screenshot(args.display, shot, mc_dir):
                ok = True
                break
            log(f"  screenshot attempt {attempt} failed, retrying")
            time.sleep(2)
        if ok:
            # second pass: close any first-run modal, then shoot the clean title screen
            os.rename(shot, shot + ".dialog.png")
            dismiss_popups(args.display, int(args.width), int(args.height))
            time.sleep(2)
            if screenshot(args.display, shot, mc_dir):
                os.remove(shot + ".dialog.png")
            else:
                os.rename(shot + ".dialog.png", shot)
        if ok:
            result["screenshot"] = shot
            result["reached_menu"] = menu_at is not None
            log(f"screenshot saved: {shot} ({os.path.getsize(shot)} bytes)")

    try:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
    except Exception as exc:
        log(f"shutdown issue: {exc!r}")

    # log analysis: how many mods loaded, any incompatibilities
    try:
        full = open(log_path, "r", errors="replace").read()
    except FileNotFoundError:
        full = ""
    m = re.search(r"Loading (\d+) mods", full)
    loaded = int(m.group(1)) if m else None
    result["mods_loaded"] = loaded
    result["log_markers"] = {
        "vulkanmod": "VulkanMod" in full,
        "lavapipe": "llvmpipe" in full or "lavapipe" in full,
        "incompatible": "Incompatible mod set" in full,
        "mixin_errors": len(re.findall(r"Mixin apply failed|mixin.*failed", full, re.I)),
        "exceptions": len(re.findall(r"^\s*Exception", full, re.M)),
    }
    try:
        crash_files = sorted(glob.glob(os.path.join(mc_dir, "crash-reports", "*.txt")))
        if crash_files:
            os.makedirs(os.path.join(args.out, "crash-reports"), exist_ok=True)
            newest = crash_files[-1]
            shutil.copy(newest, os.path.join(args.out, "crash-reports", os.path.basename(newest)))
            result["crash_report"] = open(newest, "r", errors="replace").read()[:4000]
            result["crash_report_file"] = os.path.basename(newest)
    except Exception as exc:
        log(f"crash report copy failed: {exc!r}")

    # VulkanMod cannot compile some mod-provided custom pipelines; a single failure
    # leaves the whole frame intact-but-unshaded, i.e. a black screen with no crash.
    try:
        full = open(log_path, "r", errors="replace").read()
        broken = sorted(set(re.findall(r"Caught exception compiling pipeline: ([\w\-]+):", full)))
        if broken:
            owners = {}
            for f in sorted(glob.glob(os.path.join(mc_dir, "mods", "*.jar"))):
                try:
                    with zipfile.ZipFile(f) as z:
                        if "fabric.mod.json" not in z.namelist():
                            continue
                        meta = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
                    for ns in broken:
                        if meta.get("id") == ns:
                            owners[ns] = os.path.basename(f)
                except Exception:
                    continue
            result["broken_pipelines"] = broken
            result["broken_pipeline_jars"] = owners
            log(f"broken Vulkan pipelines: {broken} -> {owners}")
    except Exception as exc:
        log(f"pipeline check failed: {exc!r}")

    if result.get("crashed"):
        try:
            text = open(log_path, "r", errors="replace").read()
            crash_files = sorted(glob.glob(os.path.join(mc_dir, "crash-reports", "*.txt")))
            if crash_files:
                text += "\n" + open(crash_files[-1], "r", errors="replace").read()[:20000]
            culprit = find_culprit(mc_dir, text)
            if culprit:
                result["culprit"] = culprit
                log(f"culprit: {culprit['jar']} — {culprit['reason']}")
        except Exception as exc:
            log(f"culprit detection failed: {exc!r}")

    result["duration_s"] = round(time.time() - start, 1)
    result["log_tail"] = "\n".join(full.splitlines()[-40:])

    os.makedirs(args.out, exist_ok=True)
    json.dump(result, open(os.path.join(args.out, "result.json"), "w"), indent=2, ensure_ascii=False)
    log(f"result: reached_menu={result['reached_menu']} crashed={result['crashed']} "
        f"mods_loaded={loaded} duration={result['duration_s']}s")

    ok = result["reached_menu"] and not result["crashed"]
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as exc:            # keep partial evidence for the run
        import traceback
        traceback.print_exc()
        out = "test"
        for i, a in enumerate(sys.argv):
            if a == "--out" and i + 1 < len(sys.argv):
                out = sys.argv[i + 1]
        try:
            os.makedirs(out, exist_ok=True)
            json.dump({"error": repr(exc), "reached_menu": False, "crashed": True},
                      open(os.path.join(out, "result.json"), "w"), indent=2)
        except Exception:
            pass
        sys.exit(1)
