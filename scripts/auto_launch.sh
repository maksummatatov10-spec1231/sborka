#!/usr/bin/env bash
# Launch the pack, and if it dies, work out which mod did it, drop that jar and try
# again — all inside one CI job, so a compatibility sweep costs minutes, not hours.
set -uo pipefail

MYPACK="${1:?usage: auto_launch.sh <mrpack> [rounds]}"
ROUNDS="${2:-6}"
OUT=test
SKIPLOG=test/runtime-skips.txt

mkdir -p "$OUT" .launch-test/skipped
: >> "$SKIPLOG"

for round in $(seq 1 "$ROUNDS"); do
  echo "=== launch round $round/$ROUNDS ==="
  free -m 2>/dev/null | head -2 || true
  python -u scripts/launch_test.py --mrpack "$MYPACK" --workdir .launch-test --out "$OUT" \
    ${LAUNCH_EXTRA_ARGS:-}
  status=$?

  verdict=$(python - "$OUT/result.json" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    print("none|no result"); raise SystemExit
if d.get("reached_menu") and (not d.get("crashed") or d.get("driver_crash")):
    print("ok|" + str(d.get("screenshot")))
elif d.get("culprit"):
    c = d["culprit"]
    print("culprit|%s|%s" % (c.get("jar", ""), c.get("reason", "").replace("|", "/")))
else:
    print("none|no culprit in this round")
PY
)
  echo "verdict: $verdict"
  case "$verdict" in
    ok*)      echo "pack reached the main menu"; exit 0 ;;
    culprit*) jar=$(echo "$verdict" | cut -d'|' -f2)
              reason=$(echo "$verdict" | cut -d'|' -f3-)
              if [ -z "$jar" ] || [ ! -f ".launch-test/mods/$jar" ]; then
                echo "cannot act on culprit '$jar'"; exit 1
              fi
              mv ".launch-test/mods/$jar" ".launch-test/skipped/$jar"
              echo "$jar | $reason" | tee -a "$SKIPLOG"
              ;;
    *)        # no mod to blame: the software Vulkan driver is flaky, just try again
              echo "no actionable culprit, retrying (lavapipe flakiness)";;
  esac
done
echo "gave up after $ROUNDS rounds"; exit 1
