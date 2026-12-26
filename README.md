# sborka — сборка Компота на Minecraft 26.1.2 (Fabric + Vulkan)

Перенос неофициальной сборки модов Компота на актуальную версию игры **26.1.2**
с Fabric-загрузчиком и **Vulkan-рендером**. База оптимизации — модпак
[Vulkan Optimization 26.1.2-6.2](https://modrinth.com/modpack/vulkan-optimization).

| | |
|---|---|
| **Готовый пакет** | [`dist/kompot-9.3-26.1.2-v3.mrpack`](dist/kompot-9.3-26.1.2-v3.mrpack) — 116 модов, 306 MB |
| **Запуск проверен** | [headless-прогон на Actions](docs/LAUNCH-TEST.md): 271 мод, до главного меню, [скриншот](test/screenshots/main-menu.png) |
| **Полный разбор** | [`PORTING-REPORT.md`](PORTING-REPORT.md) — 26.1.2, анализ исходника, таблица по всем 266 модам, проверка CurseForge |
| **Гайд по контенту** | [`docs/CONTENT-GUIDE.md`](docs/CONTENT-GUIDE.md) — как добавлять/менять моды и обновлять сборку |
| **Тест запуска** | [`docs/LAUNCH-TEST.md`](docs/LAUNCH-TEST.md) — как сборка реально запускается и снимается скриншот |

---

## Главное, что нужно знать

1. **Присланный архив — Forge 1.12.2, а не 1.21.2.** 266 jar-ов с метаданными `mcmod.info`,
   версия игры в них `1.12.2`. Проверяется в одну команду: `unzip -p <jar> mcmod.info`.
2. **Прямого порта «1.12.2 → 26.1.2» не существует.** Сменились загрузчик (Forge → Fabric),
   Java (8 → **25**), рендер-пайплайн, реестры и маппинги. Мод переносится только если
   автор выпустил порт, иначе заменяется аналогом.
3. **Статус переноса:** 64 проекта перенесены (59 с Modrinth + 5 с CurseForge),
   19 зависимостей подтянуты автоматически, плюс база из 28 модов →
   **116 модов в пакете** (306 MB). **200 модов остаются на 1.12.2** — проверено
   и на Modrinth, и на CurseForge.
4. **Пакет проверен запуском, а не только сборкой.** Headless-прогон поднимает
   клиент 26.1.2 с VulkanMod (lavapipe) и доводит до главного меню — см.
   [`docs/LAUNCH-TEST.md`](docs/LAUNCH-TEST.md). Восемь модов пришлось убрать:
   они несовместимы именно с Vulkan (перерисовывают свой GL/пайплайны).
5. **26.1.2 требует Java 25.** На Java 21 игра не запустится — это первое, что выстрелит.

## Minecraft 26.1.2 — что это

| | |
|---|---|
| Выход | 9 апреля 2026, хотфикс к дропу 26.1 «Tiny Takeover» |
| Нумерация | с 2026 года `YY.D.H` — год, дроп, хотфикс (1.21.11 — последняя из старой схемы) |
| Java | **Java SE 25** минимум |
| Protocol / Data | 775 / 4790 |
| Pack format | ресурспаки 84.0, датапаки 101.1 |
| Совместимость | серверы 26.1, 26.1.1, 26.1.2 |

Это хотфикс (правки чекбоксов UI + закрытие эксплойта со спектаторами), поэтому
модовая экосистема 26.1.2 = экосистема 26.1.

## Состав пакета

**База — Vulkan Optimization 26.1.2-6.2, 29 модов:** VulkanMod 0.6.8, c2me, lithium, krypton,
ferritecore, modernfix, moreculling, entityculling, badoptimizations, ScalableLux, particle core,
dynamic FPS, VMP, zoomify, fabric-api, cloth-config и др.

**+ порты Компота:** Decocraft, Chisel Reborn, SecurityCraft, BuildCraft Redux,
Aperture, Secret Rooms: Rehidden, Fairy Lights, Colossal Chests, Storage Drawers, Moving Elevators,
Modular Drones, Iron Chests, Fex's Vehicle & Transportation, WorldEdit, Patchouli, ItemPhysic,
ReplayMod, CreativeCore, Kiwi, Bookshelf, Gravestone, Magic Mirror, Cactus Mod, Modern Portal Gun,
Better Biome Blend, Clumps, StackSize, Ruby, MCEF Modern, Fakename, MmmMmmMmmMmm, Hole Filler,
Simple Locks, Better Biome Blend…

**+ контентные аналоги (вместо непортируемой мебели/декора/еды):** Macaw's Furniture / Doors /
Windows / Roofs / Bridges / Fences and Walls, Supplementaries, Waystones, Mutant Monsters,
Macaw's Stairs, Athena (CTM), Tasty Vanilla, Herbcraft Cuisine, Utility Golems, Modern Morph,
Litematica, Camera Overhaul, Dynamic Flashlight, FancyMenu, Konkrete, SimpleZoomX, AAA Particles,
Particle Rain, Capes, Grappling Hooks, Potion Rings, Illager Invasion, FSMM Shop Block,
Vanilla+ Armor, The Roads More Travelled.

**+ CurseForge:** Twilight Forest (`twilightforest-fabric-26.1.2-4.9.855`, на Modrinth сборки
под 26.1.2 нет) и Minecraft Comes Alive (`mca-fabric-8.2.3-26.1.2`) — живой аналог CustomNPCs.

Список редактируется в [`mapping/curated.json`](mapping/curated.json) (Modrinth) и
[`mapping/cf_candidates.tsv`](mapping/cf_candidates.tsv) (CurseForge).

## Установка

1. Скачать `dist/kompot-9.3-26.1.2-v2.mrpack`.
2. Modrinth App / Prism Launcher / ATLauncher → **Import** → выбрать файл.
3. Лаунчер скачает моды (Modrinth CDN + CurseForge CDN) и поставит Fabric 0.20.1 + 26.1.2.
4. В настройках инстанса: **Java 25+**, память 4–8 GB, аргумент `-XX:+UseG1GC`.
5. Драйвер GPU должен поддерживать **Vulkan 1.2+**, иначе VulkanMod не стартует.

## Почему FPS высокий

| Мод | Что даёт |
|---|---|
| VulkanMod | Vulkan вместо OpenGL: убирает узкое место драйвера OpenGL, на слабых GPU прирост кратный |
| c2me | параллельная генерация/загрузка чанков |
| lithium / krypton / ferritecore / modernfix | серверная логика, сеть, память, скорость загрузки |
| moreculling / entityculling / particle core | отсечение невидимой геометрии и частиц |
| ScalableLux / noisium / VMP | освещение, шум, много сущностей |
| dynamic FPS / badoptimizations | троттлинг в фоне, дешёвые микро-оптимизации |

Чего нет и почему: **OptiFine** (несовместим с VulkanMod), **Sodium/Iris/Embeddium**
(заменяют тот же рендер-слой — вместе с VulkanMod не работают), шейдеры Iris (в VulkanMod
свой путь рендера).

## Пайплайн (GitHub Actions)

У песочницы агента нет доступа к Modrinth/CurseForge/Google Drive, поэтому вся сеть идёт на
раннерах GitHub Actions, а результаты коммитятся обратно в репозиторий.

| Воркфлоу | Что делает | Артефакты |
|---|---|---|
| `01 · Inventory Kompot build` | скачивает исходник с Google Drive, разбирает 266 jar-ов (id, имя, версия, зависимости) | `inventory/` |
| `02 · Resolve mods for 26.1.2` | ищет каждый мод на Modrinth с фильтром `versions:26.1.2`+`fabric`, скорит совпадения, тянет URL и хэши | `mapping/candidates.json` |
| `03 · Verify candidate mods` | проверяет вручную предложенные аналоги из `mapping/proposals.tsv` | `mapping/verified.json` |
| `04 · Build ported modpack` | собирает `.mrpack`: база + курируемый список + рекурсивный резолв зависимостей + отсечение конфликтов с VulkanMod + CurseForge-дополнения | `dist/` |
| `05 · Update pack` | еженедельно пересобирает пакет на свежие версии модов | `dist/` |
| `06 · Resolve on CurseForge` | проверяет кандидатов через `api.cfwidget.com`, скачивает jar-ы и считает sha1/sha512 | `mapping/cf_verified.json` |
| `00 · Probe …` | диагностика доступности источников с раннера | `probe/` |

## Локальный запуск

```bash
python3 scripts/inventory.py "Сборка Компота 9.2.zip" -o inventory     # инвентарь исходника
python3 scripts/resolve.py --inventory inventory/mods.json --out mapping # нужен api.modrinth.com
python3 scripts/verify_slugs.py --file mapping/proposals.tsv --out mapping
python3 scripts/cf_resolve.py --candidates mapping/cf_candidates.tsv --out mapping
python3 scripts/build_all.py --base "Vulkan Optimization 26.1.2-6.2.mrpack" --outdir dist
python3 scripts/make_report.py                                          # PORTING-REPORT.md
```

## Структура

```
inventory/   инвентарь исходной сборки (mods.json, mods.txt, report.md, structure.json)
mapping/     сопоставление: candidates.json, verified.json, curated.json, proposals.tsv,
             cf_candidates.tsv, cf_verified.json, report.md, verified.md
dist/        готовый .mrpack + BUILD-REPORT.md
scripts/     inventory.py, resolve.py, verify_slugs.py, cf_resolve.py, build_all.py, make_report.py
docs/        CONTENT-GUIDE.md — как добавлять моды и обновлять сборку
```

## Оговорки

- «Компот-эдишн»-правки (кастомный контент в CustomNPCs, Decocraft, Flan's-паках) восстановить
  нельзя: этих изменений нет в публичных репозиториях.
- Контент-паки Flan's / Immersive Vehicles (Titan, Modern Warfare, Simple Parts, Mecha Parts,
  Apocalypse, Zombie) остаются на 1.12.2 — у Immersive Vehicles нет сборки под 26.1.2.
- Часть модов взята с CurseForge по прямой ссылке на их CDN: это нормально для личной сборки,
  но не для публичного распространения пакета без разрешения авторов.
- Если сервер всё ещё на 1.12.2 — клиент 26.1.2 к нему не подключится: версии должны совпадать.
