# Отчёт о переносе сборки Компота на Minecraft 26.1.2

*Сгенерировано автоматически: `scripts/make_report.py` по данным `inventory/` и `mapping/`.*

## 1. Что такое Minecraft 26.1.2

| Параметр | Значение |
|---|---|
| Полное имя | Java Edition 26.1.2 (дроп «Tiny Takeover», исправление) |
| Дата выхода | 9 апреля 2026 |
| Схема нумерации | с 2026 года `YY.D.H`: год, номер дропа, номер хотфикса |
| Предыдущий релиз линейки | 26.1 (24 марта 2026), 26.1.1 (1 апреля 2026) |
| Минимальная Java | **Java SE 25** (на Java 21 не запустится) |
| Protocol version | 775 |
| Data version | 4790 |
| Формат ресурспаков | 84.0 |
| Формат датапаков | 101.1 |
| Совместимость с серверами | 26.1, 26.1.1, 26.1.2 |

26.1.2 — это **хотфикс**, а не новый контентный дроп: правки чекбоксов интерфейса, подсказки в «пожаловаться на игрока» и закрытие эксплойта, позволявшего игрокам в режиме наблюдателя наносить урон. Модовая экосистема для него та же, что для 26.1.

Важное следствие для сборки: вся цепочка «лаунчер → Java → моды → загрузчик» должна быть выставлена на 26.x. Рантайм Java 21 из старых сборок здесь просто не запустится.

## 2. Что на самом деле лежит в присланном архиве

- файл: `Сборка Компота 9.2.zip`, 730 711 750 байт (≈697 MiB), изменён 8 марта 2026
- распакованный размер: ≈0.79 GB, 266 jar-файлов в `mods/`, 601 файл конфигов в `config/`, папка `Flan/` с контент-паками
- загрузчик: **Forge 1.12.2** (метаданные `mcmod.info` — так подписывались моды до 1.13)
- версия игры в модах: `1.12.2` у подавляющего большинства jar-ов

То есть исходник — это сборка **1.12.2**, а не 1.21.2. Это принципиально: между 1.12.2 и 26.x сменились загрузчик (Forge → Fabric), Java (8 → 25), рендер-пайплайн, система реестров, а главное — сами моды.

## 3. Итог переноса

| | количество |
|---|---|
| модов в исходной сборке | 266 |
| перенесено на 26.1.2 Fabric | 65 проектов (63 с Modrinth + 2 с CurseForge), покрывают 64 jar-ов исходника |
| модов в готовом пакете (с базой и зависимостями) | 111 |
| перенести нельзя | 200 |

### Почему нельзя перенести всё

Мод для 1.12.2 — это Java-код против API Forge 1.12.2 и маппингов MCP. В 26.1.2 другой загрузчик, другие маппинги (Mojang mappings), другие реестры и рендер. «Портировать» такой мод можно только переписав его целиком, и делать это должен автор мода. Поэтому переносятся либо официальные порты (их сделали авторы), либо современные аналоги с похожим геймплеем. Всё остальное остаётся на 1.12.2.

### Категории, которые остались на 1.12.2

| что | примеры из сборки | почему |
|---|---|---|
| Оружейные контент-паки Flan's Mod | `Flan's Mod`, `Modern Warfare`, `Titan`, `Simple Parts`, `Mecha Parts`, `Apocalypse`, `Zombie` | Flan's Mod мёртв; современная замена — Immersive Vehicles, но у неё самой пока нет сборки под 26.1.2 |
| Технические гиганты | `Techguns`, `Galacticraft`, `HBM Nuclear Tech`, `IndustrialCraft 2`, `Immersive Engineering` (1.12-версия) | нет портов под 26.1.2 Fabric (IE и IC2 — Forge-моды) |
| Мебель и декор 1.12.2 | `Decocraft` (5 вариантов), `BiblioCraft`, `LittleTiles`, `MalisisDoors`, `ArchitectureCraft`, `Blockcraftery`, `WallpaperCraft`, `Reeve's Furniture` | Decocraft портирован (взят), остальные — нет |
| NPC и существа | `CustomNPCs`, `Mo'Creatures`-подобные, `SRParasites`, `Mowzie's Mobs`, `DoggyTalents`, `Metamorph` | нет сборок под 26.1.2 |
| Оптимизаторы 1.12.2 | `FoamFix`, `Phosphor`, `VanillaFix`, `TexFix`, `Surge`, `BetterFPS`, `NotEnoughIDs`, `FastWorkbench` | архитектурно бессмысленны на 26.x — их задачи решают Fabric-моды из базы |
| Библиотеки 1.12.2 | `iChunUtil`, `llibrary`, `Forgelin`, `AutoRegLib`, `CyclopsCore`, `Baubles`, `mcjtylib`, `LunatriusCore` | нужны только своим модам, которых на 26.x нет |
| Разное мелкое | `Vending`, `vending-блок`, `SecretRooms`, `Trapcraft`, `SimplePlanes`, `PortalGun`, `WebDisplays` | частично заменено аналогами, частично не портировано |

## 4. Что вошло в новый пакет

База — модпак **Vulkan Optimization 26.1.2-6.2** (29 модов): VulkanMod 0.6.8 как рендер, плюс c2me, lithium, krypton, ferritecore, modernfix, moreculling, entityculling, badoptimizations, scalablelux, particle core, dynamic FPS, VMP, zoomify и т.д.

Сверху добавлены перенесённые моды Компота и их обязательные зависимости (резолвятся рекурсивно через Modrinth API).

## 5. Полная таблица по каждому моду сборки

### ✅ Перенесено

