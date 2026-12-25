# Changelog

The changes in each release of ss-delta. The downloads and each release's
full notes are on the [releases page](https://github.com/vita-recomps/ss-delta/releases);
[INSTALLING](docs/INSTALLING.md#updating) explains how to update.

## Unreleased

* Added a hold-to-speed-up button (**F3** by default, configurable key or gamepad button/chord in `ss-delta.ini`, and live **2x / 3x / 4x** **Speed-up factor** in **Controls** settings). Automatically disengages during Ad Hoc multiplayer, menus, and system dialogs. [#90](https://github.com/vita-recomps/ss-delta/issues/90)
* Fixed 16:9 clipping on stage load-in mist/streaks, hit blood splatters, and full-screen combat/completion flashes in **Expanded gameplay** on ultrawide displays. [#55](https://github.com/vita-recomps/ss-delta/issues/55)

## 0.9.0 (2026-12-21)

* Press **F4** or hold **L3 + R3** together for one second to open an
  exit prompt. Confirm with Cross or Enter, or resume with Circle or Esc.
  You can remap or disable either shortcut in `ss-delta.ini`.
  [#83](https://github.com/vita-recomps/ss-delta/issues/83)
* Added a **Trophies** tab to the in-game settings menu (F1 or hold Select).
  Check your local player's progress by grade, browse trophy artwork and
  requirements, and see when you earned each trophy. Use Left/Right to filter
  by unlock status or press Cross to reveal a hidden trophy until you move
  away. [#85](https://github.com/vita-recomps/ss-delta/issues/85)
* The build no longer exhausts the memory of PCs that have little of it: the setup compiles with
  as many parallel jobs as the memory allows (about 2 GB per job) and says the number in the log,
  a compiler that stops without a message now names its exit code and suggests `--jobs 1` instead
  of looking like a compile error of whatever file happened to be running, and the update window
  keeps a `--jobs` given to it. [#84](https://github.com/vita-recomps/ss-delta/issues/84)
* Crash and terminate handlers now wait for the async log queue to flush (with a direct OS-level fallback on Windows) so `Crash summary:` is preserved in `vita3k.log` before the process exits. [#86](https://github.com/vita-recomps/ss-delta/issues/86)

* Changed the project license to [MITNC-1.0](LICENSE).

## 0.8.3 (2026-12-14)

* Fixed Princeling’s Claw+ and other multi-hit slashes dealing extra damage above 30 FPS. Rebuild the native game code to apply the fix. [#82](https://github.com/vita-recomps/ss-delta/issues/82)
* Fixed a gravity bug that could leave the player stuck in midair after a knockdown, including when an archfiend broke Primordial Bedrock. This could also happen at 30 FPS. Rebuild the native game code to apply the fix. [#81](https://github.com/vita-recomps/ss-delta/issues/81) [#82](https://github.com/vita-recomps/ss-delta/issues/82)
* Fixed ultrawide layout issues in **Expanded gameplay**. Loading tips and the sepia quest image in the journal keep their proportions. Offering names and icons stay inside the pause menu, and spell prompts follow the selected HUD placement. Both hands and their Life and Magic labels now appear together when choosing Save or Sacrifice. [#55](https://github.com/vita-recomps/ss-delta/issues/55)

## 0.8.2 (2026-12-13)

* Added **Display → HUD placement** for Expanded gameplay on wide screens. Balanced keeps the HUD within a centered 21:9 area. Choose Centered for the original layout or Screen edges to use the full width. [#55](https://github.com/vita-recomps/ss-delta/issues/55)
* Expanded real-time quest introductions and player arrival. Fixed flickering during the loading flash and the narrow dark overlay when entering or leaving Mind’s Eye.
* Updated the native game code. Rebuild from the installed game to enable expanded introductions.

## 0.8.1 (2026-12-13)

* Fixed a flicker in **Expanded gameplay** that briefly squeezed the quest view between black bars, especially at high frame rates. The world, HUD and final picture now use the same aspect ratio for each frame. [#55](https://github.com/vita-recomps/ss-delta/issues/55#issuecomment-7669426014)
* Backported Vulkan fixes from upstream Vita3K through [utakata #5](https://github.com/vita-recomps/utakata/issues/5). The renderer now coordinates access to the graphics queue and waits for each display image to be ready before reusing its presentation semaphore.
* Android now prefers FIFO presentation when VSync is on to avoid stalls on some Adreno devices.
* Fixed resource leaks in shader cleanup, MJPEG decoding, texture replacement and Windows network adapter checks.
* The menu language help now lists Russian and Japanese.

## 0.8.0 (2026-12-12)

Updating from 0.7.5 triggers a one-time native code rebuild. Your saves
and settings carry over.

### New

* **Expanded gameplay** ([#55](https://github.com/vita-recomps/ss-delta/issues/55)).
  Choose Display → Aspect ratio → Expanded gameplay and restart. Quests
  show more scenery on the sides on ultrawide displays and above and below
  on taller screens such as Steam Deck. The HUD keeps its proportions,
  and the journal, menus and movies keep their original framing.
  Original remains the default. FSR disables expansion. Stretch is
  available separately.
* **The Android diagnostics report carries the device state**
  ([#75](https://github.com/vita-recomps/ss-delta/issues/75)): next to the log
  tails it already had, a report now records the diagnostic settings (an
  allowlist — the driver, resolution and frame rate), the screen and its
  refresh rate, memory and storage, the battery's level, charging state and
  temperature, the thermal status and headroom, the GPU driver packages
  installed, the last-modified time of each included log, and the reasons
  Android recorded for the app's earlier exits — enough to tell a hang from a
  crash and to see which driver was in use, without asking the reporter for
  anything else. The included logs now span every run the frontend retains
  (up to five, oldest first), so a report exported after retries still carries
  the session that failed; lines holding a licence key or an Ad Hoc address —
  a configured, unresolved or learned peer address included — are omitted from
  them. The exit history names the process and lists any terminating signal.
  It omits a routine setup exit when Android retains the worker's successful
  completion marker and keeps SIGKILL records with an unknown cause.

### Fixed

* **Null-handle crash in `SceAvPlayer` when exiting during boot**
  ([#76](https://github.com/vita-recomps/ss-delta/issues/76)): exiting from the
  Settings menu shortly after boot could let a guest video thread call
  `sceAvPlayerIsActive` with a stale or closed handle, dereferencing a null
  pointer (`+0x10`). Added null-handle guards to `sceAvPlayerIsActive` and eight
  sibling `SceAvPlayer` exports (`sceAvPlayerClose`, `sceAvPlayerCurrentTime`,
  `sceAvPlayerGetStreamInfo`, `sceAvPlayerPause`, `sceAvPlayerResume`,
  `sceAvPlayerSetLooping`, `sceAvPlayerStart`, `sceAvPlayerStop`).
* **Android setup no longer trips over a picked file that is gone**
  ([utakata #6](https://github.com/vita-recomps/utakata/issues/6), shared
  setup code): the files picked for setup are kept between attempts, so a
  file deleted or moved since it was picked failed the whole install; it is
  now left out, said in the log, and a file picked twice installs once.
* **The version check now says what an unknown `eboot.bin` is**: a repack or
  a dump left encrypted carries an executable this port can't run, and the
  old message told the player to install an update their dump already had.
* **The Android gyro and accelerometer axes match the screen**
  ([#77](https://github.com/vita-recomps/ss-delta/issues/77)): the
  single-game frontend never passed the device's display rotation to the
  motion state, so the sensor data stayed in the device's natural frame and
  the gyro read 90 degrees off on a landscape phone or handheld — tilting
  sideways looked up and down and vice versa. The frontend now pulls the
  rotation when the game's window appears and pushes it on resume and on a
  rotation change, turning the sensor axes to match the screen.

## 0.7.5 (2026-12-07)

### New

* **Automatic updates and incremental code rebuilds**
  ([#70](https://github.com/vita-recomps/ss-delta/issues/70)): unpacking a new
  desktop release over an existing folder and launching the game now handles
  updates automatically—no manual `--install`, no dump re-selection, and no
  internet connection required.
  * Releases ship `setup/native-build.json` with overall and per-module build
    fingerprints (shared by desktop and Android). Updates that don't change
    recompiled code launch straight into the game with zero rebuild.
  * Updates that change recompiled code open a focused, localized update
    window (`UpdateWindow`), rebuild only the changed modules using kept local
    `<id>/elfdumps/` (or a one-time automatic ELF dump from `fs/` when
    upgrading from v0.7.4 or earlier), atomically replace the updated modules,
    and launch the game when finished.
  * RecompLauncher's `--dump ... --progress` setup step skips rebuilding on
    front-end-only updates and takes the incremental update path on
    code-changing updates.
  * Android's on-device builder (`android-setup.py`) shares the same
    per-module diff so `eboot`-only updates skip recompiling the other nine
    modules.

### Fixed

* **Crash when saving an imported save file on Android**
  ([#71](https://github.com/vita-recomps/ss-delta/issues/71)): save files
  copied manually into Android's `Android/data/...` folder can be readable by
  the app (`-rw-r--r--` / `-rw-r-----` owned by `shell:ext_data_rw`) but not
  writable in place; previously `open_file()` returned a valid descriptor with
  a null `FILE*`, causing Bionic FORTIFY to abort in `fwrite()` on save.
  `open_file()` now replaces read-only files in writable directories with an
  app-owned writable copy on `EACCES`, rejects failed opens instead of storing
  a null `FILE*`, and guards `FileStats::write()`/`truncate()`. Also updated
  `saves.cpp` to write atomically via a temp file and fixed the US/EU imported
  slot icon case (`icon_G_us.png`) for case-sensitive filesystems.

* **Outdated `eboot` feature guard**: added `high_fps_physics_and_result` to
  `expected_eboot_features` in `native_resolution.h` and added a consistency
  test (`tools/test_override_features.py`) against `overrides/eboot.json` so
  the list cannot silently drift again.

## 0.7.4 (2026-12-06)

### Fixed

* **High frame rate physics, Lure Plant pull speed, and stage result screen**
  ([#69](https://github.com/vita-recomps/ss-delta/issues/69)): fixed several
  frame-rate-dependent regressions above 30 fps in `overrides/eboot.json`
  (feature `high_fps_physics_and_result`; requires rebuilding the recompiled
  `eboot` module):
  * **Lure Plant (`吸引草`) pull speed**: the gimmick updater (`0x8157046a`)
    already scaled pull strength by `dt`, while `Character::Update` and the
    four gravity movers multiplied `f_81571c8a`'s output by `dt * 30` a second
    time (4× slower at 120 fps). Cancelling the extra `k = clamp(dt * 30, 0, 1)`
    factor at those five sites restores identical pull speed across 30/60/120
    fps (`2.82` / `2.83` / `2.84 u/s`).
  * **Shared character physics (`Character::Update` and all 5 movers)**: scaled
    the unscaled `0.1f` per-frame floor nudge in `Character::Update`
    (`0x81367338`), replaced unscaled `0.85f` per-frame impulse damping on
    `[chara + 0x1418]` with `0.85^k` across all five movers, and scaled
    unscaled per-frame gravity accumulation into `[chara + 0x13f8]` inside all
    four gravity movers (subsuming the #14/#52 per-caller `k^2` overrides across
    all 7 callers of `f_8136eeca`).
  * **Stage result screen (`BattleResultTask::Update`, `0x817409a8`)**:
    replaced the six per-frame `-1` wait-timer decrements with a 30 Hz
    fractional accumulator and scaled the `+0.05f/frame` bar lerp by `k` (with
    code-size-keyed variant addresses in `recompile.py` covering both US/EU and
    Asia 1.30).

* **Spirits' Flamebulb now blooms when cast**
  ([#65](https://github.com/vita-recomps/ss-delta/issues/65)): Delta had moved
  Spirits' Flamebulb (`1601300`) to its reworked type-35 bulb gimmick before
  commenting it out, leaving its scale/bulb parameters, effect slots, combo
  sub-skills and spawn delay in the original game's layout (so casting it
  consumed a charge without spawning a plant). The built-in Spirits' offerings
  mod (version 5) now copies those Delta type-35 columns from Blaze Bulb (S)
  (`1251000`) while keeping Spirits' Flamebulb's own explosion (`1601301`), and
  existing installs rebuild automatically on next launch.

## 0.7.3 (2026-12-05)

### New

* **Japanese interface**: select **日本語** in desktop or Android setup, or
  under **Game → Menu language** in the settings menu. Setup also selects
  Japanese automatically on Japanese-language systems. The menu language can
  be set independently of the game's text in the US, EU, and Asia editions.
  The Japanese game edition is still unsupported.

* **Russian interface**: choose **Русский** in the desktop or Android setup
  language picker, or under **Game → Menu language** in the settings menu.
  Both work with the stock game in any supported region. The Russian settings
  menu labels the recompiled code page **Нативный код**.

* **DjonMarvel Russian translation** for EU 1.30: the add-on picker
  recognizes the May 2024 rePatch ZIP and ZIPs made by the converter.
  Confirming the import selects Russian for the next launch.
  [Installation and credits](docs/MODS.md#djonmarvel-russian-translation-eu-130).

### Fixed

* **Elemental combo / hit-blur GPU hang and speckle fix on Adreno**
  ([#66](https://github.com/vita-recomps/ss-delta/issues/66)): fixed two USSE
  shader translator bugs triggered by the hit-blur post-processing shader on
  elemental hell shatters (such as Frozen Hell + Lightning Fist). Partial
  packed F16 stores no longer round-trip untouched neighboring 32-bit registers
  through `unpack2xF16`/`pack2xF16` (which flushed integer loop counters to
  zero on Adreno and caused an infinite GPU loop / `VK_ERROR_DEVICE_LOST`), and
  7-bit indexed register operands now scale `idx` by 1 instead of 2 so the
  hit-blur kernel reads its literal table in bounds instead of producing
  speckled noise. Bumped the shader cache version (`vk28`) so existing caches
  rebuild automatically.

* **Setup missing-update guard and failed-build recovery**: importing a base
  dump without the required 1.30 update now reports the missing version before
  downloading firmware, removes an unsupported `eboot.bin` if the version check
  fails, and no longer leaves a half-installed folder that skips the importer
  and launches on the JIT. The desktop setup log now wraps long lines instead
  of clipping them horizontally.

* **Outdated recompiled `eboot` guard** ([#62](https://github.com/vita-recomps/ss-delta/issues/62)):
  when `ss-delta` loads a recompiled `eboot` module that is missing current
  `overrides/eboot.json` fixes (such as after an in-place desktop update without
  rebuilding via `--install`), it now logs a warning listing the missing fixes
  and automatically falls back from `960×544` (`ResoDown 0`) to retail
  `720×408` (`ResoDown 1`) if `graphics_pool` is absent, preventing journal and
  Librom page-transition out-of-memory crashes.

## 0.7.2 (2026-12-02)

### New

* **Android GPU driver setup** ([#56](https://github.com/vita-recomps/ss-delta/issues/56),
  [#58](https://github.com/vita-recomps/ss-delta/issues/58)): added an
  **Install GPU driver…** button on the Android setup screen so custom
  `.adpkg.zip` drivers can be imported on-device before building or after a
  failed code scan without a PC. Expanded the automatic Turnip download offer
  to Adreno 618–699 and Snapdragon G3x Gen 2 (`A32`) with Turnip T23, and to
  Adreno 800–899 (Snapdragon 8 Elite) plus Snapdragon G3 Gen 3 (`A33`) / G2
  Gen 2 (`A22`) with experimental Turnip T30 (Mesa 26.3.0).
* **Android swipe camera** ([#53](https://github.com/vita-recomps/ss-delta/issues/53))
  adds a **Swipe camera** option for the right stick in **Settings → Controls →
  Edit touch layout**. Start a drag in the adjustable swipe area to turn the
  camera. Buttons and marked Vita touch spots take priority.
* **Android launcher and setup** use an adaptive red delta icon and a restyled
  setup screen with clearer primary actions and build progress.
* **640×368 native 3D resolution** is available under **Settings → Display →
  Native 3D resolution**, between 480×272 and 720×408. Restart to apply it.
* **Settings menu and setup translations** for French, Spanish, German,
  Italian, Brazilian Portuguese, Traditional Chinese, Simplified Chinese,
  and Korean, alongside English. The settings menu follows the game language
  by default and has a live **Menu language** override. Desktop and Android
  setup follow the system language when supported and have their own
  language selector. A Chinese-speaking playtester approved the Chinese menu
  and setup translations. The other translations are awaiting playtesting.

### Fixed

* **Android GPU driver recovery and crash diagnostics**
  ([#56](https://github.com/vita-recomps/ss-delta/issues/56),
  [#58](https://github.com/vita-recomps/ss-delta/issues/58)): installing a new
  or updated driver package into `files/drivers/` now automatically resets
  `[debug] gpu_driver` from `system` back to `auto` so it takes effect even
  after an earlier startup crash-guard fallback, and a missing named driver
  falls back to `auto`. Unhandled `SIGSEGV`/`SIGBUS` faults on Android, Linux,
  and macOS now log the faulting PC, LR, `dladdr()` module/symbol, unwound
  backtrace, and a flushed trailing `Crash summary:` line to `vita3k.log`.
* **Android frame pacing** sends Android the selected FPS at launch and when
  it changes in-game. This lets Android choose a compatible display mode,
  such as 120 Hz for 40 fps.
* **Android updates** reuse the installed native game modules when the build
  inputs and runtime ABI match. Updating an on-device build from 0.7.1
  rebuilds once to apply the evade fix below. Setup logs show available RAM,
  compiler workers, and the time spent in each build stage. A successful
  `--android` transfer removes the old on-device build record so the app
  can launch with the PC-built modules.
* **Chinese save dialogs** load firmware fonts from Windows paths with
  Chinese characters and can fall back to another font for individual
  missing glyphs, including `时` and `毕` when creating a save.
* **Falcon Feather / Snowtuft evade distance above 30 fps**
  ([#52](https://github.com/vita-recomps/ss-delta/issues/52)): added recompiler
  overrides (`overrides/eboot.json`, feature `short_teleport_frame_time`) to
  scale the unscaled per-frame gravity step in `ControlShortTeleport`
  (`0x815273de` and `0x81527fe0`, shared across US/EU/AS 1.30) by `k²`
  (`k = clamp(30 × dt, 0, 1)`). Previously, vertical velocity accumulated per
  frame until the collision sweep's floor-slide cutoff (`dot > 0.99`) crushed
  forward movement at 60/90/120 fps. Rebuilding the eboot module applies the
  fix; 30 fps behavior is unchanged.

## 0.7.1 (2026-11-30)

### Fixed
* **Throw offering crash during Kalem's and Calixto's quests**
  ([#49](https://github.com/vita-recomps/ss-delta/issues/49)): packaged-mod CSV
  merging no longer strips matching continuation lines from stock table rows,
  fixing the crash when any player or ally casts Medium Elemental Throw
  offerings (such as Kalem's Icerose Thorn (M) in *A Voice Lost Ch. 1* or
  Calixto's Flamefiend's Arrowhead (M)). Existing installs with
  `[game] spirits_offerings = true` automatically restore the stripped rows in
  `ux0/rePatch/<title ID>/resource/data/pack/mount/retail/archive_patch3.pk`
  on next launch (upgrading `spirits-offerings` to version 4).
* **Chinese save dialogs** use the Chinese firmware font first, so characters
  such as `毕` in `读取完毕。` display correctly after loading a save.
* **Startup crash from corrupted or truncated Vulkan pipeline/shader caches**
  ([#48](https://github.com/vita-recomps/ss-delta/issues/48)):
  `pipeline-cache-*.dat` and `hashs-*.dat` are now written atomically via
  temporary files and validated before loading; if Vulkan rejects a cached
  pipeline blob, the corrupt cache is discarded and rebuilt instead of crashing
  on launch.
* **Crash log summary for truncated reports**: Windows crash and
  `std::terminate` handlers now append a compact single-line `Crash summary:`
  (exception/error reason and top stack frames) at the end of `vita3k.log` so
  tail-truncated crash reports retain the faulting location.
* **Android setup clarity, live recompilation progress, and build-step
  persistence** ([#51](https://github.com/vita-recomps/ss-delta/issues/51)):
  setup steps run through `FrontendStepActivity` (`--dump-elfs`, firmware and
  content install, save import) now display a setup overlay with a countdown
  and suppress touch controls, input, and the Settings menu so the 45-second
  code scan no longer looks like the playable game crashing back to setup.
  `BuildActivity` now shows a progress bar, elapsed timer, and live
  recompilation progress streamed from `recompile.py --progress`, and
  `BuildService` persists step advancement on completion so leaving the app or
  recreating the setup screen cannot restart a running or finished build.

## 0.7.0 (2026-11-29)

### New

* **Language packs as packaged mods**
  ([Vita3K#11](https://github.com/vita-recomps/Vita3K/pull/11),
  [#34](https://github.com/vita-recomps/ss-delta/issues/34), contributed by
  Abdeygodin): packaged mods (`"ss-delta-mod": 1`) that declare `"language"`
  (with optional `"language_label"` and `"base_language"`, per region or
  shared) are listed under **Settings → Game → Language** and accepted by
  `[game] language`. Only the selected pack is merged on launch (by player 1,
  last after plain mods, skipping rewrites when `.merged` already matches);
  switching back to a built-in language or removing the pack with
  `--remove-mod` strips it while preserving plain mods and any underlying
  rePatch archive members.
* **40 and 45 fps frame-rate targets** can be selected live under
  **Settings → Display** or set via `[display] frame_rate`. The emulated
  vblank rate follows each target for even pacing on matching displays.
  Thanks to ELLINDON ([Vita3K#6](https://github.com/vita-recomps/Vita3K/pull/6),
  [#29](https://github.com/vita-recomps/ss-delta/issues/29)).
* **Native 3D resolution** adds a 480×272 option alongside 720×408 (the
  Vita setting) and 960×544 (the default). Choose a mode under **Settings →
  Display → Native 3D resolution** and restart the game to apply it. HUD
  and menus still follow the general resolution scale. In the INI,
  `[display] full_3d = half` selects 480×272. Thanks to ELLINDON
  ([Vita3K#7](https://github.com/vita-recomps/Vita3K/pull/7)).
* **Android custom Vulkan driver ZIP import and startup crash recovery**
  ([#29](https://github.com/vita-recomps/ss-delta/issues/29), based on
  ELLINDON's [Vita3K#4](https://github.com/vita-recomps/Vita3K/pull/4)):
  open **Settings → Debug → Import driver ZIP** to pick a custom Vulkan driver
  package (such as Turnip) via Android's document picker. Packages are checked
  for safe paths, cumulative uncompressed size, `meta.json`/`driver_name.txt`,
  and ARM64 ELF shared libraries, then appear immediately under **Settings →
  Debug → GPU driver**. If a custom driver crashes during startup, the next
  launch automatically resets `[debug] gpu_driver` to `system` and falls back
  to the device's own Vulkan driver.
* **Android touch layout editor** ([#29](https://github.com/vita-recomps/ss-delta/issues/29),
  [#38](https://github.com/vita-recomps/ss-delta/issues/38), based on
  ELLINDON's [Vita3K#3](https://github.com/vita-recomps/Vita3K/pull/3)):
  open **Settings → Controls → Edit touch layout** to move, resize, change
  shapes, or hide controls directly over the paused game frame. Add button
  combos, toggles, and screen touch buttons targeting a point on the Vita
  screen; configure each stick independently in Classic, Fixed, or Floating
  mode with activation area, sensitivity, deadzone, curve, and smoothing
  options.
* **Texture replacement and export**
  ([Vita3K#9](https://github.com/vita-recomps/Vita3K/pull/9), contributed by
  Abdeygodin): `[display] custom_textures` loads replacement PNG/DDS textures
  by hash from `ss-delta/textures/import/<title ID>/` (press **F9** to reload
  the import folder live), and `[debug] export_textures` (`off`, `png`, `dds`)
  dumps game textures to `ss-delta/textures/export/<title ID>/`.
  The companion `tools/texture-hashes.py` tool can list texture hashes
  and extract DDS files from your own install. See
  [Texture packs](docs/MODS.md#texture-packs) and
  [#45](https://github.com/vita-recomps/ss-delta/pull/45).
* **Asia (`PCSD00079`) support** builds and runs update 1.30 with
  Traditional Chinese, Simplified Chinese and Korean text, Japanese
  voices by default, and the optional English Voice-over Pack.
  Thanks to Lionsre for [#43](https://github.com/vita-recomps/ss-delta/pull/43),
  [Vita3K#10](https://github.com/vita-recomps/Vita3K/pull/10) and
  [vita-recomp-kit#3](https://github.com/vita-recomps/vita-recomp-kit/pull/3),
  and to [ZnyRocK](https://github.com/ZnyRocK) for providing the dump files.
  [Original request #37](https://github.com/vita-recomps/ss-delta/issues/37)

### Fixed

* **Vulkan shutdown GPU drain**: waits for submitted GPU work to finish after
  joining the render thread before releasing GXM Vulkan resources, avoiding
  shutdown-time GPU hangs and driver resets.

## 0.6.1 (2026-11-28)

### New

* **CAS screen filter** ([Vita3K#8](https://github.com/vita-recomps/Vita3K/pull/8),
  contributed by Abdeygodin): `[display] filter` now includes `CAS`, a single-pass
  Vulkan contrast-adaptive sharpening filter (5-tap AMD FidelityFX CAS) alongside
  Bilinear, Bicubic, FXAA and FSR.
* **90 and 120 fps frame-rate targets**: `[display] frame_rate` now offers
  `30`, `60`, `90` and `120` (and switches live in **Settings → Display**).
  `90` and `120` raise the emulated vblank rate to match (`DisplayState::vblank_rate`),
  targeting high-refresh displays such as 90 Hz / 120 Hz handhelds and monitors.
* **Stick sensitivity** ([#36](https://github.com/vita-recomps/ss-delta/issues/36)):
  adjust the gamepad's left and right sticks independently under
  **Settings → Game**. Changes take effect immediately. Both default to 1.0,
  which keeps the existing response.
* **Android: view and share diagnostic reports**
  ([#29](https://github.com/vita-recomps/ss-delta/issues/29),
  [Vita3K#2](https://github.com/vita-recomps/Vita3K/pull/2), contributed by
  ELLINDON): the setup screen has **View diagnostic report** and **Share
  diagnostic report**, and the settings menu's Debug page has **Share
  diagnostic report**. Each report writes an immutable snapshot of device
  details and bounded tails of the setup and game logs (omitting matching
  licence-key lines) and shares it through a non-exported read-only content
  provider, so Android issues can be reported without USB/adb.

### Fixed

* **Live switch back to 30 fps and Vulkan VSync**: changing `[display] frame_rate`
  back to `30` in the settings menu now takes effect immediately instead of
  staying at the previous rate, and `[display] vsync` now controls the Vulkan
  swapchain present mode (`Immediate` when off, rebuilding the swapchain on live
  toggles) instead of only OpenGL. On Windows, the emulated vblank thread now
  uses a high-resolution waitable timer (`timeBeginPeriod(1)` + spin margin)
  for steady 90/120 Hz pacing.
* **Windows MSVC developer AOT build performance**: `recomp`'s MSVC `/O1`
  compile options now include `/Oi` and use `std::bit_cast` + `__forceinline`
  on hot NEON/VFP/memory helpers, eliminating out-of-line 4-byte
  `VCRUNTIME140!memcpy` calls that previously held MSVC developer builds around
  ~70 fps in quests (release Zig/Clang builds were unaffected).
* **Audio during an Ad Hoc Play pause**: opening the settings menu (or
  pausing) during Ad Hoc Play now mutes the audio ports while keeping the
  audio device draining at its normal rate, instead of suspending the
  device while guest threads keep running. Offline pauses still suspend
  the device.
* **Controls page fixes**:
  * Binding `leftstick`, `rightstick` or `guide` to a Vita button or a
    touch binding (such as Black Rite) no longer triggers L3, R3 or PS as
    well.
  * `[mouse] capture_key` now accepts mouse buttons too, and a game
    binding on the same key takes priority over cursor capture
    (middle-click still captures the cursor).
  * Touch- and pen-generated clicks on a touchscreen PC or Steam Deck are
    ignored while waiting for a new key binding, instead of binding
    `MouseLeft`.
  * Enter always confirms in the desktop settings menu, so clearing both
    Cross and Start can no longer leave a keyboard-only player stuck.
  * Live gamepad binding edits now share a mutex with guest controller
    reads while the game runs behind the menu during Ad Hoc Play.
* **A dump carrying a rePatch mod with a standalone title folder**
  (`PCSA00152/`, with no `app/` folder, including wrapped dumps and mods
  carrying a `param.sfo`) now installs both the game and the mod instead
  of only the mod.
* **A rare shutdown hang** when the display queue was full:
  `Queue::abort()` now holds the queue's mutex while updating its abort
  flag so blocked `push()` and `wait_space()` callers cannot miss the
  wakeup.
* **Stale setup error messages**: `step-error.txt` is now cleared before
  each install step on PC and Android so a later crash cannot report an
  earlier run's licence error.
* **Compiler downloads on slow lines**: a source dropped for being slower
  than 256 KB/s is retried without the speed floor if all mirrors fail,
  and the Windows `curl.exe` speed-limited attempt no longer retries
  three times before moving on.
* **Android: firmware size text**: the setup screen now says about
  180 MB, matching the PC readmes and release notes.
* **Android: rebuilding with both regions installed** now uses the installed
  title with a complete set of module dumps. An EU rebuild no longer stops
  at a missing US eboot dump when both games are installed.

### Changed

* **`--android` setup and `adb`**: reuses an `adb` already installed on
  `PATH` or in the Android SDK (skipping Google's SDK licence prompt and
  leaving its server running). When setup must download `adb` while an
  existing server is running, it warns about a possible version conflict
  instead of stopping that server.
* **Recompiler and macOS modules**: ARM jump-table decoding verifies that
  the preceding `cmp` matches the index register with a valid bound;
  macOS recompiled `.dylib` modules narrow their Mach-O export trie to
  the two AOT entry points (`armrecomp_aot_init`,
  `armrecomp_aot_features`) and renew their ad-hoc signature.
* **Tests and release workflow**: the pause, audio-pause and queue unit
  tests are wired into CMake/CTest and run on every PC release job; all
  four release jobs build and check a synthetic AOT module with the
  shipped Zig toolchain; configure dependencies and Gradle are cached and
  bounded with retries, `ci-wait-job.py` fails fast on permanent GitHub
  API errors, and `sccache-action` is pinned by commit SHA.

## 0.6.0 (2026-11-26)

### New

* **Key bindings in the settings menu**
  ([#24](https://github.com/vita-recomps/ss-delta/issues/24)): a Controls
  page lists each Vita button's key, second key, gamepad button and second
  gamepad button, and the Black Rite. Pick one and press the new key or
  button (one already in use changes places), or reset all controls. On
  Android the page shows the gamepad's buttons only.
* **Two gamepad inputs per Vita button, the triggers among them**
  ([#26](https://github.com/vita-recomps/ss-delta/issues/26)): `[gamepad]`
  takes up to two inputs for each Vita button (`up = dpup, righttrigger`),
  and LT and RT can be bound like any button, on the Controls page too
  (#26 asked for RT as a second D-pad up, for the support spells in
  combat, with the D-pad kept for the menus). A trigger bound this way still works as L2
  or R2 as well, which the game reads only with PS TV controls on. The
  button prompts show LT/RT (ZL/ZR, L2/R2) for a Vita button whose first
  input is a trigger.
* **Mouse buttons as bindings**: the side buttons (MouseX1, MouseX2) bind
  like keys, and MouseLeft and MouseRight while the mouse camera has the
  cursor.
* **Keyboard button prompts**: `[game] button_labels = keyboard` draws the
  bound key in a keycap over each button symbol in the game; `auto`
  follows what you used last, keyboard or gamepad (touches, the on-screen
  controls and Android's keys don't count). On macOS the Command keys read
  CMD.
* **Nintendo button prompts**: `[game] button_labels = nintendo` shows a
  Switch Pro Controller's buttons: A on the right, B at the bottom, X at
  the top, Y on the left, L, R, + and −. `auto` picks it for a Nintendo
  pad.
* **Android: handheld button prompts**: `[game] button_labels = handheld`
  (Android handheld) for the built-in controls of the Retroid Pocket, AYN
  and other Android handhelds, which letter their face buttons the
  Nintendo way, name their shoulders L1 and R1, and keep Xbox's View and
  Menu buttons. Pick it by hand: these devices report themselves as Xbox
  pads.
* **FPS counter**: FPS counter on the settings menu's Display page
  (`[display] fps_counter`) shows the frame rate in the top left corner,
  with the frame time, the last minute's lowest, average and highest, and
  a graph as you choose.
* **Android: the setup takes your own firmware files.** If you have the PS
  Vita firmware 3.74's `PSVUPDAT.PUP` and `PSP2UPDAT.PUP`, **Add firmware
  files** on the setup screen takes them (one or both, whatever their
  names; they are checked against the right ones), and they aren't
  downloaded from Sony.
* **Invincible cheat** (`[cheats] invincible`): enemies' attacks neither
  hurt you nor knock you down, so you keep control in a fight; attacks
  that cost health cost none either. It switches on the game's own debug
  switch for this (NoDamage). A boss's shockwave or wing gust still makes
  you brace for a moment.
* **F5 marks the moment in the log**: when something goes wrong, press F5
  and `vita3k.log` gets a line `User mark N at frame F`, so a bug report
  shows where to look. A binding on F5 still works.
* **Slow frames in the log**: a game frame that takes longer than 100 ms
  gets a `Hitch` line in `vita3k.log`, with the number of shaders built
  meanwhile, which helps with a stutter report. The settings menu's Debug
  page sets the limit (`[debug] hitch_log_ms`, 0 turns it off).

### Fixed

* **The settings menu pauses the game**
  ([#29](https://github.com/vita-recomps/ss-delta/issues/29), contributed
  by ELLINDON): until now, opening it stopped the sound while the game
  kept running behind it, on every system. During Ad Hoc Play the game
  keeps running behind the menu, so the other players don't drop you.
* **Android: the game pauses while the app is in the background.** It
  went on behind the home screen, using more of the CPU than in front
  (on the AYN Thor, about 11% now instead of 240%). During Ad Hoc Play it
  keeps running there too.
* **A crash when a journal chapter was opened again after a quest**
  (Seeing Red, chapter 3, from the journal): with full-resolution 3D the
  game ran out of graphics memory in the chapter's scene. Its Graphics
  pool is 64 MB now instead of 56.
* **A dump that also carries a rePatch mod** (a fan patch packed with the
  game) installed only the mod; it now installs the game, then the mod.
* **A recompiled module that can't be loaded** left the game stopped at
  its title, with one line in the log. A message now names it and asks
  you to build the game again.
* **Android: the Turnip offer comes before the setup's first run of the
  game** ([#25](https://github.com/vita-recomps/ss-delta/issues/25)), not
  only at Play. On an Adreno 735, Qualcomm's driver crashed in that run,
  so the game was never built.
* **A `.pkg` with a licence for other content**
  ([#25](https://github.com/vita-recomps/ss-delta/issues/25)): a
  `work.bin` or `.rif` picked for the wrong game or add-on (the US voice
  pack's for the EU one, say) unpacked the whole package and then failed
  with only "exit 1". The install now stops at once and says, on the
  setup screen (PC and Android), which content the licence is for and
  which one to pick. For an update, the licence already installed with the
  game is used instead. Any add-on that fails to install is named on the
  screen too, instead of "see the log".
* **Android: the setup no longer waits behind the notification
  permission dialog.** The app asks when the setup screen opens, not when
  you tap Build.

### Changed

* **The firmware download** has one more fallback: when Sony's servers
  and the Wayback Machine's copies both fail, the setup takes the
  firmware from RetroBIOS's copy on GitHub. Every copy is held to the
  firmware's known size and SHA-256 while it downloads, so a wrong or
  damaged file is refused at once rather than after the whole download.
* **The compiler's download** (zig, which the release already carries; it
  is downloaded only when building from the repository) has community
  mirrors, and a mirror slower than 256 KB/s is left for the next.
* **From Vita3K**: the display queue follows the firmware's limits
  (queue length, waiting for a free slot), and additions to it are
  serialized and refused after the game shuts its graphics down.
* **Renderer**: a surface read right after it was drawn now reaches the
  game's memory in the `double-buffer` mapping too (it broke another game
  on the same tools; no change seen in Soul Sacrifice Delta).
* **Recompiler**: more ARM code is handled (jump tables through
  `ldr pc`, NEON `vuzp` and fixed-point `vcvt`, calls through linker
  veneers, ARM-mode `movw`/`movt` relocations), for other games built
  with the same tools.

## 0.5.3 (2026-11-25)

### Fixed

* **Android: building the game on the device stopped at "Recompiling
  eboot"** since 0.5.0 (`FileNotFoundError: ... overrides/eboot.json`):
  the APK didn't carry the game's code fixes (the 60 fps fixes of
  [#14](https://github.com/vita-recomps/ss-delta/issues/14) and the
  loading screens), which the build needs. Building from a PC
  (`--android`) wasn't affected.

## 0.5.2 (2026-11-25)

### Fixed

* **Android: the game's files wouldn't install on some phones**
  ([#23](https://github.com/vita-recomps/ss-delta/issues/23)), such as a
  Galaxy S25: the setup stopped at "Failed to load archive file". The app
  now reads the files you pick through the access Android's file picker
  gives it, instead of opening them again by name, which those phones
  refuse to an app without storage permission.
* **Building the Android app's game from Windows** (`--android`) stopped
  with `relocation R_AARCH64_ABS64 cannot be used against symbol ...;
  recompile with -fPIC` since 0.5.0
  ([#23](https://github.com/vita-recomps/ss-delta/issues/23)).
* **Square blocks in smoke, fire and fog on some graphics cards**
  ([#17](https://github.com/vita-recomps/ss-delta/issues/17)): cards whose
  driver has neither shader interlock nor raster-order attachment access
  (older AMD Radeon, such as the R5 in an A10-9600P laptop; Qualcomm's own
  Adreno driver on Android). The log's `Framebuffer reads:` line says
  "no, no" on those. The smoke, fire and fog shaders there now leave their
  blending to the graphics card's own blender instead of reading the
  picture, which looks as on other cards; the few shaders that can't
  still read a copy of the picture. `[debug] shader_blend` and
  `[debug] framebuffer_reads` on the settings menu's Debug page change
  this if something looks wrong on your card.

### New

* **Ad Hoc Play over the internet**, through a VPN (Tailscale, ZeroTier,
  Radmin VPN or another) or between subnets, where broadcasts don't arrive:
  the other players type the host's VPN address into **Peers (host
  address)** on the settings menu's Multiplayer page. Step by step:
  [Playing together over the internet](docs/ONLINE-PLAY.md).
* **Typing in the settings menu**: Peers takes a keyboard (Android's
  on-screen one too) or a gamepad (Up/Down change the character under the
  cursor).
* **Network adapter `auto`** (the new default) takes the adapter that
  reaches the first peer, or the one of the internet connection, not a
  virtual adapter that Windows lists first (Hyper-V, WSL).
* **The log lists every graphics card** Vulkan offers the game, and
  `[debug] gpu` picks one by its number there (for a laptop that starts on
  the wrong one).
* **Ad Hoc Play over LAN: the log names the network adapter** the game uses,
  with its address, and lists the others
  ([#21](https://github.com/vita-recomps/ss-delta/issues/21)). If it is a
  virtual one (vEthernet, Hyper-V, VPN), pick your home network's on the
  settings menu's Multiplayer page. `[debug] net_trace` logs every Ad Hoc
  packet, for a connection that doesn't work.

## 0.5.1 (2026-11-24)

### New

* **Building without internet**: `--download-only <folder>` saves
  everything the first build downloads (the firmware and the compiler),
  and a build then takes them from that folder (`--offline <folder>`, the
  importer's "Downloaded files" row, or a folder named `offline` in the
  game's folder) instead of the internet. Firmware PUPs you already have
  work too, whatever their names. See
  [INSTALLING](docs/INSTALLING.md#without-internet).
* **The cursor hides by itself**
  ([#16](https://github.com/vita-recomps/ss-delta/issues/16)) when the
  mouse has been still for 3 seconds, and at once when you use a key or a
  gamepad; moving the mouse shows it again. Hide idle cursor on the
  settings menu's Mouse page turns it off.

### Changed

* **The compiler comes with the release; no Microsoft licence.** The
  game's code is now compiled with zig on Windows too, as on Linux and
  macOS, and each release carries it: the first build downloads only the
  PS Vita firmware (about 180 MB; Windows downloaded 650 MB before), and
  there is no Microsoft licence to accept. `--accept-microsoft-license`
  is still accepted and does nothing. The release download is about
  90 MB larger.
* **Fallback downloads**: when Sony's server (or ziglang.org) doesn't
  answer, the setup takes the same files from the Wayback Machine's
  copies, checked by SHA-256.
* **RecompLauncher: no second build for nothing.** When the launcher runs
  the setup again with the same release and the same dump, it now ends at
  once ("Already built") instead of building the game again; a new
  release or another dump still builds. `--rebuild` builds anyway. The
  launcher's setup text no longer mentions a compiler download.

### Fixed

* **Spirits' Wolf fang and Spirits' Dragon fang: the thrust no longer
  crashes the game** ([#18](https://github.com/vita-recomps/ss-delta/issues/18))
  or misses. Their punch still named a skill Delta removed; it now does
  the arm's damage, as Delta's own fang arms do. The Spirits' offerings
  are rebuilt once when the game starts.
* **Spirits' Flame Arrow and Spirits' Stone Arrow fire their arrows**
  ([#19](https://github.com/vita-recomps/ss-delta/issues/19)); they had
  drawn none and done no damage. ss-delta had left out part of the
  Spirits' effect data, so other Spirits' offerings (the swords, giant
  arms, eggs, roots, Frostfluff, Falconfeather) now also have all their
  effects, as the original game's did.

## 0.5.0 (2026-11-23)

### New

* **The original game's Spirits' offerings**
  ([#11](https://github.com/vita-recomps/ss-delta/issues/11)): the 20
  pre-order offerings of the first *Soul Sacrifice* (Spirits' Flamepike
  ... Spirits' Gravelshield). Delta still has them, switched off; ss-delta
  switches them on and gives each once per save, with Add-ons (DLC) on
  (`[game] spirits_offerings`, on by default). They look and play like
  Delta's own offerings of the same kind. No copy of the original is
  needed. See [INSTALLING](docs/INSTALLING.md).

* **PS TV controls** ([#12](https://github.com/vita-recomps/ss-delta/issues/12)):
  `[game] pstv_mode` (the settings menu's Game page) runs the game as a
  PlayStation TV, which has no touchscreen. The one touch the story
  needs, pulling Librom out of the bones at the start of a new game, then
  takes L2 or R2 (the gamepad's triggers, U and O on the keyboard). AR
  mode and "near" are unavailable then.

* **All eight Blank Page slots**
  ([#15](https://github.com/vita-recomps/ss-delta/issues/15)): Librom's
  Blank Page has eight slots for created pact pages, and only three are
  open. The other five were unlocked with Memory Clods, bought on the
  PlayStation Store. With Add-ons (DLC) on, ss-delta now unlocks them in
  the loaded save, and the game keeps them when it saves. "Sacrifice
  memory", which made a page with a Memory Clod instead of an Offering
  (with rewards you don't own yet), works too.

* **Sortiara as an ally**: Sortiara, who fights beside you in the early
  story, can join your allies (`[game] sortiara_ally`, off by default; the
  settings menu's Game page). The game has everything she needs as an ally
  (her offerings, voice and portrait) but never adds her. She is added once
  per save, listed NEW in Portraiture > Allies, and the game keeps her when
  it saves.

### Fixed

* **"Failed to load save data." with Add-ons (DLC) on** (since 0.4.2): a
  save that was never saved with the add-on gifts in it (an imported Vita
  save, for example) could fail to load. The gifts were written into the
  save while the game's "Loading complete" dialog was up, and the game's
  own check of the file then failed. They are now given without breaking
  that check.
* **Blitz offerings at 60 fps**
  ([#14](https://github.com/vita-recomps/ss-delta/issues/14)): after a hit,
  a Blitz offering's push-back moved the caster a fixed step every frame,
  so at 60 fps it threw you almost twice as far as on the Vita and the
  next cast of a chain fell short. The steps now follow the frame time, so
  60 fps plays like 30.
* **Loading screens run at 60 fps.** The quest-start loading screen could
  hang at 60 fps, so loading screens were kept at 30 (`frame_rate`). The
  hang was a race in the game: the loader can finish before the screen's
  opening animation ends, and its looping animation then never stops. This
  is fixed in the recompiled code, so loading screens now run at the set
  rate. A game built before this update still loads at 30 until it is
  built again.
* **Games copied straight off a Vita**
  ([#13](https://github.com/vita-recomps/ss-delta/issues/13)): their
  folders carry the PSN account's own licence, usable only on that Vita,
  and the setup stopped with "header signature is invalid". It now says
  what is wrong before its downloads, takes the NoNpDrm licence in the
  dump's `license/` folder in place of that licence, and uses a licence
  given with a folder or `.zip` (it used to be ignored). See
  [INSTALLING](docs/INSTALLING.md#what-you-need), "From your own Vita".
* **Linux and the Steam Deck: the update in the same folder as the game
  could be left out** (#13). The game and its update were installed in the
  order the file system lists them, and on Linux the update could come
  first and fail; the setup then stopped with "eboot.bin is not a build
  this port supports" (the game's 1.00). The game is now always installed
  first, and the setup says when the update is missing.
* A folder whose game failed to install while something else in it
  installed counted as installed; the setup then stopped with "no
  PCSA00152 or PCSF00532 ... after installing" instead of the reason.
* Removing a packaged mod that had added a table the game's patch archive
  lacks left a copy of the archive in `fs/ux0/rePatch/`; it is deleted now.

## 0.4.3 (2026-11-22)

### Fixed

* **The setup refused dumps decrypted by an older Vita3K**
  ([#9](https://github.com/vita-recomps/ss-delta/issues/9)): "eboot.bin is
  not a build this port supports". Vita3K versions before December 2024
  decrypted the game's files when they installed it, and folders copied out
  of such an install (often named "[vita3k]") hold those decrypted files.
  They are the same 1.30 game, US or EU, and are now accepted.

## 0.4.2 (2026-11-22)

### New

* **The add-ons PSN gave as gifts are unlocked too**
  ([#11](https://github.com/vita-recomps/ss-delta/issues/11)): the
  Soulbinder, Fox (the gift "Necky"), Slave, Great Seer ("Archsorcerer"),
  Mad Witch, Easterner, Disciple ("Saint"), Beast and White Cat raiments,
  eight hoods (Fox Hood, Demon's Horns, Golden Mask, Mind's Eyewear,
  Wizard's Hat, Magic Helm, Polytan Hood, Possessed Mask) and the Fox
  Sigil. On the Vita they came from the Claim Gift page at Cassus, which
  needs PSN; now they appear in your save, marked NEW, with `[game] dlc`
  on (the default). See them all in the [gallery](docs/GALLERY.md).
* **The raiments only Japan had**: Sylvan and Benkei, both in the game's
  data (`[game] japan_raiments`, on by default; Japan-only raiments in the
  settings menu).
* **The original game's raiments**, ARKS Armor and Dragonslayer, as a mod
  you make from your own copy of the first *Soul Sacrifice* (1.30):
  `tools/og-raiments.py` in the repository makes it, a 1.4 MB `.zip`, and
  installs it ([INSTALLING](docs/INSTALLING.md#what-you-need)).
* **Packaged mods**: a `.zip` with an `ss-delta-mod.json` is added like
  any mod (the importer, `--dump`, Android's Add an add-on), but merged
  into the game's archive instead of replacing it, so it works with the
  Undub installed before or after it. `--remove-mod <id>` takes it out
  again.
* **The logs of the last five runs are kept**: `ss-delta/vita3k.log` is
  the latest, `vita3k.1.log` to `vita3k.4.log` the runs before it. A
  report sent after the game was started again (RecompLauncher sends the
  whole log folder) still carries the run that crashed.

## 0.4.1 (2026-11-21)

### Fixed

* **Windows: the setup stopped with "msiexec failed (1639)"** when the
  temp folder's path has a space, as under a Windows user name with a
  space. Windows Installer refused the folder the setup unpacks the Windows
  SDK into. One cause of
  [#9](https://github.com/vita-recomps/ss-delta/issues/9), possibly not the
  only one. Linux, macOS and Android are the same as 0.4.0.

## 0.4.0 (2026-11-21)

### New

* **Android:** an APK for Android 9 or newer on 64-bit ARM with Vulkan, made
  for Snapdragon handhelds (tested on an AYN Thor). Its setup screen builds
  the game on the device from your dump, with no PC: it downloads the
  firmware from Sony and compiles the native code with its own compiler, in
  about 15 minutes on a Snapdragon 8 Gen 2. After an app update it builds
  again by itself, without asking for the dump. On Adreno GPUs it offers to
  download Turnip. It has on-screen controls for phones without a gamepad,
  with a LOCK toggle for the lock-on. `ss-delta.exe --android` puts a game
  built on a PC on a device. The APK is signed with the project's release
  key, so later versions install over it.
* **Cheats** ([#7](https://github.com/vita-recomps/ss-delta/issues/7)) on
  every platform, on the settings menu's Cheats page: Infinite health,
  Unlimited offerings, Lasting offerings, One-hit kills, Max Lacrima and Max
  levels.
* **The Japanese Voice-over Pack**
  ([#8](https://github.com/vita-recomps/ss-delta/issues/8)), the game's
  separate PSN add-on, installs as an add-on. Once the game is built, an
  add-on goes in on its own without building again: `--dump`, the
  importer, **Add an add-on** on Android, or RecompLauncher's Add-ons step.
* **rePatch mods, such as the Undub patch**
  ([#8](https://github.com/vita-recomps/ss-delta/issues/8)), for Japanese
  voices from the start. They are kept beside the game, and **Mods
  (rePatch)** on the settings menu turns them off.
* **Xbox button labels** in the game's prompts, tutorial pictures and text
  (Button prompts), following your gamepad bindings.
* **Mouse camera** on Windows, Linux and macOS: Tab or a middle click
  captures the cursor and the mouse turns the camera (the Mouse page:
  Sensitivity, Invert vertical).
* **Skip intro logos**
  ([#6](https://github.com/vita-recomps/ss-delta/issues/6)), off by
  default: the game opens on its title screen after about 6 seconds instead
  of 20.

### Fixed

* A dump that holds only the 1.30 update
  ([#5](https://github.com/vita-recomps/ss-delta/issues/5)): the setup
  now stops before the downloads and says what to give it, instead of
  failing at the end with "Install app before patch".
* The settings menu's page names ran into each other in its tab bar.
* The settings menu froze when opened over one of the system's dialogs
  (the save list, "Do you want to load this saved data?").

## 0.3.1 (2026-11-19)

### New

* **RecompLauncher:** every release carries a `recomplauncher.json`, so
  [RecompLauncher](https://recomplauncher.com) can install the game, build
  it from your dump, show its main settings, back up the saves and rebuild
  after an update.
* **Exit from a gamepad:** the settings menu's last page, Exit.
* **`--progress`:** progress lines while building, for a launcher's
  progress bar.

### Fixed

* Laptops with an AMD and an NVIDIA GPU
  ([#4](https://github.com/vita-recomps/ss-delta/issues/4)): the build
  could stop near the end with "LoadLibrary failed with error 87". The
  game asks for the dedicated GPU again.

## 0.3.0 (2026-11-18)

### New

* **Linux and the Steam Deck:** a native `ss-delta.x86_64`, built in the
  Steam Runtime SDK; the importer can add the game to Steam. Quests run at
  60 fps on the Deck.
* **macOS on Apple Silicon:** a native app on Metal (MoltenVK), at 60 fps
  on all 50 quest maps; Game Mode in fullscreen.
* **Ad Hoc Play across platforms:** Windows, Linux and macOS copies play
  together over a LAN, with any of them as host.
* **One program, one folder:** the download is the game's folder. It
  builds itself from your dump the first time it starts, and keeps
  everything inside its folder (the separate setup of 0.1 and 0.2 is gone).
* **A command line for everything:** `--dump`, `--install`, `--build-only`,
  `--game`, `--add-to-steam`, `--fullscreen`/`--windowed`, `--set`.
* The importer reads your dump and doesn't ask again for what it already
  holds (the 1.30 update, the licence).

### Fixed

* Keyboard diagonals ran about 1.4 times as fast as straight movement.
* A room hosted over Wi-Fi (a Steam Deck or a Mac) couldn't be joined.
* Linux and macOS: "A network error has occurred" after leaving a room,
  and menus that stopped responding on macOS.
* Windows: downloads failed on PCs where Python couldn't check a server's
  certificate.

## 0.2.1 (2026-11-17)

### New

* **Language setting**
  ([#3](https://github.com/vita-recomps/ss-delta/issues/3)) on the
  settings menu's Game page: English, French, Spanish and Portuguese
  (Brazil) in the US game; English, French, Spanish, German and Italian in
  the EU game.

## 0.2.0 (2026-11-17)

### New

* **The EU version**
  ([#2](https://github.com/vita-recomps/ss-delta/issues/2)), PCSF00532
  at update 1.30. It is the same build as the US game, so the same
  recompiled code serves both.

## 0.1.0 (2026-11-16)

The first release
([#1](https://github.com/vita-recomps/ss-delta/issues/1)), for Windows: a
setup (`setup.bat`) that builds a playable folder from your own dump of
the US game (PCSA00152, update 1.30).

* The game's code, and the firmware modules it loads, recompiled ahead of
  time to C++ and run natively, without a JIT.
* 60 fps with the game's speed kept, and the 3D at full resolution
  (960×544 times the resolution multiplier).
* Rendering fixes, among them the white floors on NVIDIA GPUs.
* Ad Hoc Play for up to four copies, on one PC or across a LAN.
* The add-ons' content unlocked.
* An in-game settings menu, a commented `ss-delta.ini`, and Vita saves
  imported and exported.
