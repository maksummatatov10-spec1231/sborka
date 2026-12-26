# sborka — сборка Компота на Minecraft 26.1.2 (Fabric + Vulkan)

Репозиторий переносит неофициальную сборку модов Компота на актуальную версию игры
**26.1.2** с Fabric-загрузчиком и **Vulkan-рендером**, за основу оптимизации взят модпак
[Vulkan Optimization 26.1.2-6.2](https://modrinth.com/modpack/vulkan-optimization).

**Готовый пакет:** [`dist/kompot-9.3-26.1.2-v1.mrpack`](dist/kompot-9.3-26.1.2-v1.mrpack) — импортировать в Modrinth App / Prism / ATLauncher.

**Полный разбор переноса:** [`PORTING-REPORT.md`](PORTING-REPORT.md) — что перенесено, что нельзя
перенести и почему, плюс таблица по каждому из 266 модов исходной сборки.

---

## Главное, что нужно знать

1. **Присланный архив — это Forge 1.12.2, а не 1.21.2.** В `mods/` лежат 266 jar-ов с
   метаданными `mcmod.info` (так подписывались моды до 1.13), и версия игры в них —
   `1.12.2`. Проверяется одной командой: `unzip -p <jar> mcmod.info`.
2. **Прямого порта «1.12.2 → 26.1.2» не существует.** Между версиями сменились загрузчик
   (Forge → Fabric), Java (8 → **25**), рендер-пайплайн, реестры и маппинги. Мод переносится
   только если его автор выпустил порт, либо заменяется современным аналогом.
3. **Перенесено 56 модов** (официальные порты + аналоги), итого в пакете **100 модов**
   с базой и зависимостями. **209 модов остались на 1.12.2** — у них нет сборок под 26.1.2.
4. **26.1.2 требует Java 25.** На Java 21 игра не запустится — это первое, что выстрелит
   при попытке открыть старый профиль.

## Что такое Minecraft 26.1.2

| | |
|---|---|
| Выход | 9 апреля 2026, хотфикс к дропу 26.1 «Tiny Takeover» |
| Нумерация | с 2026 года `YY.D.H` — год, дроп, хотфикс (1.21.11 была последней из старой схемы) |
| Java | **Java SE 25** минимум |
| Protocol / Data | 775 / 4790 |
| Pack format | ресурспаки 84.0, датапаки 101.1 |
| Совместимость | серверы 26.1, 26.1.1, 26.1.2 |

Модовая экосистема 26.1.2 = экосистема 26.1 (это хотфикс: чекбоксы интерфейса и закрытие
эксплойта со спектаторами).

## Состав пакета

- **База — Vulkan Optimization 26.1.2-6.2** (29 модов): VulkanMod 0.6.8, c2me, lithium,
  krypton, ferritecore, modernfix, moreculling, entityculling, badoptimizations, ScalableLux,
  particle core, dynamic FPS, VMP, zoomify и др. Это и есть «максимальная оптимизация».
- **+56 модов Компота** — порты (Decocraft, Chisel Reborn, SecurityCraft, BuildCraft Redux,
  Aperture, Secret Rooms Rehidden, Fairy Lights, Colossal Chests, Storage Drawers,
  Moving Elevators, Modular Drones, Fex's Vehicle & Transportation…) и аналоги
  (Macaw's Furniture/Stairs, Mutant Monsters, Litematica, Athena/CTM, Tasty Vanilla,
  Illager Invasion, Grappling Hooks и т.д.).
- **+15 зависимостей**, автоматически разрешённых по графу Modrinth.

Список модов задаётся в [`mapping/curated.json`](mapping/curated.json) — его можно править
и пересобирать пакет.

## Установка

1. Скачать `dist/kompot-9.3-26.1.2-v1.mrpack`.
2. Modrinth App / Prism Launcher / ATLauncher → **Import** → выбрать файл.
3. Лаунчер скачает моды с Modrinth CDN, поставит Fabric 0.20.1 и Minecraft 26.1.2.
4. В настройках инстанса убедиться, что выбран **Java 25+**, память 4–8 GB, `-XX:+UseG1GC`.
5. Запуск.

Драйвер видеокарты должен поддерживать Vulkan 1.2+ — иначе VulkanMod не стартует.

## Пайплайн (GitHub Actions)

Песочница агента не имеет доступа в интернет, кроме GitHub, поэтому вся работа с Modrinth
и Google Drive идёт на раннерах GitHub Actions; результаты коммитятся обратно в репозиторий.

| Воркфлоу | Что делает | Артефакты |
|---|---|---|
| `01 · Inventory Kompot build` | скачивает исходную сборку (Google Drive ID `1AfnUJ1OaxJ…`), разбирает 266 jar-ов: id мода, имя, версия, зависимости | `inventory/` |
| `02 · Resolve mods for 26.1.2` | ищет каждый мод на Modrinth с фильтром `versions:26.1.2` + `fabric`, скорит совпадения, тянет URL+хэши | `mapping/candidates.json`, `mapping/report.md` |
| `03 · Verify candidate mods` | проверяет вручную предложенные аналоги из `mapping/proposals.tsv` | `mapping/verified.json` |
| `04 · Build ported modpack` | собирает `.mrpack`: база + курируемый список + рекурсивный резолв зависимостей + отсечение конфликтов с VulkanMod | `dist/*.mrpack` |
| `05 · Update pack` | по расписанию (еженедельно) пересобирает пакет на свежие версии модов | `dist/` |

## Локальный запуск

```bash
python3 scripts/inventory.py "путь/к/Сборка Компота 9.2.zip" -o inventory   # инвентарь
python3 scripts/resolve.py --inventory inventory/mods.json --out mapping    # нужен доступ к api.modrinth.com
python3 scripts/verify_slugs.py --file mapping/proposals.tsv --out mapping
python3 scripts/build_all.py --base "Vulkan Optimization 26.1.2-6.2.mrpack" --outdir dist
python3 scripts/make_report.py                                              # PORTING-REPORT.md
```

## Структура

```
inventory/    инвентарь исходной сборки (mods.json, mods.txt, report.md, structure.json)
mapping/      сопоставление с Modrinth: candidates.json, verified.json, curated.json, proposals.tsv
dist/         готовый .mrpack + BUILD-REPORT.md
scripts/      inventory.py, resolve.py, verify_slugs.py, build_all.py, make_report.py
```

## Ограничения и честные оговорки

- Контент, вырезанный «компот-эдишн» (правленые автором сборки jar-ы: CustomNPCs, Decocraft
  с кастомным контентом, Flan's-паки), восстановить в новой версии невозможно — этих
  правок не существует в публичных репозиториях.
- Контент-паки Immersive Vehicles / Flan's (Titan, Modern Warfare, Mecha Parts, Apocalypse…)
  остаются на 1.12.2: у Immersive Vehicles для 26.1.2 пока нет сборки.
- Если сервер, на котором вы играете, всё ещё на 1.12.2 — клиент 26.1.2 к нему не подключится
  вообще. Версия клиента должна совпадать с сервером.