| # | исходный jar | проект на 26.1.2 | тип |
|---|---|---|---|
| 1 | `!Decocraft-2.6.3_1.12.2-compot-edition.jar` | [decocraft](https://modrinth.com/mod/decocraft) | порт |
| 2 | `-secretroomsmod-1.12.2-5.6.4.jar` | [secret-rooms-rehidden](https://modrinth.com/mod/secret-rooms-rehidden) | порт |
| 3 | `;-malisisdoors-1.12.2-7.3.0.jar` | [macaws-doors](https://modrinth.com/mod/macaws-doors) | аналог |
| 4 | `;MutantBeasts-1.12.2-1.0.2-compot-edition.jar` | [mutant-monsters](https://modrinth.com/mod/mutant-monsters) | аналог |
| 5 | `A+Little+Extra+Tiles-1.0.20-1.jar` | [supplementaries](https://modrinth.com/mod/supplementaries) | аналог |
| 6 | `Bookshelf-1.12.2-2.3.590.jar` | [bookshelf-lib](https://modrinth.com/mod/bookshelf-lib) | порт |
| 7 | `CTM-MC1.12.2-1.0.2.31.jar` | [athena-ctm](https://modrinth.com/mod/athena-ctm) | аналог |
| 8 | `Chisel-MC1.12.2-1.0.2.45.jar` | [chisel-reborn](https://modrinth.com/mod/chisel-reborn) | порт |
| 9 | `Clumps-3.1.2.jar` | [clumps](https://modrinth.com/mod/clumps) | порт |
| 10 | `CreativeCore_v1.10.71_mc1.12.2.jar` | [creativecore](https://modrinth.com/mod/creativecore) | порт |
| 11 | `Cuisine-0.5.22-build929-compot-edition.jar` | [herbcraft_cuisine](https://modrinth.com/mod/herbcraft_cuisine) | аналог |
| 12 | `Drones-0.3.1.jar` | [modular-drones](https://modrinth.com/mod/modular-drones) | порт |
| 13 | `ExtraGolems-1.12-7.1.9.jar` | [utility-golems](https://modrinth.com/mod/utility-golems) | аналог |
| 14 | `Fakename+MC1.12.2+v1.1.jar` | [saros-fakename-port](https://modrinth.com/mod/saros-fakename-port) | порт |
| 15 | `Fexcraft Common Library-1.12.57-compot-edition.jar` | [fcl](https://modrinth.com/mod/fcl) | порт |
| 16 | `Furenikus_Cities-1.0.0-beta-2-compot-edition.jar` | [macaws-bridges](https://modrinth.com/mod/macaws-bridges) | аналог |
| 17 | `ItemPhysic_Full_1.4.34_mc1.12.2.jar` | [itemphysic](https://modrinth.com/mod/itemphysic) | порт |
| 18 | `Kiwi-1.12.2-0.5.3.32.jar` | [kiwi](https://modrinth.com/mod/kiwi) | порт |
| 19 | `MmmMmmMmmMmm-1.12-1.14.jar` | [mmmmmmmmmmmm](https://modrinth.com/mod/mmmmmmmmmmmm) | порт |
| 20 | `Morph-1.12.2-7.2.0.jar` | [modern-morph](https://modrinth.com/mod/modern-morph) | аналог |
| 21 | `Particle1.12.2-1.0.0.jar` | [particle-rain](https://modrinth.com/mod/particle-rain) | аналог |
| 22 | `Particlesv.1.0.0for1.12.2-compot-edition.jar` | [aaa-particles](https://modrinth.com/mod/aaa-particles) | аналог |
| 23 | `Patchouli-1.0-20.jar` | [patchouli](https://modrinth.com/mod/patchouli) | порт |
| 24 | `PortalGun-1.12.2-7.1.0.jar` | [modern-portal-gun](https://modrinth.com/mod/modern-portal-gun) | порт |
| 25 | `PotionFingers-r1.0-7.jar` | [potion-ring-reforged](https://modrinth.com/mod/potion-ring-reforged) | аналог |
| 26 | `Schematica-1.12.2-1.8.0.169-universal.jar` | [litematica](https://modrinth.com/mod/litematica) | аналог |
| 27 | `Stairs-1.12.2-b18.jar` | [macaws-stairs](https://modrinth.com/mod/macaws-stairs) | аналог |
| 28 | `Trin Decor Pack-1.12.2-2.1.0.jar` | [macaws-roofs](https://modrinth.com/mod/macaws-roofs) | аналог |
| 29 | `]-XL_Food_Mod_1.12.2_1.9.2.jar` | [tasty-vanilla](https://modrinth.com/mod/tasty-vanilla) | аналог |
| 30 | `^-vehicle-mod-0.44.1-1.12.2.jar` | [fvtm](https://modrinth.com/mod/fvtm) | порт |
| 31 | `a-Decocraft-2.6.3_1.12.2-misc-compot-edition.jar` | [macaws-fences-and-walls](https://modrinth.com/mod/macaws-fences-and-walls) | аналог |
| 32 | `aperture-1.8.2-1.12.2.jar` | [aperture-ce](https://modrinth.com/mod/aperture-ce) | порт |
| 33 | `betterbiomeblend-1.12.2-1.1.7-forge.jar` | [better-biome-blend](https://modrinth.com/mod/better-biome-blend) | порт |
| 34 | `buildcraft-core-7.99.24.8.jar` | [buildcraft-unofficial](https://modrinth.com/mod/buildcraft-unofficial) | порт |
| 35 | `c-locks-2.5-compot-edition.jar` | [simple-locks](https://modrinth.com/mod/simple-locks) | аналог |
| 36 | `camera-1.0.11.jar` | [cameraoverhaul](https://modrinth.com/mod/cameraoverhaul) | аналог |
| 37 | `d-flatcoloredblocks-mc1.12-6.8-compot-edition.jar` | [macaws-windows](https://modrinth.com/mod/macaws-windows) | аналог |
| 38 | `f-ColossalChests-1.12.2-1.7.3.jar` | [colossal-chests](https://modrinth.com/mod/colossal-chests) | порт |
| 39 | `fairylights-2.1.10-1.12.2.jar` | [fairy-lights-fabric](https://modrinth.com/mod/fairy-lights-fabric) | порт |
| 40 | `fancymenu_forge_2.14.9_MC_1.12-1.12.2-compot-edition.jar` | [fancymenu](https://modrinth.com/mod/fancymenu) | аналог |
| 41 | `flashlight-1.1.2.jar` | [dynamic-flashlight](https://modrinth.com/mod/dynamic-flashlight) | аналог |
| 42 | `furniture-6.3.2-1.12.2-compot-edition.jar` | [macaws-furniture](https://modrinth.com/mod/macaws-furniture) | аналог |
| 43 | `g-armorplus-1.12.2-11.27.0.68-compot-edition.jar` | [vanilla-plus-armor](https://modrinth.com/mod/vanilla-plus-armor) | аналог |
| 44 | `grapplemod-1.12.2-v12.3-compot-edition.jar` | [yori3os-grappling-hooks](https://modrinth.com/mod/yori3os-grappling-hooks) | аналог |
| 45 | `gravestone-1.10.3.jar` | [pneumono_gravestones](https://modrinth.com/mod/pneumono_gravestones) | порт |
| 46 | `hole_filler_mod-1.2.4.1-mc_1.12.2-forge-compot-edition.jar` | [hole-filler-mod](https://modrinth.com/mod/hole-filler-mod) | порт |
| 47 | `ironchest-1.12.2-7.0.67.844-compot-edition.jar` | [ironchest](https://modrinth.com/mod/ironchest) | порт |
| 48 | `konkrete_forge_1.6.1_MC_1.12-1.12.2.jar` | [konkrete](https://modrinth.com/mod/konkrete) | аналог |
| 49 | `magic-mirror-1.12.2-0.0.4.0.jar` | [qds-magic-mirror](https://modrinth.com/mod/qds-magic-mirror) | порт |
| 50 | `mcef-1.12.2-1.11b.jar` | [mcef-modern](https://modrinth.com/mod/mcef-modern) | порт |
| 51 | `movingelevators-1.4.12-forge-mc1.12.jar` | [moving-elevators](https://modrinth.com/mod/moving-elevators) | порт |
| 52 | `n-multistorage_1.12.0_1.4.11.jar` | [storagedrawers](https://modrinth.com/mod/storagedrawers) | порт |
| 53 | `replaymod-1.12.2-2.6.12.jar` | [replaymod](https://modrinth.com/mod/replaymod) | порт |
| 54 | `ruby-2.1.jar` | [ruby-blocks-items](https://modrinth.com/mod/ruby-blocks-items) | порт |
| 55 | `sdrones-1.3.1.jar` | [modular-drones](https://modrinth.com/mod/modular-drones) | порт |
| 56 | `securitycraft-v1.9.6-compot-edition.jar` | [securitycraft-fabric](https://modrinth.com/mod/securitycraft-fabric) | порт |
| 57 | `simplezoom-1.12.2-1.3.2-universal.jar` | [simplezoomx](https://modrinth.com/mod/simplezoomx) | аналог |
| 58 | `stacksize-1.12.2-1.0.jar` | [stacksize](https://modrinth.com/mod/stacksize) | порт |
| 59 | `tlskincape_1.12.2-1.4.jar` | [capes](https://modrinth.com/mod/capes) | аналог |
| 60 | `vending-1.12.2-3.0.0.0.jar` | [fsmm-shop-block](https://modrinth.com/mod/fsmm-shop-block) | аналог |
| 61 | `worldedit-forge-mc1.12-6.1.8-dist.jar` | [worldedit](https://modrinth.com/mod/worldedit) | порт |
| 62 | `xpteleporters-1.12.2-2.0.2.jar` | [waystones](https://modrinth.com/mod/waystones) | аналог |
| 63 | `y-Fureniku's Roads-1.0-compot-edition.jar` | [the-roads-more-travelled](https://modrinth.com/mod/the-roads-more-travelled) | аналог |
| 64 | `y-The Cactus Mod-1.2.1-compot-edition.jar` | [cactus](https://modrinth.com/mod/cactus) | порт |

### ❌ Перенести нельзя

| # | исходный jar | причина |
|---|---|---|
| 1 | `!CustomNPCs_1.12.2-(05Jul20)-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 2 | `!TabSorter.jar` | нет сборки под 26.1.2 на Modrinth |
| 3 | `!techguns-1.12.2-2.0.2.0_pre3.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 4 | `+TabSorterSecurityCraft.jar` | нет сборки под 26.1.2 на Modrinth |
| 5 | `+VDeco_1.1.1_1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 6 | `--thebasicelements.jar` | нет сборки под 26.1.2 на Modrinth |
| 7 | `-Just A Raft Mod-1.1.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 8 | `-TabSorterFlansMod.jar` | нет сборки под 26.1.2 на Modrinth |
| 9 | `.-Decocraft-2.6.3_1.12.2-tech-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 10 | `;-Decocraft-2.6.3_1.12.2-dungeon-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 11 | `Apocalypse-Content Pack-1.12.2-5.10.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 12 | `Aquaculture-1.12.2-1.6.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 13 | `AutoRegLib-1.3-32.jar` | нет сборки под 26.1.2 на Modrinth |
| 14 | `AwesomeDiamondTools1.12.2-3.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 15 | `Baubles-1.12-1.5.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 16 | `BearGryllsFanaticUpdate1.12.21.0.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 17 | `BedrockMiner-1.12.2-(v.1.0.5).jar` | нет сборки под 26.1.2 на Modrinth |
| 18 | `BiblioCraft[v2.4.5][MC1.12.2].jar` | нет сборки под 26.1.2 на Modrinth |
| 19 | `BlackHoleStorage-1.12.2-12.3.35.jar` | нет сборки под 26.1.2 на Modrinth |
| 20 | `BlocksAlpha-V1.8-1.12.2.jar` | отброшено: ложное совпадение: BlocksAlpha — это набор блоков, а не мод на тропинки |
| 21 | `CMDCam_v1.4.12_mc1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 22 | `CasinoCraft_1.12.2_v09.jar` | нет сборки под 26.1.2 на Modrinth |
| 23 | `Chameleon-1.12-4.1.3.jar` | отброшено: ложное совпадение: Chameleon — библиотека McJty |
| 24 | `Cheaty-Tools-1.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 25 | `CoffeeSpawner-1.12-1.0.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 26 | `ColorUtility-universal-1.0.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 27 | `ColorfulLamps_1.12.2_1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 28 | `Costume-1.12.2-1.0.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 29 | `CraftTweaker2-1.12-4.1.20.jar` | нет сборки под 26.1.2 на Modrinth |
| 30 | `Cucumber-1.12.2-1.1.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 31 | `CyclopsCore-1.12.2-1.5.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 32 | `DoggyTalents-1.12.2-1.15.1.6.jar` | нет сборки под 26.1.2 на Modrinth |
| 33 | `ElectroblobsWizardry-4.3.4-MC1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 34 | `ElementalCreepers_1.12_v4.3.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 35 | `Emeralds-1.12.2-b2.jar` | отброшено: ложное совпадение: Emeralds — броня/инструменты из изумрудов |
| 36 | `EvenMoreTNT-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 37 | `FastWorkbench-1.12.2-1.7.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 38 | `Flan's Mod-1.12.2-5.10.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 39 | `Forgelin-1.8.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 40 | `Fortit-decoration-school-furniture-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 41 | `FutureVersions v1.3.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 42 | `Galacticraft-Planets-1.12.2-4.0.2.281.jar` | нет сборки под 26.1.2 на Modrinth |
| 43 | `GalacticraftCore-1.12.2-4.0.2.281.jar` | нет сборки под 26.1.2 на Modrinth |
| 44 | `GamemodeKeybind.jar` | нет сборки под 26.1.2 на Modrinth |
| 45 | `GeneralMod.jar` | нет сборки под 26.1.2 на Modrinth |
| 46 | `GiacomosExperienceSeedling-1.12.2-1.2.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 47 | `Globe-1.12.2-0.0.1.jar` | отброшено: ложное совпадение: Globe 1.12.2 — декоративный глобус, Big Globe — генератор мира |
| 48 | `HarbourMania_1.12.2_1.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 49 | `Home_Security_Mod_1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 50 | `Immersive Vehicles Vanity-1.12.2-pre-2.4.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 51 | `Immersive Vehicles-1.12.2-22.18.0-pre.jar` | нет сборки под 26.1.2 на Modrinth |
| 52 | `ImmersiveEngineering-0.12-98-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 53 | `IndustrialRenewal_1.12.2-0.13.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 54 | `JumpPlates_1.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 55 | `JustMoreCakes-2.0_MC1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 56 | `JustSandwich_1.12.2_1.2.1.jar.jar` | нет сборки под 26.1.2 на Modrinth |
| 57 | `LittleTiles_v1.5.4_mc1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 58 | `LivingExpMod1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 59 | `LosV0.1.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 60 | `Lots-of-Things-V1.4.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 61 | `LunatriusCore-1.12.2-1.2.0.42-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 62 | `M.D.VideoGameConsolesMod1.12.21.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 63 | `MCMultiPart-2.5.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 64 | `MTS_Heavy_Industrial_by_AdamRK_1.9.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 65 | `MTS_Official_Pack_V23.jar` | нет сборки под 26.1.2 на Modrinth |
| 66 | `Mecha+Parts-Content+Pack-1.12.2-5.7.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 67 | `MoarSigns-1.12.2-6.0.0.11.jar` | нет сборки под 26.1.2 на Modrinth |
| 68 | `Modern+Warfare-Content+Pack-1.12.2-5.8.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 69 | `MorePlayerModels_1.12.2-(05Dec19)-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 70 | `MultiColoredBlocks-1.12.2-1.9.jar` | нет сборки под 26.1.2 на Modrinth |
| 71 | `NefsMedievalPub+v0.9(1.12.2).jar` | нет сборки под 26.1.2 на Modrinth |
| 72 | `NotEnoughIDs-1.5.4.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 73 | `OnlinePicFrame_v1.5.0-pre1_mc1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 74 | `Ore+Canes+Mod+(v.1.4.2).jar` | нет сборки под 26.1.2 на Modrinth |
| 75 | `PKC-FD-1.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 76 | `Painting-Selection-Gui-Revamped-Mod-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 77 | `Pam's HarvestCraft 1.12.2zg.jar` | нет сборки под 26.1.2 на Modrinth |
| 78 | `PickleTweaks-1.12.2-2.1.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 79 | `Potato-vehicle-Industries-V5.jar` | нет сборки под 26.1.2 на Modrinth |
| 80 | `RailsOfWar_1.12.2_2006_1o1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 81 | `RedstoneFlux-1.12-2.1.0.6-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 82 | `Reeves'sFurnitureMod-3.1.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 83 | `Resynth-1.3.9_Minecraft-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 84 | `RikMuldsCore_1.3.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 85 | `SCM-v1.12.2-1.0.04a-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 86 | `SandyOres1.12.21.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 87 | `Simple+Parts-Content+Pack-1.12.2-5.7.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 88 | `Slab_Machines-1.0.7.jar` | нет сборки под 26.1.2 на Modrinth |
| 89 | `SubLib-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 90 | `SuperTNT_1.12.2_1.0.1_2.jar` | нет сборки под 26.1.2 на Modrinth |
| 91 | `Surge-1.12.2-2.0.79.jar` | отброшено: ложное совпадение: Surge в сборке — оптимизатор, а не зачарование |
| 92 | `TexFix+V-1.12-4.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 93 | `TheCampingMod_2.4.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 94 | `TheColoredBlocks.jar` | нет сборки под 26.1.2 на Modrinth |
| 95 | `Titan-Content+Pack-1.12.2-5.7.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 96 | `Trapcraft_1.12_v2.4.3a_universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 97 | `Useful_Glasses_Mod_1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 98 | `VanillaFix-1.0.10-150.jar` | нет сборки под 26.1.2 на Modrinth |
| 99 | `VariedCommodities_1.12.2(21nov19).jar` | нет сборки под 26.1.2 на Modrinth |
| 100 | `XpHolder-1.0.1-mc1.12.x.jar` | нет сборки под 26.1.2 на Modrinth |
| 101 | `Zombie-Content+Pack-1.12.2-5.8.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 102 | `[InstantMassiveStructuresMod-compot-edition].jar` | нет сборки под 26.1.2 на Modrinth |
| 103 | `]-Soviet-Era-0.4-b26-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 104 | `]-Stupid Things-1.12.2-1.1.6-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 105 | `]-chiseled-me-1.12-3.0.0.0-git-7c6a1ba.jar` | нет сборки под 26.1.2 на Modrinth |
| 106 | `_MixinBootstrap-1.1.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 107 | `_supermartijn642corelib-1.1.20a-forge-mc1.12.jar` | нет сборки под 26.1.2 на Modrinth |
| 108 | `a-PTRLib-1.0.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 109 | `acid.jar` | отброшено: не подтверждено, что это тот же acid.jar |
| 110 | `alwayseat-1.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 111 | `any_dimension_mod_v1.3.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 112 | `architecturecraft-1.12-3.95-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 113 | `asgardmod2.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 114 | `astikorcarts-1.12.2-0.1.2.7.jar` | нет сборки под 26.1.2 на Modrinth |
| 115 | `b-Decocraft-2.6.3_1.12.2-architecture-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 116 | `b-ExtraBitManipulation-1.12.2-3.4.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 117 | `b-spectrite-1.6.6-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 118 | `blockbuster-2.7.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 119 | `blockcraftery-1.12.2-1.3.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 120 | `bookworm+-+2.2.0+(1.12.2).jar` | нет сборки под 26.1.2 на Modrinth |
| 121 | `buildcraft-builders-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 122 | `buildcraft-compat-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 123 | `buildcraft-energy-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 124 | `buildcraft-factory-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 125 | `buildcraft-robotics-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 126 | `buildcraft-silicon-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 127 | `buildcraft-transport-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 128 | `c-extraons-5.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 129 | `c-gemmod-1.0.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 130 | `cactus_vehicle_pack_v5.1_1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 131 | `carryon-1.12.2-1.12.7.23.jar` | отброшено: другой мод, Carry On не портирован |
| 132 | `clientfixer-1.12.2-1.9.jar` | нет сборки под 26.1.2 на Modrinth |
| 133 | `compactxpbottles-1.12.2-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 134 | `crackedzombiemod-1.12.2-3.8.1-95.jar` | нет сборки под 26.1.2 на Modrinth |
| 135 | `creativefirework-1.0.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 136 | `ctrades-1.3.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 137 | `culinaryconstruct-1.3.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 138 | `davincisvessels-1.12-6.340-full-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 139 | `df-roads-1.4-mc1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 140 | `dynamictransport-1.0.2-alpha.jar` | нет сборки под 26.1.2 на Modrinth |
| 141 | `experienceore-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 142 | `extendedIllagers-1.0.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 143 | `extraanvils-0.9-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 144 | `foamfix-0.10.15-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 145 | `foamflower-1.12.2-1.0.0.0-beta1.jar` | нет сборки под 26.1.2 на Modrinth |
| 146 | `forgottenitems-1.12.2-1.2.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 147 | `g-ChanceCubes-1.12.2-5.0.2.345-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 148 | `g-ExtraGems+1.12.2++(v.1.2.4)-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 149 | `g-HammerLib-1.12.2-2.0.6.37-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 150 | `g-bedrocktools2-1.2.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 151 | `g-chiselsandbits-14.32.jar` | нет сборки под 26.1.2 на Modrinth |
| 152 | `g-device-mod-0.4.1-1.12.2-compot-edition.jar` | отброшено: ложное совпадение с g-device-mod |
| 153 | `g-engineersdecor-1.12.2-1.1.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 154 | `g-extraalchemy-forge-1.12-build11-0.5.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 155 | `g-industrialcraft-2-2.8.221-ex112-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 156 | `g-soggytransportation+-+AB-1.0+(1.12.2)-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 157 | `iChunUtil-1.12.2-7.2.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 158 | `immersive_Pokers_Garage_1.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 159 | `jewellery-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 160 | `kidnapmod-1.12.2-1.1.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 161 | `kjlib-1.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 162 | `leckmv-1.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 163 | `lightning_bolt-1.12-1.0-compot-edition.jar` | отброшено: не подтверждено соответствие lightning_bolt |
| 164 | `literalascension-1.12.2-2.0.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 165 | `llibrary-1.7.19-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 166 | `loadmyresources_forge_1.0.4_MC_1.12-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 167 | `lucky-block-forge-1.12.2-2.0.jar` | отброшено: Lucky Block Reborn — датапак-переосмысление, не тот же мод |
| 168 | `malisiscore-1.12.2-6.5.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 169 | `mclib-2.4.3-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 170 | `mcpaint-1.2.3.jar` | отброшено: ложное совпадение: mcpaint — мод на картины |
| 171 | `metamorph-1.4-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 172 | `micdoodlecore-1.12.2-4.0.2.281.jar` | нет сборки под 26.1.2 на Modrinth |
| 173 | `minerva-library-1.0.13.jar` | нет сборки под 26.1.2 на Modrinth |
| 174 | `more_experience_[1.12.2]_v.1.9.0-BETA.jar` | отброшено: ложное совпадение с more_experience |
| 175 | `movingworld_1.12_6.342.jar` | нет сборки под 26.1.2 на Modrinth |
| 176 | `mowziesmobs-1.5.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 177 | `mysticallib-1.12.2-1.2.0.jar` | отброшено: ложное совпадение: mysticallib — библиотека Mystical World |
| 178 | `n-MoreRoadV3.0.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 179 | `obfuscate-0.4.2-1.12.2.jar` | отброшено: ложное совпадение: Obfuscate — мод на сидение/лестницы |
| 180 | `phosphor-1.12.2-0.2.6+build50-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 181 | `plonk-1.12.2-10.0.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 182 | `rainbowemeralds-1.0.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 183 | `rainbowitems-1.12.2-1.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 184 | `rainbowmods1.12.2vat_armour.jar` | нет сборки под 26.1.2 на Modrinth |
| 185 | `redstonepaste_mc1.12_1.7.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 186 | `safesafes-1.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 187 | `shetiphiancore_1.12.0_3.5.9.jar` | нет сборки под 26.1.2 на Modrinth |
| 188 | `speedyladders-1.12.2-8.jar` | нет сборки под 26.1.2 на Modrinth |
| 189 | `stonechests-1.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 190 | `supermartijn642configlib-1.1.8-forge-mc1.12.jar` | нет сборки под 26.1.2 на Modrinth |
| 191 | `thedragonlib-1.12.2-5.3.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 192 | `tschipplib-1.12.2-1.1.6.jar` | нет сборки под 26.1.2 на Modrinth |
| 193 | `tweakergui-1.12.2-0.5-beta.jar` | нет сборки под 26.1.2 на Modrinth |
| 194 | `twilightforest-1.12.2-3.11.1021-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 195 | `wallpapercraft-1.0.1-alpha.jar` | нет сборки под 26.1.2 на Modrinth |
| 196 | `webdisplays-1.12.2-1.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 197 | `wildlyeat-1.6.jar` | нет сборки под 26.1.2 на Modrinth |
| 198 | `y-PaintingMod-MC1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 199 | `y-SRParasites-1.12.2v1.9.5-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 200 | `y-SimplyConveyors-4.0.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 201 | `y-simpleplanes-1.12.2-3.0.1.7-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 202 | `z-hbm-1.8.4a-G.jar` | нет сборки под 26.1.2 на Modrinth |

## 5b. Проверка на CurseForge

CurseForge не отдаёт поиск без ключа API, поэтому проверка шла через публичный
`api.cfwidget.com`: для каждого кандидата берётся полный список файлов проекта с
тегами версии и загрузчика. Хэши jar-ов считаются скачиванием на раннере.

- кандидатов проверено: **85**
- есть файл с тегами `26.1.2` + `Fabric`: **10**
- проект есть, но сборки под 26.1.2 нет: **46**
- проект не найден по слагу: **29**
- из них реально новых для пакета: **2**

| мод Компота | CurseForge | итог |
|---|---|---|
| Techguns | [Techguns](https://www.curseforge.com/minecraft/mc-mods/techguns) | ❌ только другие версии/загрузчики |
| CustomNPCs | [Custom NPCs](https://www.curseforge.com/minecraft/mc-mods/custom-npcs) | ❌ только другие версии/загрузчики |
| Flan's Mod | [—](https://www.curseforge.com/minecraft/mc-mods/flans-mod) | ❌ проект не найден по слагу |
| Immersive Vehicles | [—](https://www.curseforge.com/minecraft/mc-mods/immersive-vehicles) | ❌ проект не найден по слагу |
| Galacticraft | [—](https://www.curseforge.com/minecraft/mc-mods/galacticraft) | ❌ проект не найден по слагу |
| Mowzie's Mobs | [Mowzie's Mobs](https://www.curseforge.com/minecraft/mc-mods/mowzies-mobs) | ❌ только другие версии/загрузчики |
| Doggy Talents | [Doggy Talents](https://www.curseforge.com/minecraft/mc-mods/doggy-talents) | ❌ только другие версии/загрузчики |
| LittleTiles | [LittleTiles](https://www.curseforge.com/minecraft/mc-mods/littletiles) | ❌ только другие версии/загрузчики |
| Chisels & Bits | [Chisels & Bits - For Forge](https://www.curseforge.com/minecraft/mc-mods/chisels-bits) | ❌ только другие версии/загрузчики |
| Blockcraftery | [Blockcraftery](https://www.curseforge.com/minecraft/mc-mods/blockcraftery) | ❌ только другие версии/загрузчики |
| ArchitectureCraft | [ArchitectureCraft](https://www.curseforge.com/minecraft/mc-mods/architecturecraft) | ❌ только другие версии/загрузчики |
| AstikorCarts | [AstikorCarts [Horse Carts]](https://www.curseforge.com/minecraft/mc-mods/astikorcarts) | ❌ только другие версии/загрузчики |
| SimplePlanes | [Simple Planes (NeoForge)](https://www.curseforge.com/minecraft/mc-mods/simple-planes) | ❌ только другие версии/загрузчики |
| Portal Gun | [—](https://www.curseforge.com/minecraft/mc-mods/portalgun) | ❌ проект не найден по слагу |
| Pam's HarvestCraft | [Pam's HarvestCraft](https://www.curseforge.com/minecraft/mc-mods/pams-harvestcraft) | ❌ только другие версии/загрузчики |
| Aquaculture | [Aquaculture 2](https://www.curseforge.com/minecraft/mc-mods/aquaculture) | ❌ только другие версии/загрузчики |
| Trapcraft | [Trapcraft](https://www.curseforge.com/minecraft/mc-mods/trapcraft) | ❌ только другие версии/загрузчики |
| Secret Rooms | [SecretRoomsMod](https://www.curseforge.com/minecraft/mc-mods/secretroomsmod) | ❌ только другие версии/загрузчики |
| Black Hole Storage | [Black Hole Storage](https://www.curseforge.com/minecraft/mc-mods/black-hole-storage) | ❌ только другие версии/загрузчики |
| Immersive Engineering | [Immersive Engineering](https://www.curseforge.com/minecraft/mc-mods/immersive-engineering) | ❌ только другие версии/загрузчики |
| BiblioCraft | [BiblioCraft](https://www.curseforge.com/minecraft/mc-mods/bibliocraft) | ❌ только другие версии/загрузчики |
| MalisisDoors | [MalisisDoors](https://www.curseforge.com/minecraft/mc-mods/malisisdoors) | ❌ только другие версии/загрузчики |
| WebDisplays | [—](https://www.curseforge.com/minecraft/mc-mods/webdisplays) | ❌ проект не найден по слагу |
| WallpaperCraft | [project-253697](https://www.curseforge.com/minecraft/mc-mods/wallpapercraft) | ❌ только другие версии/загрузчики |
| Schematica | [Schematica](https://www.curseforge.com/minecraft/mc-mods/schematica) | ❌ только другие версии/загрузчики |
| Simply Conveyors | [—](https://www.curseforge.com/minecraft/mc-mods/simply-conveyors) | ❌ проект не найден по слагу |
| SRParasites | [—](https://www.curseforge.com/minecraft/mc-mods/srparasites) | ❌ проект не найден по слагу |
| Resynth | [project-303846](https://www.curseforge.com/minecraft/mc-mods/resynth) | ❌ только другие версии/загрузчики |
| Culinary Construct | [Culinary Construct (Forge/Fabric/Quilt)](https://www.curseforge.com/minecraft/mc-mods/culinary-construct) | ❌ только другие версии/загрузчики |
| CraftTweaker | [CraftTweaker](https://www.curseforge.com/minecraft/mc-mods/crafttweaker) | ❌ только другие версии/загрузчики |
| IndustrialCraft 2 | [Industrial Craft](https://www.curseforge.com/minecraft/mc-mods/industrial-craft) | ❌ только другие версии/загрузчики |
| Chance Cubes | [Chance Cubes](https://www.curseforge.com/minecraft/mc-mods/chance-cubes) | ❌ только другие версии/загрузчики |
| ArmorPlus | [ArmorPlus](https://www.curseforge.com/minecraft/mc-mods/armorplus) | ❌ только другие версии/загрузчики |
| Redstone Paste | [Redstone Paste](https://www.curseforge.com/minecraft/mc-mods/redstone-paste) | ❌ только другие версии/загрузчики |
| Potion Fingers | [Potion Fingers](https://www.curseforge.com/minecraft/mc-mods/potion-fingers) | ❌ только другие версии/загрузчики |
| The Camping Mod | [The Camping Mod](https://www.curseforge.com/minecraft/mc-mods/the-camping-mod) | ❌ только другие версии/загрузчики |
| Vending Block | [Vending block](https://www.curseforge.com/minecraft/mc-mods/vending-block) | ❌ только другие версии/загрузчики |
| Moar Signs | [MoarSigns](https://www.curseforge.com/minecraft/mc-mods/moarsigns) | ❌ только другие версии/загрузчики |
| Dragon Mounts | [Dragon Mounts](https://www.curseforge.com/minecraft/mc-mods/dragon-mounts) | ❌ только другие версии/загрузчики |
| HBM Nuclear Tech | [Hbm's Nuclear Tech Mod](https://www.curseforge.com/minecraft/mc-mods/hbms-nuclear-tech-mod) | ❌ только другие версии/загрузчики |
| Vic's Modern Warfare | [—](https://www.curseforge.com/minecraft/mc-mods/vics-modern-warfare) | ❌ проект не найден по слагу |
| Elemental Creepers | [Elemental Creepers](https://www.curseforge.com/minecraft/mc-mods/elemental-creepers) | ❌ только другие версии/загрузчики |
| Extra Golems | [Extra Golems](https://www.curseforge.com/minecraft/mc-mods/extra-golems) | ❌ только другие версии/загрузчики |
| Blockbuster | [Blockbuster](https://www.curseforge.com/minecraft/mc-mods/blockbuster) | ❌ только другие версии/загрузчики |
| Aperture | [Aperture](https://www.curseforge.com/minecraft/mc-mods/aperture) | ❌ только другие версии/загрузчики |
| Decocraft | [Decocraft](https://www.curseforge.com/minecraft/mc-mods/decocraft) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| NotEnoughIDs | [NotEnoughIDs](https://www.curseforge.com/minecraft/mc-mods/notenoughids) | ❌ только другие версии/загрузчики |
| FastWorkbench | [FastWorkbench](https://www.curseforge.com/minecraft/mc-mods/fastworkbench) | ❌ только другие версии/загрузчики |
| Tom's Storage | [Tom's Simple Storage Mod](https://www.curseforge.com/minecraft/mc-mods/toms-storage) | ❌ только другие версии/загрузчики |
| Handcrafted | [Handcrafted](https://www.curseforge.com/minecraft/mc-mods/handcrafted) | ❌ только другие версии/загрузчики |
| Another Furniture | [Another Furniture](https://www.curseforge.com/minecraft/mc-mods/another-furniture) | ❌ только другие версии/загрузчики |
| Chipped | [—](https://www.curseforge.com/minecraft/mc-mods/chipped) | ❌ проект не найден по слагу |
| Farmer's Delight | [Farmer's Delight](https://www.curseforge.com/minecraft/mc-mods/farmers-delight) | ❌ только другие версии/загрузчики |
| Beautify | [—](https://www.curseforge.com/minecraft/mc-mods/beautify) | ❌ проект не найден по слагу |
| Create | [Create](https://www.curseforge.com/minecraft/mc-mods/create) | ❌ только другие версии/загрузчики |
| Alex's Mobs | [—](https://www.curseforge.com/minecraft/mc-mods/alexs-mobs) | ❌ проект не найден по слагу |
| Point Blank | [—](https://www.curseforge.com/minecraft/mc-mods/point-blank) | ❌ проект не найден по слагу |
| Twilight Forest | [—](https://www.curseforge.com/minecraft/mc-mods/twilight-forest) | ❌ проект не найден по слагу |
| Minecraft Comes Alive | [MCA Reborn [Fabric/Forge]](https://www.curseforge.com/minecraft/mc-mods/minecraft-comes-alive-reborn) | ✅ файл под 26.1.2 Fabric есть |
| Supplementaries | [Supplementaries](https://www.curseforge.com/minecraft/mc-mods/supplementaries) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| Waystones | [Waystones](https://www.curseforge.com/minecraft/mc-mods/waystones) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| Macaw's Furniture | [Macaw's Furniture](https://www.curseforge.com/minecraft/mc-mods/macaws-furniture) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| Macaw's Doors | [Macaw's Doors](https://www.curseforge.com/minecraft/mc-mods/macaws-doors) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| Macaw's Windows | [Macaw's Windows](https://www.curseforge.com/minecraft/mc-mods/macaws-windows) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| Macaw's Roofs | [Macaw's Roofs](https://www.curseforge.com/minecraft/mc-mods/macaws-roofs) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| Macaw's Bridges | [Macaw's Bridges](https://www.curseforge.com/minecraft/mc-mods/macaws-bridges) | ✅ файл под 26.1.2 Fabric есть (уже взят с Modrinth) |
| Macaw's Fences and Walls | [—](https://www.curseforge.com/minecraft/mc-mods/macaws-fences-and-walls) | ❌ проект не найден по слагу |
| Twilight Forest (вариант 1) | [The Twilight Forest](https://www.curseforge.com/minecraft/mc-mods/the-twilight-forest) | ✅ файл под 26.1.2 Fabric есть |
| Twilight Forest (вариант 2) | [—](https://www.curseforge.com/minecraft/mc-mods/the-twilight-forest-mod) | ❌ проект не найден по слагу |
| Immersive Vehicles (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/immersive-vehicles-1-12-2) | ❌ проект не найден по слагу |
| Immersive Vehicles (вариант 2) | [—](https://www.curseforge.com/minecraft/mc-mods/mts-immersive-vehicles) | ❌ проект не найден по слагу |
| Flan's Mod (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/flans-mod-1-12-2) | ❌ проект не найден по слагу |
| Flan's Mod (вариант 2) | [—](https://www.curseforge.com/minecraft/mc-mods/flans-mod-continued) | ❌ проект не найден по слагу |
| Portal Gun (вариант 1) | [Portal Gun](https://www.curseforge.com/minecraft/mc-mods/portal-gun) | ❌ только другие версии/загрузчики |
| WebDisplays (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/webdisplays-1-12-2) | ❌ проект не найден по слагу |
| Galacticraft (вариант 1) | [Galacticraft Legacy](https://www.curseforge.com/minecraft/mc-mods/galacticraft-legacy) | ❌ только другие версии/загрузчики |
| Galacticraft (вариант 2) | [—](https://www.curseforge.com/minecraft/mc-mods/galacticraft-1-12-2) | ❌ проект не найден по слагу |
| SRParasites (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/srparasites-1-12-2) | ❌ проект не найден по слагу |
| Simply Conveyors (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/simply-conveyors-1-12-2) | ❌ проект не найден по слагу |
| Macaw's Fences and Walls (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/macaws-fences) | ❌ проект не найден по слагу |
| Handcrafted (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/handcrafted-furniture) | ❌ проект не найден по слагу |
| Chipped (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/chipped-1-16) | ❌ проект не найден по слагу |
| Alex's Mobs (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/alexs-mobs) | ❌ проект не найден по слагу |
| Beautify (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/beautify-1-16) | ❌ проект не найден по слагу |
| Point Blank (вариант 1) | [—](https://www.curseforge.com/minecraft/mc-mods/point-blank-1-20) | ❌ проект не найден по слагу |

## 6. Производительность

Что даёт максимум FPS на 26.1.2:

1. **VulkanMod** вместо OpenGL — снимает узкое место драйвера OpenGL, на интегрированной графике и старых GPU прирост кратный; требует драйвер с Vulkan 1.2+.
2. **c2me + lithium + krypton + ferritecore + modernfix + ScalableLux** — прогрев чанков, серверная логика, сеть, память, загрузка, освещение.
3. **moreculling + entityculling + particle core + badoptimizations** — отсечение невидимой геометрии и частиц.
4. **VMP** (very many players) — оптимизация под большое количество сущностей/игроков.
5. Java 25 (G1GC) и выделение памяти: 4–8 GB, `-XX:+UseG1GC`.

Чего в пакете заведомо нет и почему:

- **OptiFine** — несовместим с VulkanMod и в принципе не нужен;
- **Sodium/Iris/Embeddium** — заменяют тот же рендер-слой, что и VulkanMod, вместе не работают;
- шейдеры Iris в VulkanMod не подключаются (у него свой путь рендера).

## 7. Установка

1. Скачать `dist/kompot-9.3-26.1.2-v1.mrpack` из репозитория.
2. Открыть Modrinth App / Prism Launcher / ATLauncher → «Импорт» → выбрать файл.
3. Лаунчер сам скачает моды по ссылкам Modrinth CDN и поставит Fabric.
4. Проверить, что в лаунчере выбран **Java 25** (или новее).
5. Запускать профиль.

## 8. Как обновлять

Всё воспроизводимо через GitHub Actions:

| воркфлоу | что делает |
|---|---|
| `01-inventory.yml` | скачивает исходную сборку с Google Drive, снимает инвентарь модов |
| `02-resolve.yml` | сопоставляет каждый мод сборки с Modrinth под 26.1.2 Fabric |
| `03-verify.yml` | проверяет вручную предложенные аналоги (`mapping/proposals.tsv`) |
| `04-build.yml` | собирает `.mrpack` из базы + `mapping/curated.json`, тянет зависимости |
| `05-update.yml` | по расписанию/вручную пересобирает пак на свежие версии модов |

Чтобы обновить сборку — запустить `05 · Update pack` (или дождаться недельного cron).
Чтобы добавить/убрать мод — править `mapping/curated.json`.

