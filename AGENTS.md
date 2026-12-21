# AGENTS.md

A static-recompilation port of Soul Sacrifice Delta (PS Vita, 1.30: US `PCSA00152`, EU `PCSF00532`, and Asia `PCSD00079`) for Windows, Linux / Steam Deck, macOS on Apple Silicon, and Android.

Start with `README.md`, the latest entry in `CHANGELOG.md`, and the current release section in `docs/03-plan.md`.
Sibling project: utakata (Shinobido 2, PS Vita), which shares this project's Vita3K fork and recompiler ([D17](docs/decisions.md)).
If `AGENTS.local.md` exists alongside this file (untracked, ignored by Git), read and follow it for machine-specific paths and private notes.

@AGENTS.local.md

## Hard rules

- Never commit anything derived from the dump or the firmware: extracted or
  decrypted files, ELFs, generated C++, Ghidra databases, screenshots, logs,
  licences (`.rif`/`work.bin`), PUPs. Check `git status` before every commit.
  Hashes, addresses and notes are fine. The one exception ([D23](docs/decisions.md)):
  the existing screenshots in `site/assets/screenshots/` for the site galleries
  and `docs/GALLERY.md`, added only on the owner's request.
- Never commit anything local either: no absolute paths, host names, user
  or machine names, tokens, or private notes. Those go in the private notes
  referenced by `AGENTS.local.md`.
- Treat `rom/` as read-only. Write to `extracted/`, `generated/` or `build/`.
- Mark unverified claims in docs as **hypothesis**. Promote them only after
  checking against the binary or Vita3K.
- Vita3K is the reference. When behaviour differs, compare against it before
  guessing.
- Read downloaded third-party code before running it. Run Python that reads
  game data with `python -I` and pass paths as arguments.

## Environment & build conventions

- **Platform & shell:** Primary development host is Windows 11. Use PowerShell
  for Windows-native commands; Git Bash is also available (use Windows-style
  paths with `MSYS_NO_PATHCONV=1`). In Bash heredocs, backslash escapes inside
  Python strings get mangled — edit files directly or build backslashes with
  `chr(92)`.
- **Portable Vita3K reference:** `extracted/vita3k/` (`pref-path` = `fs/`),
  with firmware 3.74 installed.
- **Vulkan renderer:** Vulkan is the renderer ([D4](docs/decisions.md) update 3).
  Our build's `config.yml` must keep `disable-surface-sync: false`,
  `high-accuracy: true` (D4 update 4: fog, haze and smoke), and
  `memory-mapping: double-buffer` (`external-host` hides objects). On the
  Radeon 760M test PC, upstream Vita3K in `extracted/vita3k` and Vita3K-Plus 1.2
  crash on Vulkan (use `OpenGL` for those two).
- **Local build config & shader cache:** Our build keeps its own config, shader
  cache and log next to its exe (`build/vita3k/bin/RelWithDebInfo/`); only
  `pref-path` points at the shared `extracted/vita3k/fs/`. Edits to cached
  `.spv` files must go there. The shader cache (`cache/shaders/`) is keyed by
  guest shader, not translator changes within the same version: move the title's
  folder aside after shader-translator experiments. Our fork's shader cache files
  are versioned (`vk<N>-*.spv`); leftover older versions are unused and can be
  deleted. A crash in `amdvlk64.dll` (`c0000409`) at quest load on every run
  usually means a stale shader in `cache/shaders/<title>` — move the folder
  aside rather than hunting further.
