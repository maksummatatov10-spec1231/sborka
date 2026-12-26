# Гайд по контенту сборки

Как устроен перенос, как добавить или убрать мод и как обновлять сборку, когда авторы
выпускают порты под 26.1.2.

---

## 1. Логика переноса

Мод из сборки Компота (1.12.2 Forge) попадает в новый пакет только если выполнено одно из:

| тип | что это | пример |
|---|---|---|
| **порт** | тот же мод, переписанный автором под 26.1.2 Fabric | Decocraft → `decocraft-4.0.5-26.1.x-fabric` |
| **аналог** | другой мод с близкой механикой | MrCrayfish's Furniture → Macaw's Furniture |
| **замена контента** | мод, который закрывает целую категорию из исходника | Immersive Vehicles (нет под 26.1.2) → BuildCraft Redux + Macaw's + Supplementaries |

Всё остальное остаётся на 1.12.2. Причина всегда одна из двух:

1. у мода нет сборки под 26.1.2 **ни на Modrinth, ни на CurseForge**;
2. сборка есть, но под другой загрузчик (Forge/NeoForge) — они несовместимы с Fabric-паком.

Проверяется автоматически воркфлоу `02` (Modrinth) и `06` (CurseForge), результаты лежат в
`mapping/candidates.json` и `mapping/cf_verified.json`.

---

## 2. Как добавить мод с Modrinth

1. Найти слаг мода: `https://modrinth.com/mod/<slug>`.
2. Открыть `mapping/curated.json` и добавить запись в `include`:

```json
{ "slug": "waystones", "kind": "analogue", "from": "xpteleporters-1.12.2-2.0.2.jar" }
```

- `kind`: `port` или `analogue` (влияет только на подпись в отчётах);
- `from`: откуда взялся мод — исходный jar Компота или описание, что заменяем.

3. Запустить воркфлоу **04 · Build ported modpack**. Он возьмёт новейшую версию под
   `26.1.2` + `fabric`, рекурсивно подтянет обязательные зависимости и пересоберёт `.mrpack`.

## 3. Как добавить мод с CurseForge

1. Найти слаг: `https://www.curseforge.com/minecraft/mc-mods/<slug>`.
2. Добавить строку в `mapping/cf_candidates.tsv`:

```
Название мода	curseforge-slug
```

3. Запустить **06 · Resolve on CurseForge** — он проверит, есть ли файл с тегами `26.1.2` +
   `Fabric`, скачает его на раннере и посчитает sha1/sha512 (обязательны для `.mrpack`).
4. Запустить **04 · Build ported modpack** — найденные моды автоматически попадут в пакет
   (если такого слага ещё нет среди Modrinth-модов).

## 4. Как убрать мод

- Modrinth: удалить запись из `include` в `mapping/curated.json`.
- CurseForge: удалить строку из `mapping/cf_candidates.tsv` **и** перезапустить `06`, чтобы
  запись исчезла из `cf_verified.json`.
- База (Vulkan Optimization): правится в самом `.mrpack`-файле `Vulkan Optimization 26.1.2-6.2.mrpack`
  либо в `scripts/build_all.py` (список `CONFLICT_WITH_VULKANMOD`, если нужно разрешить конфликт).

## 5. Как обновлять сборку

| что | как |
|---|---|
| версии модов | воркфлоу **05 · Update pack** (еженедельный cron `0 6 * * 1` или вручную) |
| новый мод Компота после обновления исходника | поменять `DRIVE_ID` в `01`/`02` → `02` → вручную поправить `curated.json` → `04` |
| пересобрать отчёт | `python3 scripts/make_report.py` |

## 6. Проверка перед публикацией пака

1. `04` завершился успешно и `dist/BUILD-REPORT.md` содержит ожидаемое число модов.
2. В `dist/modrinth.index.json` нет `sodium`, `iris`, `optifine`, `embeddium` — они конфликтуют
   с VulkanMod.
3. У каждой записи есть `downloads[0]`, `hashes.sha1`, `hashes.sha512` — иначе лаунчер откажется
   ставить мод.
4. Импорт в Modrinth App проходит без ошибок, инстанс запускается на Java 25.

## 7. Что ждём от авторов (кандидаты на будущее)

Эти моды есть в сборке Компота, но пока без сборки под 26.1.2. Как только порт появится —
достаточно добавить слаг в `curated.json` и запустить сборку:

| мод | статус на момент сборки |
|---|---|
| Immersive Vehicles (MTS) + контент-паки Titan / Modern Warfare / Simple Parts / Mecha Parts / Apocalypse / Zombie | проект есть, сборки под 26.1.2 нет |
| Techguns, Galacticraft, HBM Nuclear Tech, IndustrialCraft 2, Immersive Engineering | только Forge / старые версии |
| CustomNPCs | заменён на MCA (CurseForge) |
| Twilight Forest | **взят** с CurseForge (`the-twilight-forest`), на Modrinth сборки под 26.1.2 нет |
| Mowzie's Mobs, Doggy Talents, Alex's Mobs | нет сборки под 26.1.2 Fabric |
| Create, Farmer's Delight, Chipped, Beautify, Handcrafted, Another Furniture | нет сборки под 26.1.2 (проверено) |
| LittleTiles, Chisels & Bits, Blockcraftery, ArchitectureCraft, BiblioCraft | нет сборки под 26.1.2 |
| Pam's HarvestCraft, Aquaculture, Culinary Construct, Trapcraft | нет сборки под 26.1.2 |
| 1.12.2-оптимизаторы: FoamFix, Phosphor, VanillaFix, TexFix, Surge, BetterFPS, NotEnoughIDs | архитектурно не нужны: их задачи решают моды базы |
