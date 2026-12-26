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
| перенесено на 26.1.2 Fabric | 56 (порты и аналоги) |
| модов в готовом пакете (с базой и зависимостями) | 100 |
| перенести нельзя | 209 |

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
| 3 | `;MutantBeasts-1.12.2-1.0.2-compot-edition.jar` | [mutant-monsters](https://modrinth.com/mod/mutant-monsters) | аналог |
| 4 | `Bookshelf-1.12.2-2.3.590.jar` | [bookshelf-lib](https://modrinth.com/mod/bookshelf-lib) | порт |
| 5 | `CTM-MC1.12.2-1.0.2.31.jar` | [athena-ctm](https://modrinth.com/mod/athena-ctm) | аналог |
| 6 | `Chisel-MC1.12.2-1.0.2.45.jar` | [chisel-reborn](https://modrinth.com/mod/chisel-reborn) | порт |
| 7 | `Clumps-3.1.2.jar` | [clumps](https://modrinth.com/mod/clumps) | порт |
| 8 | `CreativeCore_v1.10.71_mc1.12.2.jar` | [creativecore](https://modrinth.com/mod/creativecore) | порт |
| 9 | `Cuisine-0.5.22-build929-compot-edition.jar` | [herbcraft_cuisine](https://modrinth.com/mod/herbcraft_cuisine) | аналог |
| 10 | `Drones-0.3.1.jar` | [modular-drones](https://modrinth.com/mod/modular-drones) | порт |
| 11 | `ExtraGolems-1.12-7.1.9.jar` | [utility-golems](https://modrinth.com/mod/utility-golems) | аналог |
| 12 | `Fakename+MC1.12.2+v1.1.jar` | [saros-fakename-port](https://modrinth.com/mod/saros-fakename-port) | порт |
| 13 | `Fexcraft Common Library-1.12.57-compot-edition.jar` | [fcl](https://modrinth.com/mod/fcl) | порт |
| 14 | `ItemPhysic_Full_1.4.34_mc1.12.2.jar` | [itemphysic](https://modrinth.com/mod/itemphysic) | порт |
| 15 | `Kiwi-1.12.2-0.5.3.32.jar` | [kiwi](https://modrinth.com/mod/kiwi) | порт |
| 16 | `MmmMmmMmmMmm-1.12-1.14.jar` | [mmmmmmmmmmmm](https://modrinth.com/mod/mmmmmmmmmmmm) | порт |
| 17 | `Morph-1.12.2-7.2.0.jar` | [modern-morph](https://modrinth.com/mod/modern-morph) | аналог |
| 18 | `Particle1.12.2-1.0.0.jar` | [particle-rain](https://modrinth.com/mod/particle-rain) | аналог |
| 19 | `Particlesv.1.0.0for1.12.2-compot-edition.jar` | [aaa-particles](https://modrinth.com/mod/aaa-particles) | аналог |
| 20 | `Patchouli-1.0-20.jar` | [patchouli](https://modrinth.com/mod/patchouli) | порт |
| 21 | `PortalGun-1.12.2-7.1.0.jar` | [modern-portal-gun](https://modrinth.com/mod/modern-portal-gun) | порт |
| 22 | `PotionFingers-r1.0-7.jar` | [potion-ring-reforged](https://modrinth.com/mod/potion-ring-reforged) | аналог |
| 23 | `Schematica-1.12.2-1.8.0.169-universal.jar` | [litematica](https://modrinth.com/mod/litematica) | аналог |
| 24 | `Stairs-1.12.2-b18.jar` | [macaws-stairs](https://modrinth.com/mod/macaws-stairs) | аналог |
| 25 | `]-XL_Food_Mod_1.12.2_1.9.2.jar` | [tasty-vanilla](https://modrinth.com/mod/tasty-vanilla) | аналог |
| 26 | `^-vehicle-mod-0.44.1-1.12.2.jar` | [fvtm](https://modrinth.com/mod/fvtm) | порт |
| 27 | `aperture-1.8.2-1.12.2.jar` | [aperture-ce](https://modrinth.com/mod/aperture-ce) | порт |
| 28 | `betterbiomeblend-1.12.2-1.1.7-forge.jar` | [better-biome-blend](https://modrinth.com/mod/better-biome-blend) | порт |
| 29 | `buildcraft-core-7.99.24.8.jar` | [buildcraft-unofficial](https://modrinth.com/mod/buildcraft-unofficial) | порт |
| 30 | `c-locks-2.5-compot-edition.jar` | [simple-locks](https://modrinth.com/mod/simple-locks) | аналог |
| 31 | `camera-1.0.11.jar` | [cameraoverhaul](https://modrinth.com/mod/cameraoverhaul) | аналог |
| 32 | `f-ColossalChests-1.12.2-1.7.3.jar` | [colossal-chests](https://modrinth.com/mod/colossal-chests) | порт |
| 33 | `fairylights-2.1.10-1.12.2.jar` | [fairy-lights-fabric](https://modrinth.com/mod/fairy-lights-fabric) | порт |
| 34 | `fancymenu_forge_2.14.9_MC_1.12-1.12.2-compot-edition.jar` | [fancymenu](https://modrinth.com/mod/fancymenu) | аналог |
| 35 | `flashlight-1.1.2.jar` | [dynamic-flashlight](https://modrinth.com/mod/dynamic-flashlight) | аналог |
| 36 | `furniture-6.3.2-1.12.2-compot-edition.jar` | [macaws-furniture](https://modrinth.com/mod/macaws-furniture) | аналог |
| 37 | `g-armorplus-1.12.2-11.27.0.68-compot-edition.jar` | [vanilla-plus-armor](https://modrinth.com/mod/vanilla-plus-armor) | аналог |
| 38 | `grapplemod-1.12.2-v12.3-compot-edition.jar` | [yori3os-grappling-hooks](https://modrinth.com/mod/yori3os-grappling-hooks) | аналог |
| 39 | `gravestone-1.10.3.jar` | [pneumono_gravestones](https://modrinth.com/mod/pneumono_gravestones) | порт |
| 40 | `hole_filler_mod-1.2.4.1-mc_1.12.2-forge-compot-edition.jar` | [hole-filler-mod](https://modrinth.com/mod/hole-filler-mod) | порт |
| 41 | `ironchest-1.12.2-7.0.67.844-compot-edition.jar` | [ironchest](https://modrinth.com/mod/ironchest) | порт |
| 42 | `konkrete_forge_1.6.1_MC_1.12-1.12.2.jar` | [konkrete](https://modrinth.com/mod/konkrete) | аналог |
| 43 | `magic-mirror-1.12.2-0.0.4.0.jar` | [qds-magic-mirror](https://modrinth.com/mod/qds-magic-mirror) | порт |
| 44 | `mcef-1.12.2-1.11b.jar` | [mcef-modern](https://modrinth.com/mod/mcef-modern) | порт |
| 45 | `movingelevators-1.4.12-forge-mc1.12.jar` | [moving-elevators](https://modrinth.com/mod/moving-elevators) | порт |
| 46 | `n-multistorage_1.12.0_1.4.11.jar` | [storagedrawers](https://modrinth.com/mod/storagedrawers) | порт |
| 47 | `replaymod-1.12.2-2.6.12.jar` | [replaymod](https://modrinth.com/mod/replaymod) | порт |
| 48 | `ruby-2.1.jar` | [ruby-blocks-items](https://modrinth.com/mod/ruby-blocks-items) | порт |
| 49 | `sdrones-1.3.1.jar` | [modular-drones](https://modrinth.com/mod/modular-drones) | порт |
| 50 | `securitycraft-v1.9.6-compot-edition.jar` | [securitycraft-fabric](https://modrinth.com/mod/securitycraft-fabric) | порт |
| 51 | `simplezoom-1.12.2-1.3.2-universal.jar` | [simplezoomx](https://modrinth.com/mod/simplezoomx) | аналог |
| 52 | `stacksize-1.12.2-1.0.jar` | [stacksize](https://modrinth.com/mod/stacksize) | порт |
| 53 | `tlskincape_1.12.2-1.4.jar` | [capes](https://modrinth.com/mod/capes) | аналог |
| 54 | `vending-1.12.2-3.0.0.0.jar` | [fsmm-shop-block](https://modrinth.com/mod/fsmm-shop-block) | аналог |
| 55 | `worldedit-forge-mc1.12-6.1.8-dist.jar` | [worldedit](https://modrinth.com/mod/worldedit) | порт |
| 56 | `y-Fureniku's Roads-1.0-compot-edition.jar` | [the-roads-more-travelled](https://modrinth.com/mod/the-roads-more-travelled) | аналог |
| 57 | `y-The Cactus Mod-1.2.1-compot-edition.jar` | [cactus](https://modrinth.com/mod/cactus) | порт |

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
| 11 | `;-malisisdoors-1.12.2-7.3.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 12 | `A+Little+Extra+Tiles-1.0.20-1.jar` | нет сборки под 26.1.2 на Modrinth |
| 13 | `Apocalypse-Content Pack-1.12.2-5.10.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 14 | `Aquaculture-1.12.2-1.6.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 15 | `AutoRegLib-1.3-32.jar` | нет сборки под 26.1.2 на Modrinth |
| 16 | `AwesomeDiamondTools1.12.2-3.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 17 | `Baubles-1.12-1.5.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 18 | `BearGryllsFanaticUpdate1.12.21.0.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 19 | `BedrockMiner-1.12.2-(v.1.0.5).jar` | нет сборки под 26.1.2 на Modrinth |
| 20 | `BiblioCraft[v2.4.5][MC1.12.2].jar` | нет сборки под 26.1.2 на Modrinth |
| 21 | `BlackHoleStorage-1.12.2-12.3.35.jar` | нет сборки под 26.1.2 на Modrinth |
| 22 | `BlocksAlpha-V1.8-1.12.2.jar` | отброшено: ложное совпадение: BlocksAlpha — это набор блоков, а не мод на тропинки |
| 23 | `CMDCam_v1.4.12_mc1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 24 | `CasinoCraft_1.12.2_v09.jar` | нет сборки под 26.1.2 на Modrinth |
| 25 | `Chameleon-1.12-4.1.3.jar` | отброшено: ложное совпадение: Chameleon — библиотека McJty |
| 26 | `Cheaty-Tools-1.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 27 | `CoffeeSpawner-1.12-1.0.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 28 | `ColorUtility-universal-1.0.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 29 | `ColorfulLamps_1.12.2_1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 30 | `Costume-1.12.2-1.0.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 31 | `CraftTweaker2-1.12-4.1.20.jar` | нет сборки под 26.1.2 на Modrinth |
| 32 | `Cucumber-1.12.2-1.1.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 33 | `CyclopsCore-1.12.2-1.5.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 34 | `DoggyTalents-1.12.2-1.15.1.6.jar` | нет сборки под 26.1.2 на Modrinth |
| 35 | `ElectroblobsWizardry-4.3.4-MC1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 36 | `ElementalCreepers_1.12_v4.3.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 37 | `Emeralds-1.12.2-b2.jar` | отброшено: ложное совпадение: Emeralds — броня/инструменты из изумрудов |
| 38 | `EvenMoreTNT-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 39 | `FastWorkbench-1.12.2-1.7.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 40 | `Flan's Mod-1.12.2-5.10.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 41 | `Forgelin-1.8.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 42 | `Fortit-decoration-school-furniture-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 43 | `Furenikus_Cities-1.0.0-beta-2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 44 | `FutureVersions v1.3.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 45 | `Galacticraft-Planets-1.12.2-4.0.2.281.jar` | нет сборки под 26.1.2 на Modrinth |
| 46 | `GalacticraftCore-1.12.2-4.0.2.281.jar` | нет сборки под 26.1.2 на Modrinth |
| 47 | `GamemodeKeybind.jar` | нет сборки под 26.1.2 на Modrinth |
| 48 | `GeneralMod.jar` | нет сборки под 26.1.2 на Modrinth |
| 49 | `GiacomosExperienceSeedling-1.12.2-1.2.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 50 | `Globe-1.12.2-0.0.1.jar` | отброшено: ложное совпадение: Globe 1.12.2 — декоративный глобус, Big Globe — генератор мира |
| 51 | `HarbourMania_1.12.2_1.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 52 | `Home_Security_Mod_1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 53 | `Immersive Vehicles Vanity-1.12.2-pre-2.4.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 54 | `Immersive Vehicles-1.12.2-22.18.0-pre.jar` | нет сборки под 26.1.2 на Modrinth |
| 55 | `ImmersiveEngineering-0.12-98-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 56 | `IndustrialRenewal_1.12.2-0.13.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 57 | `JumpPlates_1.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 58 | `JustMoreCakes-2.0_MC1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 59 | `JustSandwich_1.12.2_1.2.1.jar.jar` | нет сборки под 26.1.2 на Modrinth |
| 60 | `LittleTiles_v1.5.4_mc1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 61 | `LivingExpMod1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 62 | `LosV0.1.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 63 | `Lots-of-Things-V1.4.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 64 | `LunatriusCore-1.12.2-1.2.0.42-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 65 | `M.D.VideoGameConsolesMod1.12.21.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 66 | `MCMultiPart-2.5.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 67 | `MTS_Heavy_Industrial_by_AdamRK_1.9.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 68 | `MTS_Official_Pack_V23.jar` | нет сборки под 26.1.2 на Modrinth |
| 69 | `Mecha+Parts-Content+Pack-1.12.2-5.7.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 70 | `MoarSigns-1.12.2-6.0.0.11.jar` | нет сборки под 26.1.2 на Modrinth |
| 71 | `Modern+Warfare-Content+Pack-1.12.2-5.8.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 72 | `MorePlayerModels_1.12.2-(05Dec19)-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 73 | `MultiColoredBlocks-1.12.2-1.9.jar` | нет сборки под 26.1.2 на Modrinth |
| 74 | `NefsMedievalPub+v0.9(1.12.2).jar` | нет сборки под 26.1.2 на Modrinth |
| 75 | `NotEnoughIDs-1.5.4.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 76 | `OnlinePicFrame_v1.5.0-pre1_mc1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 77 | `Ore+Canes+Mod+(v.1.4.2).jar` | нет сборки под 26.1.2 на Modrinth |
| 78 | `PKC-FD-1.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 79 | `Painting-Selection-Gui-Revamped-Mod-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 80 | `Pam's HarvestCraft 1.12.2zg.jar` | нет сборки под 26.1.2 на Modrinth |
| 81 | `PickleTweaks-1.12.2-2.1.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 82 | `Potato-vehicle-Industries-V5.jar` | нет сборки под 26.1.2 на Modrinth |
| 83 | `RailsOfWar_1.12.2_2006_1o1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 84 | `RedstoneFlux-1.12-2.1.0.6-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 85 | `Reeves'sFurnitureMod-3.1.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 86 | `Resynth-1.3.9_Minecraft-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 87 | `RikMuldsCore_1.3.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 88 | `SCM-v1.12.2-1.0.04a-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 89 | `SandyOres1.12.21.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 90 | `Simple+Parts-Content+Pack-1.12.2-5.7.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 91 | `Slab_Machines-1.0.7.jar` | нет сборки под 26.1.2 на Modrinth |
| 92 | `SubLib-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 93 | `SuperTNT_1.12.2_1.0.1_2.jar` | нет сборки под 26.1.2 на Modrinth |
| 94 | `Surge-1.12.2-2.0.79.jar` | отброшено: ложное совпадение: Surge в сборке — оптимизатор, а не зачарование |
| 95 | `TexFix+V-1.12-4.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 96 | `TheCampingMod_2.4.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 97 | `TheColoredBlocks.jar` | нет сборки под 26.1.2 на Modrinth |
| 98 | `Titan-Content+Pack-1.12.2-5.7.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 99 | `Trapcraft_1.12_v2.4.3a_universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 100 | `Trin Decor Pack-1.12.2-2.1.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 101 | `Useful_Glasses_Mod_1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 102 | `VanillaFix-1.0.10-150.jar` | нет сборки под 26.1.2 на Modrinth |
| 103 | `VariedCommodities_1.12.2(21nov19).jar` | нет сборки под 26.1.2 на Modrinth |
| 104 | `XpHolder-1.0.1-mc1.12.x.jar` | нет сборки под 26.1.2 на Modrinth |
| 105 | `Zombie-Content+Pack-1.12.2-5.8.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 106 | `[InstantMassiveStructuresMod-compot-edition].jar` | нет сборки под 26.1.2 на Modrinth |
| 107 | `]-Soviet-Era-0.4-b26-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 108 | `]-Stupid Things-1.12.2-1.1.6-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 109 | `]-chiseled-me-1.12-3.0.0.0-git-7c6a1ba.jar` | нет сборки под 26.1.2 на Modrinth |
| 110 | `_MixinBootstrap-1.1.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 111 | `_supermartijn642corelib-1.1.20a-forge-mc1.12.jar` | нет сборки под 26.1.2 на Modrinth |
| 112 | `a-Decocraft-2.6.3_1.12.2-misc-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 113 | `a-PTRLib-1.0.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 114 | `acid.jar` | отброшено: не подтверждено, что это тот же acid.jar |
| 115 | `alwayseat-1.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 116 | `any_dimension_mod_v1.3.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 117 | `architecturecraft-1.12-3.95-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 118 | `asgardmod2.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 119 | `astikorcarts-1.12.2-0.1.2.7.jar` | нет сборки под 26.1.2 на Modrinth |
| 120 | `b-Decocraft-2.6.3_1.12.2-architecture-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 121 | `b-ExtraBitManipulation-1.12.2-3.4.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 122 | `b-spectrite-1.6.6-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 123 | `blockbuster-2.7.1-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 124 | `blockcraftery-1.12.2-1.3.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 125 | `bookworm+-+2.2.0+(1.12.2).jar` | нет сборки под 26.1.2 на Modrinth |
| 126 | `buildcraft-builders-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 127 | `buildcraft-compat-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 128 | `buildcraft-energy-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 129 | `buildcraft-factory-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 130 | `buildcraft-robotics-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 131 | `buildcraft-silicon-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 132 | `buildcraft-transport-7.99.24.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 133 | `c-extraons-5.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 134 | `c-gemmod-1.0.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 135 | `cactus_vehicle_pack_v5.1_1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 136 | `carryon-1.12.2-1.12.7.23.jar` | отброшено: другой мод, Carry On не портирован |
| 137 | `clientfixer-1.12.2-1.9.jar` | нет сборки под 26.1.2 на Modrinth |
| 138 | `compactxpbottles-1.12.2-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 139 | `crackedzombiemod-1.12.2-3.8.1-95.jar` | нет сборки под 26.1.2 на Modrinth |
| 140 | `creativefirework-1.0.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 141 | `ctrades-1.3.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 142 | `culinaryconstruct-1.3.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 143 | `d-flatcoloredblocks-mc1.12-6.8-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 144 | `davincisvessels-1.12-6.340-full-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 145 | `df-roads-1.4-mc1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 146 | `dynamictransport-1.0.2-alpha.jar` | нет сборки под 26.1.2 на Modrinth |
| 147 | `experienceore-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 148 | `extendedIllagers-1.0.3.jar` | нет сборки под 26.1.2 на Modrinth |
| 149 | `extraanvils-0.9-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 150 | `foamfix-0.10.15-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 151 | `foamflower-1.12.2-1.0.0.0-beta1.jar` | нет сборки под 26.1.2 на Modrinth |
| 152 | `forgottenitems-1.12.2-1.2.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 153 | `g-ChanceCubes-1.12.2-5.0.2.345-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 154 | `g-ExtraGems+1.12.2++(v.1.2.4)-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 155 | `g-HammerLib-1.12.2-2.0.6.37-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 156 | `g-bedrocktools2-1.2.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 157 | `g-chiselsandbits-14.32.jar` | нет сборки под 26.1.2 на Modrinth |
| 158 | `g-device-mod-0.4.1-1.12.2-compot-edition.jar` | отброшено: ложное совпадение с g-device-mod |
| 159 | `g-engineersdecor-1.12.2-1.1.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 160 | `g-extraalchemy-forge-1.12-build11-0.5.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 161 | `g-industrialcraft-2-2.8.221-ex112-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 162 | `g-soggytransportation+-+AB-1.0+(1.12.2)-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 163 | `iChunUtil-1.12.2-7.2.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 164 | `immersive_Pokers_Garage_1.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 165 | `jewellery-1.0.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 166 | `kidnapmod-1.12.2-1.1.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 167 | `kjlib-1.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 168 | `leckmv-1.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 169 | `lightning_bolt-1.12-1.0-compot-edition.jar` | отброшено: не подтверждено соответствие lightning_bolt |
| 170 | `literalascension-1.12.2-2.0.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 171 | `llibrary-1.7.19-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 172 | `loadmyresources_forge_1.0.4_MC_1.12-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 173 | `lucky-block-forge-1.12.2-2.0.jar` | отброшено: Lucky Block Reborn — датапак-переосмысление, не тот же мод |
| 174 | `malisiscore-1.12.2-6.5.1.jar` | нет сборки под 26.1.2 на Modrinth |
| 175 | `mclib-2.4.3-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 176 | `mcpaint-1.2.3.jar` | отброшено: ложное совпадение: mcpaint — мод на картины |
| 177 | `metamorph-1.4-1.12.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 178 | `micdoodlecore-1.12.2-4.0.2.281.jar` | нет сборки под 26.1.2 на Modrinth |
| 179 | `minerva-library-1.0.13.jar` | нет сборки под 26.1.2 на Modrinth |
| 180 | `more_experience_[1.12.2]_v.1.9.0-BETA.jar` | отброшено: ложное совпадение с more_experience |
| 181 | `movingworld_1.12_6.342.jar` | нет сборки под 26.1.2 на Modrinth |
| 182 | `mowziesmobs-1.5.8.jar` | нет сборки под 26.1.2 на Modrinth |
| 183 | `mysticallib-1.12.2-1.2.0.jar` | отброшено: ложное совпадение: mysticallib — библиотека Mystical World |
| 184 | `n-MoreRoadV3.0.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 185 | `obfuscate-0.4.2-1.12.2.jar` | отброшено: ложное совпадение: Obfuscate — мод на сидение/лестницы |
| 186 | `phosphor-1.12.2-0.2.6+build50-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 187 | `plonk-1.12.2-10.0.4.jar` | нет сборки под 26.1.2 на Modrinth |
| 188 | `rainbowemeralds-1.0.0-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 189 | `rainbowitems-1.12.2-1.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 190 | `rainbowmods1.12.2vat_armour.jar` | нет сборки под 26.1.2 на Modrinth |
| 191 | `redstonepaste_mc1.12_1.7.5.jar` | нет сборки под 26.1.2 на Modrinth |
| 192 | `safesafes-1.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 193 | `shetiphiancore_1.12.0_3.5.9.jar` | нет сборки под 26.1.2 на Modrinth |
| 194 | `speedyladders-1.12.2-8.jar` | нет сборки под 26.1.2 на Modrinth |
| 195 | `stonechests-1.0.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 196 | `supermartijn642configlib-1.1.8-forge-mc1.12.jar` | нет сборки под 26.1.2 на Modrinth |
| 197 | `thedragonlib-1.12.2-5.3.0.jar` | нет сборки под 26.1.2 на Modrinth |
| 198 | `tschipplib-1.12.2-1.1.6.jar` | нет сборки под 26.1.2 на Modrinth |
| 199 | `tweakergui-1.12.2-0.5-beta.jar` | нет сборки под 26.1.2 на Modrinth |
| 200 | `twilightforest-1.12.2-3.11.1021-universal.jar` | нет сборки под 26.1.2 на Modrinth |
| 201 | `wallpapercraft-1.0.1-alpha.jar` | нет сборки под 26.1.2 на Modrinth |
| 202 | `webdisplays-1.12.2-1.1-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 203 | `wildlyeat-1.6.jar` | нет сборки под 26.1.2 на Modrinth |
| 204 | `xpteleporters-1.12.2-2.0.2.jar` | нет сборки под 26.1.2 на Modrinth |
| 205 | `y-PaintingMod-MC1.12.2-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 206 | `y-SRParasites-1.12.2v1.9.5-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 207 | `y-SimplyConveyors-4.0.4-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 208 | `y-simpleplanes-1.12.2-3.0.1.7-compot-edition.jar` | нет сборки под 26.1.2 на Modrinth |
| 209 | `z-hbm-1.8.4a-G.jar` | нет сборки под 26.1.2 на Modrinth |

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