- **Shared toolchain ([D17](docs/decisions.md)):** two git submodules, shared
  with utakata and also receiving changes from Re-NOVA. Their URLs in
  `.gitmodules` are relative (`../vita3k`, `../recomp`). Fetch and reconcile
  shared branch changes before pushing; never force-push. Commit and push
  submodule changes first, then update the parent gitlinks. In checkouts whose
  submodule clones lack a `github` remote, push by GitHub repository URL with
  the credential helper and leak scan in place.
  * `third_party/vita3k`: our Vita3K fork ([D5](docs/decisions.md)), branch
    `games` (`upstream` is Vita3K, `plus` is Vita3K-Plus). Shared single-game
    front end lives in `vita3k/game-frontend/` and game-specific code in
    `vita3k/games/ss-delta/` (and `vita3k/games/shinobido2/`, `re-nova/`,
    `vekta-mercenary/`). Shared `game-frontend::Profile` capabilities default
    to **opt-out** (guarded by the `profile_parity` CTest) so sibling games
    inherit them automatically on submodule update. The patch series in
    `patches/vita3k/` through 0042 is historical; use the pinned submodule
    source. Its `external/cubeb` may show local changes in two rust submodules:
    leave them.
  * `third_party/recomp`: `vita-recomp-kit` (branch `main`): the recompiler
    (`recomp/`), generic tools (`velf.py`, `vitaelf.py`, `inventory.py`,
    `imix.py`, `v3kdrive.py`, `sfo.py`, `stackdump.py`, `leak-scan.py`,
    `fleet-audit.py`, `ci-retry.py`, `ci-wait-job.py`,
    `stamp-recomplauncher.py`, ...), the reusable release workflow
    (`.github/workflows/release-reusable.yml`), and the Python build, install,
    and packaging scripts reading `game.json`.
  * **Cross-project audit & sync (`fleet-audit.py`):**
    - Run `python -I third_party/recomp/tools/fleet-audit.py status` (local
      sibling checkouts) or add `--github` (queries `vita-recomps` via `gh api`)
      to see which sibling repos (`ss-delta`, `utakata`, `re-nova`) lag behind
      on shared `vita3k`/`recomp` commits and to inspect the `Profile`
      capability matrix.
    - `third_party/vita3k` and `third_party/recomp` include
      `.github/workflows/sync-submodules.yml` to open/update rolling PRs
      (`sync/vita3k`, `sync/recomp`) on sibling repos when `SYNC_REPOS_TOKEN`
      is configured. Merge open sync PRs before releasing a sibling, and close
      any redundant auto-opened sync PR on the active repo after pinning the
      submodule directly on `main`.
    - Prefix shared submodule commit subjects by layer (`game-frontend:`,
      `Vulkan:`, `install:`, `setup:`, `tools:`) and game-specific commits by
      game (`ss-delta:`, `utakata:`/`shinobido2:`, `re-nova:`) so
      `fleet-audit.py` filters shared vs. game-specific changes accurately.
    - Label cross-project bugs/features `shared` across game repos so they
      appear together on the shared GitHub Project board.
- **Building the fork:**
  `python -I third_party/recomp/tools/build-vita3k.py --project . [--target ss-delta]`
  (MSVC found via vswhere, Ninja Multi-Config, RelWithDebInfo) into
  `build/vita3k`. Use `--games-only` to build without Qt into
  `build/vita3k-games/`. A fresh configure with Qt needs Qt 6.11 (`--qt`,
  `Qt6_ROOT`, or the newest `C:\Qt\<version>\msvc20*_64`).
- **Recompiled code & overrides:** `game.json` defines inputs, modules,
  overrides, and packaging. Build `ssd_aot_<module>.dll` with
  `third_party/recomp/recomp/` (see `docs/05-recompiler.md` for `SSD_AOT_*`
  switches). A regenerated module that changes `aot_abi.h` requires a fork
  rebuild. Always pass `--overrides overrides/eboot.json` when regenerating
  `eboot` ([D30](docs/decisions.md); `game.json` `recomp_overrides`, passed by
  the install scripts) or the project's eboot fixes disappear. Run
  `python -I tools/test_override_features.py` when editing `overrides/eboot.json`
  or `expected_eboot_features` in `native_resolution.h`.
- **Regions:** US (`PCSA00152`) and EU (`PCSF00532`) 1.30 share recompiled
  modules; Asia (`PCSD00079`) 1.30 has its own recompiled `eboot` and uses the
  same `overrides/eboot.json` ([D19](docs/decisions.md), `docs/01-research.md`).
  `ss-delta.exe` runs whichever title is installed (US first; `--title-id`
  picks one).
