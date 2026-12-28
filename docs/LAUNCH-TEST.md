# Проверка запуска сборки (headless, без GPU)

Отдельный воркфлоу `07 · Launch test + screenshot` реально запускает собранный
`.mrpack` на раннере GitHub Actions, доводит его до **главного меню** и снимает
скриншот. Это не «синтетический» тест: скачивается ваниль 26.1.2, ставится Fabric
0.20.1, распаковывается пакет — и стартует обычный клиент.

## Результат последнего прогона

| | |
|---|---|
| Пакет | `dist/kompot-9.3-26.1.2-v3.mrpack` — 116 файлов, 306.0 MB |
| Загрузчик | Fabric `0.20.1`, Java **25** (Microsoft OpenJDK 25.0.5.1) |
| Рендер | **VulkanMod 0.6.8+26.1.2** на lavapipe (Mesa 25.x, Vulkan 1.4.354) |
| Модов загружено | **271** (116 jar-ов + вложенные/встроенные библиотеки) |
| До главного меню | **да**, `reached_menu=True`, 69 с от старта процесса |
| Скриншот | [`test/screenshots/main-menu.png`](../test/screenshots/main-menu.png) — 1280×720, «Minecraft 26.1.2 (Modded)» |
| Падений | нет (`crashed=False`) |
| Машиночитаемый результат | [`test/result.json`](../test/result.json), лог — [`test/logs/latest.log`](../test/logs/latest.log) |

![Главное меню](../test/screenshots/main-menu.png)

## Как это устроено

```
xvfb-run -a -s "-screen 0 1280x720x24 -ac +extension GLX +extension RANDR +render" \
  bash scripts/auto_launch.sh <mrpack> <rounds>
```

* **Xvfb** — виртуальный X-сервер (окно GLFW без дисплея не создаётся).
* **mesa-vulkan-drivers** — программный Vulkan (lavapipe); без него VulkanMod
  падает на `VulkanMod Device Manager not initialized`.
* **`VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json`**, `LP_NUM_THREADS=$(nproc)`.
* Окно ровно **1280×720 = размер экрана Xvfb**: если окно меньше, lavapipe отдаёт
  VulkanMod устаревший swapchain и он падает (upstream issue #898).
* `ALSOFT_DRIVERS=null` — без звукового устройства OpenAL не должен искать девайс.
* `ulimit -c 0` + `-XX:-CreateCoredumpOnCrash` — иначе JVM пишет 4-гигабайтный core
  и забивает диск раннера.
* JVM-процессов между раундами не остаётся (`pkill` в конце раунда), иначе два
  живых хипа по 4 ГБ приводят к OOM-kill и обрыву лога.

### Как снимается скриншот

`xwd -root` под Xvfb даёт **чёрный** кадр (VulkanMod рисует в своё окно, а не в root),
а `import` на раннере не работает. Поэтому порядок такой:

1. **F2 внутри клиента** — мод сам пишет PNG реального кадра (`screenshots/*.png`),
   файл копируется в `test/screenshots/main-menu.png` (ждём, пока он до-запишется).
2. `xwd -id <окно игры>` → конвертация в PNG нашим `scripts/xwd2png.py`
   (без ImageMagick; кадр отбраковывается, если он одноцветный).
3. `xwd -root` → тот же конвертер.

Первое модальное окно (например, предупреждение Exordium) закрывается
`xdotool` (Escape + клик по Yes/No), после чего кадр снимается заново.

### Автопоиск виновника падения

`scripts/auto_launch.sh` в одном job-е делает до N кругов: запуск → разбор
`result.json` → если упало, определяется мод-виновник и его jar убирается из
`mods/`, круг повторяется (`test/runtime-skips.txt`). Виновник ищется по трём
признакам:

* `provided by '<modid>' at '<class>'` — падение entrypoint;
* `handler$xxxx$<modid>$…` / `wrapOperation$…` — мод в стеке;
* `FATAL ERROR in native method` → верхний «не-ванильный» класс стека → поиск
  этого `.class` внутри jar-ов пакета.

Падение **внутри `libvulkan_lvp.so`** распознаётся отдельно как баг программного
драйвера, а не пака (тогда круг просто повторяется).

## Что тест нашёл (и что из пака убрано)

| мод | почему не совместим с Vulkan-пакетом |
|---|---|
| AAA Particles 2.2.3 | `@Overwrite` на `Identifier.isValidNamespace` → Moonlight 4.1+ отказывается стартовать (`#invalid:ResourceLocation`) |
| Supplementaries 26.1.2-4.0.4 | VulkanMod не компилирует её пайплайн `supplementaries:pipeline/static_noise` → игра запускается, но кадр полностью чёрный |
| Decocraft 4.0.5 | зовёт сырой OpenGL (`glGenTextures` в `DecoPages.upload`) → `FATAL ERROR in native method`, abort |
| The Cactus Mod 0.16.1 | открывает своё AWT-окно и оборачивает `Minecraft.runTick` → `IndexOutOfBoundsException` в `SwapChain.getColorAttachment` |
| BorderlessVulkan 26.3 | артефакт 26.3-сборки в пакете под 26.1.2, заставляет пересоздавать swapchain |
| Exordium 2.1.1 | сам предупреждает, что не поддерживается; его модальное окно висит поверх главного меню |
| Dynamic Flashlight 3.0.0-beta.1 | требует `minecraft = 26.1` строго — Fabric Loader отклоняет на 26.1.2 |
| Vanilla Plus Armor | зависимости `pckr_engine` не существует ни на Modrinth, ни на CurseForge |
| Moonlight 26.1.2-4.4.7 | убрал из себя вложенный `codecui` (4.4.5 его содержит) → пакет запинен на **4.4.5** |

Полезный вывод: **моды, рисующие через собственные GL-вызовы или свои
render pipeline, под VulkanMod не работают** — это проверяется только реальным
запуском, статический анализ зависимостей такое не ловит.

## Ограничения стенда

* **Нет GPU.** Всё считает lavapipe; FPS и стабильность здесь не показатель
  реальной машины. VulkanMod 0.6.8 периодически падает в
  `SwapChain.getColorAttachment` (issue #898) — это баг драйвера/мода, поэтому
  `auto_launch.sh` делает несколько кругов и считает успех по первому удачному.
* Шейдеры Iris под VulkanMod не работают в принципе, поэтому Sodium/Iris и
  компания в пакет не попадают (отсекаются при сборке).
* Сервер 26.1.2 грузит тот же набор модов; клиентские моды (Zoomify, Malilib,
  Litematica и т. п.) на сервере просто игнорируются.

## Как повторить

* Actions → **07 · Launch test + screenshot** → *Run workflow* (вход `mrpack`,
  `rounds`).
* Локально (нужен X-сервер и Vulkan ≥1.2):

```
python scripts/launch_test.py --mrpack dist/kompot-9.3-26.1.2-v3.mrpack \
  --workdir .launch-test --out test --width 1280 --height 720 --ram 4G
```
