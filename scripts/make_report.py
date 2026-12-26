#!/usr/bin/env python3
"""Generate PORTING-REPORT.md — the full per-mod porting analysis."""
from __future__ import annotations

import json
import os

SRC_MC = "1.12.2"
TGT_MC = "26.1.2"


def load(path, default=None):
    try:
        return json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        return default


def main() -> int:
    inventory = load("inventory/mods.json", {"mods": []})
    candidates = load("mapping/candidates.json", {"results": []})
    verified = load("mapping/verified.json", {"results": {}})
    curated = load("mapping/curated.json", {"include": [], "exclude_auto_matches": []})
    index = load("dist/modrinth.index.json", {"files": [], "dependencies": {}})
    cf = load("mapping/cf_verified.json", {})

    by_source = {r["source_file"]: r for r in candidates["results"]}
    included = {i["from"]: i for i in curated["include"]}
    excluded = {e["slug"]: e["reason"] for e in curated["exclude_auto_matches"]}

    total = inventory.get("mod_count") or len(inventory["mods"])
    pack_mods = len(index.get("files", []))
    curated_slugs_all = {i["slug"] for i in curated["include"]}
    cf_new = {
        k: v for k, v in (cf or {}).items()
        if v.get("status") == "ok" and v.get("slug") not in curated_slugs_all
    }

    rows_ok, rows_none = [], []
    for mod in inventory["mods"]:
        src = mod["file"]
        if src in included:
            i = included[src]
            rows_ok.append((src, i["slug"], "порт" if i.get("kind") == "port" else "аналог"))
        else:
            res = by_source.get(src, {})
            note = "нет сборки под 26.1.2 на Modrinth"
            if res.get("match") and res["match"].get("slug") in excluded:
                note = "отброшено: " + excluded[res["match"]["slug"]]
            rows_none.append((src, note))

    lines = [
        "# Отчёт о переносе сборки Компота на Minecraft 26.1.2",
        "",
        f"*Сгенерировано автоматически: `scripts/make_report.py` по данным `inventory/` и `mapping/`.*",
        "",
        "## 1. Что такое Minecraft 26.1.2",
        "",
        "| Параметр | Значение |",
        "|---|---|",
        "| Полное имя | Java Edition 26.1.2 (дроп «Tiny Takeover», исправление) |",
        "| Дата выхода | 9 апреля 2026 |",
        "| Схема нумерации | с 2026 года `YY.D.H`: год, номер дропа, номер хотфикса |",
        "| Предыдущий релиз линейки | 26.1 (24 марта 2026), 26.1.1 (1 апреля 2026) |",
        "| Минимальная Java | **Java SE 25** (на Java 21 не запустится) |",
        "| Protocol version | 775 |",
        "| Data version | 4790 |",
        "| Формат ресурспаков | 84.0 |",
        "| Формат датапаков | 101.1 |",
        "| Совместимость с серверами | 26.1, 26.1.1, 26.1.2 |",
        "",
        "26.1.2 — это **хотфикс**, а не новый контентный дроп: правки чекбоксов интерфейса,"
        " подсказки в «пожаловаться на игрока» и закрытие эксплойта, позволявшего игрокам"
        " в режиме наблюдателя наносить урон. Модовая экосистема для него та же, что для 26.1.",
        "",
        "Важное следствие для сборки: вся цепочка «лаунчер → Java → моды → загрузчик» должна быть"
        " выставлена на 26.x. Рантайм Java 21 из старых сборок здесь просто не запустится.",
        "",
        "## 2. Что на самом деле лежит в присланном архиве",
        "",
        f"- файл: `Сборка Компота 9.2.zip`, 730 711 750 байт (≈697 MiB), изменён 8 марта 2026",
        f"- распакованный размер: ≈0.79 GB, {len(inventory['mods'])} jar-файлов в `mods/`,"
        f" 601 файл конфигов в `config/`, папка `Flan/` с контент-паками",
        f"- загрузчик: **Forge {SRC_MC}** (метаданные `mcmod.info` — так подписывались моды до 1.13)",
        f"- версия игры в модах: `{SRC_MC}` у подавляющего большинства jar-ов",
        "",
        f"То есть исходник — это сборка **{SRC_MC}**, а не 1.21.2. Это принципиально:"
        " между 1.12.2 и 26.x сменились загрузчик (Forge → Fabric), Java (8 → 25),"
        " рендер-пайплайн, система реестров, а главное — сами моды.",
        "",
        "## 3. Итог переноса",
        "",
        "| | количество |",
        "|---|---|",
        f"| модов в исходной сборке | {total} |",
        f"| перенесено на 26.1.2 Fabric | {len({i['slug'] for i in curated['include']}) + len(cf_new)} проектов"
        f" ({len({i['slug'] for i in curated['include']})} с Modrinth + {len(cf_new)} с CurseForge),"
        f" покрывают {len(rows_ok)} jar-ов исходника |",
        f"| модов в готовом пакете (с базой и зависимостями) | {pack_mods} |",
        f"| перенести нельзя | {total - len(rows_ok) - len(cf_new)} |",
        "",
        "### Почему нельзя перенести всё",
        "",
        "Мод для 1.12.2 — это Java-код против API Forge 1.12.2 и маппингов MCP. В 26.1.2 другой"
        " загрузчик, другие маппинги (Mojang mappings), другие реестры и рендер. «Портировать»"
        " такой мод можно только переписав его целиком, и делать это должен автор мода."
        " Поэтому переносятся либо официальные порты (их сделали авторы), либо современные"
        " аналоги с похожим геймплеем. Всё остальное остаётся на 1.12.2.",
        "",
        "### Категории, которые остались на 1.12.2",
        "",
        "| что | примеры из сборки | почему |",
        "|---|---|---|",
        "| Оружейные контент-паки Flan's Mod | `Flan's Mod`, `Modern Warfare`, `Titan`, `Simple Parts`, `Mecha Parts`, `Apocalypse`, `Zombie` | Flan's Mod мёртв; современная замена — Immersive Vehicles, но у неё самой пока нет сборки под 26.1.2 |",
        "| Технические гиганты | `Techguns`, `Galacticraft`, `HBM Nuclear Tech`, `IndustrialCraft 2`, `Immersive Engineering` (1.12-версия) | нет портов под 26.1.2 Fabric (IE и IC2 — Forge-моды) |",
        "| Мебель и декор 1.12.2 | `Decocraft` (5 вариантов), `BiblioCraft`, `LittleTiles`, `MalisisDoors`, `ArchitectureCraft`, `Blockcraftery`, `WallpaperCraft`, `Reeve's Furniture` | Decocraft портирован (взят), остальные — нет |",
        "| NPC и существа | `CustomNPCs`, `Mo'Creatures`-подобные, `SRParasites`, `Mowzie's Mobs`, `DoggyTalents`, `Metamorph` | нет сборок под 26.1.2 |",
        "| Оптимизаторы 1.12.2 | `FoamFix`, `Phosphor`, `VanillaFix`, `TexFix`, `Surge`, `BetterFPS`, `NotEnoughIDs`, `FastWorkbench` | архитектурно бессмысленны на 26.x — их задачи решают Fabric-моды из базы |",
        "| Библиотеки 1.12.2 | `iChunUtil`, `llibrary`, `Forgelin`, `AutoRegLib`, `CyclopsCore`, `Baubles`, `mcjtylib`, `LunatriusCore` | нужны только своим модам, которых на 26.x нет |",
        "| Разное мелкое | `Vending`, `vending-блок`, `SecretRooms`, `Trapcraft`, `SimplePlanes`, `PortalGun`, `WebDisplays` | частично заменено аналогами, частично не портировано |",
        "",
        "## 4. Что вошло в новый пакет",
        "",
        "База — модпак **Vulkan Optimization 26.1.2-6.2** (29 модов): VulkanMod 0.6.8 как рендер,"
        " плюс c2me, lithium, krypton, ferritecore, modernfix, moreculling, entityculling,"
        " badoptimizations, scalablelux, particle core, dynamic FPS, VMP, zoomify и т.д.",
        "",
        "Сверху добавлены перенесённые моды Компота и их обязательные зависимости"
        " (резолвятся рекурсивно через Modrinth API).",
        "",
        "## 5. Полная таблица по каждому моду сборки",
        "",
        "### ✅ Перенесено",
        "",
        "| # | исходный jar | проект на 26.1.2 | тип |",
        "|---|---|---|---|",
    ]
    for n, (src, slug, kind) in enumerate(sorted(rows_ok), 1):
        lines.append(f"| {n} | `{src}` | [{slug}](https://modrinth.com/mod/{slug}) | {kind} |")

    lines += [
        "",
        "### ❌ Перенести нельзя",
        "",
        "| # | исходный jar | причина |",
        "|---|---|---|",
    ]
    for n, (src, note) in enumerate(sorted(rows_none), 1):
        lines.append(f"| {n} | `{src}` | {note} |")

    # --- CurseForge -------------------------------------------------------
    if cf:
        ok_cf = {k: v for k, v in cf.items() if v.get("status") == "ok"}
        nt_cf = {k: v for k, v in cf.items() if v.get("status") == "no_target_build"}
        nf_cf = {k: v for k, v in cf.items() if v.get("status") == "not_found"}
        curated_slugs = {i["slug"] for i in curated["include"]}
        new_cf = {k: v for k, v in ok_cf.items() if v.get("slug") not in curated_slugs}
        lines += [
            "",
            "## 5b. Проверка на CurseForge",
            "",
            "CurseForge не отдаёт поиск без ключа API, поэтому проверка шла через публичный",
            "`api.cfwidget.com`: для каждого кандидата берётся полный список файлов проекта с",
            "тегами версии и загрузчика. Хэши jar-ов считаются скачиванием на раннере.",
            "",
            f"- кандидатов проверено: **{len(cf)}**",
            f"- есть файл с тегами `26.1.2` + `Fabric`: **{len(ok_cf)}**",
            f"- проект есть, но сборки под 26.1.2 нет: **{len(nt_cf)}**",
            f"- проект не найден по слагу: **{len(nf_cf)}**",
            f"- из них реально новых для пакета: **{len(new_cf)}**",
            "",
            "| мод Компота | CurseForge | итог |",
            "|---|---|---|",
        ]
        for k, v in cf.items():
            title = v.get("title") or "—"
            slug = v.get("slug")
            link = f"[{title}](https://www.curseforge.com/minecraft/mc-mods/{slug})" if slug else title
            status = {"ok": "✅ файл под 26.1.2 Fabric есть", "no_target_build": "❌ только другие версии/загрузчики",
                      "not_found": "❌ проект не найден по слагу"}.get(v.get("status"), v.get("status"))
            if v.get("status") == "ok" and slug in curated_slugs:
                status += " (уже взят с Modrinth)"
            lines.append(f"| {k} | {link} | {status} |")

    lines += [
        "",
        "## 6. Производительность",
        "",
        "Что даёт максимум FPS на 26.1.2:",
        "",
        "1. **VulkanMod** вместо OpenGL — снимает узкое место драйвера OpenGL, на интегрированной"
        " графике и старых GPU прирост кратный; требует драйвер с Vulkan 1.2+.",
        "2. **c2me + lithium + krypton + ferritecore + modernfix + ScalableLux** — прогрев чанков,"
        " серверная логика, сеть, память, загрузка, освещение.",
        "3. **moreculling + entityculling + particle core + badoptimizations** — отсечение"
        " невидимой геометрии и частиц.",
        "4. **VMP** (very many players) — оптимизация под большое количество сущностей/игроков.",
        "5. Java 25 (G1GC) и выделение памяти: 4–8 GB, `-XX:+UseG1GC`.",
        "",
        "Чего в пакете заведомо нет и почему:",
        "",
        "- **OptiFine** — несовместим с VulkanMod и в принципе не нужен;",
        "- **Sodium/Iris/Embeddium** — заменяют тот же рендер-слой, что и VulkanMod, вместе не работают;",
        "- шейдеры Iris в VulkanMod не подключаются (у него свой путь рендера).",
        "",
        "## 7. Установка",
        "",
        "1. Скачать `dist/kompot-9.3-26.1.2-v1.mrpack` из репозитория.",
        "2. Открыть Modrinth App / Prism Launcher / ATLauncher → «Импорт» → выбрать файл.",
        "3. Лаунчер сам скачает моды по ссылкам Modrinth CDN и поставит Fabric.",
        "4. Проверить, что в лаунчере выбран **Java 25** (или новее).",
        "5. Запускать профиль.",
        "",
        "## 8. Как обновлять",
        "",
        "Всё воспроизводимо через GitHub Actions:",
        "",
        "| воркфлоу | что делает |",
        "|---|---|",
        "| `01-inventory.yml` | скачивает исходную сборку с Google Drive, снимает инвентарь модов |",
        "| `02-resolve.yml` | сопоставляет каждый мод сборки с Modrinth под 26.1.2 Fabric |",
        "| `03-verify.yml` | проверяет вручную предложенные аналоги (`mapping/proposals.tsv`) |",
        "| `04-build.yml` | собирает `.mrpack` из базы + `mapping/curated.json`, тянет зависимости |",
        "| `05-update.yml` | по расписанию/вручную пересобирает пак на свежие версии модов |",
        "",
        "Чтобы обновить сборку — запустить `05 · Update pack` (или дождаться недельного cron).",
        "Чтобы добавить/убрать мод — править `mapping/curated.json`.",
        "",
    ]
    open("PORTING-REPORT.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"PORTING-REPORT.md: {len(rows_ok)} ported, {len(rows_none)} not portable, pack={pack_mods}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