- **Front end & install scripts:**
  * `ss-delta.exe` ([D10](docs/decisions.md)) is built next to `Vita3K.exe` in
    `build/vita3k/bin/RelWithDebInfo/`. It reads `ss-delta.ini` and logs to
    `ss-delta/vita3k.log`. Don't set `SSD_AOT` by hand for `ss-delta.exe` runs
    (it then loads only those DLLs, skipping firmware modules).
  * `ss-delta.exe` hands the game a copy of `boot_config.ini` with `ResoDown 0`
    (`full_3d`, D13) plus `[boot_config]` keys from the ini; the installed file
    stays untouched.
  * `python -I third_party/recomp/tools/make-dist.py --project . [--vita-fs <fs>] [--name x]`
    lays out a self-contained folder in `dist/` (ignored).
  * `python -I third_party/recomp/tools/install-game.py --project . --firmware <PUPs> --install <zip> [--name x]`
    installs and compiles from a dump into `dist/<name>/` (work files in
    `build/install-<name>/`). `make-dist.py --no-jit` uses `build/vita3k-nojit`.
- **Firmware modules by hand ([D11](docs/decisions.md)):** run `ss-delta.exe`
  once with `SSD_DUMP_ELFS=1`, copy the firmware ELFs from
  `ss-delta/elfdumps/<title>/` to `extracted/elf/firmware/<name>.elf`, then
  recompile without `--load-base` (the dumps are relocated). `adhoc_matching`
  loads only in Ad Hoc Play (`--dump-elfs` loads it at the end): generate with
  `--load-base 80757000` ([D15](docs/decisions.md)).
- **Isolated tests & live play data:** Never point a test install at the
  owner's `dist/` folders or modify live saves/INIs — use `--name scratch-...`
  or a junctioned `vita_fs` with copied `ux0/user` and real `resource/` `.ini`
  copies. For `BootSequence` tests on the shared install, restore `Title`
  afterwards (`v3kdrive.py extracted/vita3k bootseq <title> Title`). For Ad Hoc
  Play tests (`--player N`), use players 3 and 4 — users 00 and 01 are live
  play data.
- **Saves:** three slots (`datag000N.bin` + `SlotParam_N.bin`) plus shared
  `system.bin` (add-on record). Use `ss-delta.exe --import-save <folder|zip>
  [--slot N] [--quiet]` and `--export-save <dir> [--slot N]` (backups in
  `ss-delta/save-backups/`).
- **Driving & scripted playtests (`v3kdrive.py`):**
  * `v3kdrive.py` never takes keyboard focus — don't add focus-stealing input
    without asking.
  * `v3kdrive.py` uses a shared default input pipe across games (including
    utakata). Before scripted input, check for another driver or game session
    using it and wait for the pipe to be free.
  * Drive from the build folder with
    `python -I third_party/recomp/tools/v3kdrive.py <bin dir> --exe ss-delta.exe start`
    (pass `--exe` when `shinobido2.exe` is in the same folder).
  * `ss-delta.exe`-only steps: `frame:<path>` (render-res PNG, no overlay; use
    `shot:` for menus), `record:<n>:<dir>`, `touch:x:y:ms`, `tdown:x:y`/`tup`
    (960×544), `key:<SDL name>`, `gpad:<inputs>[:ms]`,
    `memdump:<addr>:<size>:<path>`, `memwrite:<addr>:<hex bytes>` (write only
    in a test folder). `close` posts `WM_CLOSE` and waits up to 8 s so async
    logs flush.
  * For scripted quest playtests, pass `--set cheats.invincible=true` after
    `start` so enemy hits don't knock the sorcerer down and derail the script.
  * Test data patches go in `build/vita3k/bin/RelWithDebInfo/patch/<title>.txt`
    and must be removed after use (a code patch disables native code for eboot).
- **Android / Thor testing notes:**
  * Generic Android gamepad key events may not reach the game on the Thor; the
    built-in pad accepts `sendevent` over `adb shell` on `/dev/input/event9`
    (confirm the input node first). Buttons are type 1 (`304` A/Cross, `305` B,
    `315` Start), hat axes are type 3 (`16` X, `17` Y); send a sync event
    (`0 0 0`) after each change and release.
  * Tap display 0 after launch (`adb shell input -d 0 tap 960 60`) so gamepad
    input reaches the game instead of the second screen's launcher.
  * `GameActivity --esa args ...` forwards front-end arguments.
- **Game archives, NIDs & guarded tests:**
  * `python -I tools/lspk.py list|extract <.../retail/archive> ...`
    (`archive_patch3` overrides `archive`). `tools/questmaps.py` and
    `tools/map-sweep.ps1` sweep quest maps via Stage Select (output under
    `build/`, never committed).
  * NID names: vitasdk `vita-headers` db in `third_party/vita-headers/db/360`
    (not committed). Regenerate the code inventory with
    `third_party/recomp/tools/inventory.py` into `generated/inventory/`.
  * Run `third_party/recomp/recomp/run-tests.ps1 -Root .` for guarded tests
    (`recomp/tests/guarded-run.ps1`). Keep new heavy tests guarded with memory
    and time ceilings.

## Release & pre-publish gate

Canonical reference: `docs/BUILDING.md` (`#before-publishing-a-draft`) and the
current release section in `docs/03-plan.md`. **Do not publish a draft release
until all applicable checks below pass on the draft's own downloads** (whenever
`third_party/recomp`, `third_party/vita3k`, or `overrides/` changed since the
last release).

- **Before tagging `v*`:**
  - Run `python -I third_party/recomp/tools/fleet-audit.py pre-release --project . --fetch --fail-if-behind`
    to confirm `third_party/vita3k` and `third_party/recomp` are not behind
    upstream on shared commits and to list shared changes since the previous
    tag (add `--markdown` to draft `CHANGELOG.md` / release-note bullets).
  - Write `.github/release-notes/<tag>.md`, update `CHANGELOG.md` (with issue
    links), and stamp the tag into `recomplauncher.json` via
    `third_party/recomp/tools/stamp-recomplauncher.py`.
  - Pushing a `v*` tag runs `.github/workflows/release.yml` (which calls
    `vita-recomps/vita-recomp-kit/.github/workflows/release-reusable.yml@main`)
    and creates a **draft** release; manual `release.yml` dispatch on GitHub
    `main` produces workflow artifacts.
- **Before publishing the draft (on the draft's actual downloads, not local builds):**
  1. **Verify downloads:** check SHA-256 checksums and build
     attestations/provenance of the draft assets.
  2. **Windows:** unpack the draft zip, build from a dump (`ss-delta.exe --dump
     ... --offline <PUPs> --build-only`), and run a quest — confirm NativeCPU,
     `0` native-to-JIT calls, and `"has the project's fixes"` in the log.
  3. **Android APK on the Thor:** install the draft APK over the previous
     release (update path), confirm on-device setup rebuilds or reuses cleanly
     per the release's expected path (preserving saves/settings), and run a
     mission — confirm NativeCPU and no `"cannot load"` in `vita3k.log`. For a
     first-time setup, pick the dump from `Download/`.
  4. **Windows `--android` route:** deploy onto the Thor from the unpacked
     Windows draft folder, then run a mission.
  5. **Release-specific gates:** read the current release section in
     `docs/03-plan.md` and complete any extra release-specific checks listed
     there (for example, upgrade rebuild vs. native-module reuse checks).
  6. **If a fix is needed after tagging:** delete the draft and the tag, re-tag,
     and re-run checks 1–5 on the new draft.
- **Why Windows alone is never enough:** Windows-only checks previously missed
  three Android faults (missing APK `overrides/eboot.json`, an override pulling
  in a `libc++` clock symbol Android cannot load, and Windows `--android`
  dropping `-fPIC`).

## Keep docs current

- When a phase task completes, tick it in `docs/03-plan.md`.
- Record irreversible choices in `docs/decisions.md`.
- Put new binary facts in `docs/01-research.md` and baseline changes in
  `docs/02-baseline.md`.
