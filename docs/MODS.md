# Installing mods

ss-delta takes two kinds of mods for *Soul Sacrifice Delta*:

| Kind | What it looks like | Example |
|---|---|---|
| **rePatch mod** | a folder named `rePatch` (often in a `.7z`), made for the Vita's rePatch plugin | [Undub patch](https://archive.org/details/soul_sacrifice_delta_undub_patch): Japanese voices from the start |
| **Packaged mod** | a `.zip` with an `ss-delta-mod.json` inside, made for ss-delta | [The Original Raiments: ARKS Armor and Dragonslayer](https://www.moddb.com/mods/the-original-raiments-arks-armor-dragonslayer) (ModDB) |

Both mod formats work with the US, EU and Asia games and can be installed
in either order. ss-delta keeps mods beside the game in `fs/ux0/rePatch/`.
The Asia release includes Japanese voices by default, so it needs no
Undub patch.

A third kind, **texture packs** (replacement images drawn in place of the
game's textures), isn't installed this way: see [Texture packs](#texture-packs).

## Before you start

* Build the game once: start ss-delta and finish the first setup from
  your dump ([INSTALLING](INSTALLING.md)).
* Packaged mods need release 0.4.2 or newer; rePatch mods need 0.4.0 or
  newer.

## 1. Get the mod ready

* **The download is a `.7z` or `.rar`:** unpack it first. ss-delta reads
  folders and `.zip` files only.
* **rePatch mod:** you'll give ss-delta the folder that *holds* `rePatch`
  (not `rePatch` itself), or a `.zip` of that folder.
* **Packaged mod:** you'll give ss-delta the `.zip` that holds
  `ss-delta-mod.json` as it is. Don't unpack it.

## 2. Add it

Adding a mod takes a few seconds and doesn't build the game again.

* **Windows:** close the game, then from the game's folder run
  ```
  ss-delta.exe --dump "C:\path\to\the-mod.zip"
  ```
  Or start `ss-delta.exe --install` and put the mod in the importer's
  add-on row, leaving the game's rows empty.
* **Linux / Steam Deck:** `./ss-delta.x86_64 --dump "/path/to/the-mod.zip"`
* **macOS:**
  `"Soul Sacrifice Delta.app/Contents/MacOS/ss-delta" --dump "/path/to/the-mod.zip"`
* **Android:** long-press the ss-delta icon, choose **Add an add-on**, and
  pick the mod. It has to be a `.zip`; for a rePatch mod, zip the folder
  that holds `rePatch`.
* **RecompLauncher:** use the Add-ons step of the game's setup.

ss-delta then starts the game. The log (`ss-delta/vita3k.log`) names
each mod it installed and the files the game reads from it.

## 3. Check it's on

Open the settings menu (F1, or hold Select on a gamepad). On its Game page,
**Mods (rePatch)** must be on. It's on by default.

For **The Original Raiments**, **Add-ons (DLC)** must be on as well. Then
the two raiments appear in Portraiture → Appearance → Raiments, marked
new. Wear each one as both top and bottom: press △ "Match with Above" in
the bottom list. The [gallery](GALLERY.md#from-the-original-game-mod)
shows them.

## Removing a mod

* **Packaged mod:** `ss-delta --remove-mod <id>` (for The Original
  Raiments: `--remove-mod og-raiments`). The install log names the id.
  If you remove a raiment mod, put on another raiment first: a save that
  wears a removed raiment shows no body until you choose another one.
* **rePatch mod:** delete its folder in `fs/ux0/rePatch/`.
* **All mods:** delete `fs/ux0/rePatch/`, or turn **Mods (rePatch)** off to
  keep them without using them. On Android that toggle is the only way to
  turn mods off for now.

## DjonMarvel Russian translation (EU 1.30)

For just the Russian interface, select **Русский** in **Setup language** or
in **Game → Menu language** (F1, or hold Select). Both choices are available
with a stock US, EU, or Asia installation. The pack below translates the game itself.

In builds with the DjonMarvel importer, install the **European game
(`PCSF00532`) at update 1.30**, then:

1. Use the desktop setup's add-on row or Android's **Add an add-on** and
   pick the May 2024 translation's original **`rePatch.zip`**. A ZIP
   previously converted by `tools/djonmarvel-ru.py` works here too.
2. Confirm **Install and select Russian**. The next launch uses the EU
   game with **Русский** selected. The CLI accepts either ZIP through
   `--dump` and selects Russian automatically.
3. To switch back, choose **Game → Language → English** and restart.
   The installed pack remains available. On desktop, remove it with
   `--remove-mod djonmarvel-ru`.

The importer reads 430 translated game assets and names the restored
Spirits' Falconfeather offering «Соколиное перо духов». The 26 Vita
manual pages stay in the original ZIP. On v0.7.0–v0.7.2, import a
previously converted ZIP and select **Русский** manually.

The [translation team's credits](https://cloud.mail.ru/public/ogH3/RPPJJpWZf/Soul%20Sacrifice%20Delta.txt)
cover the translation, editing, textures, fonts, manual and tools.

## The Original Raiments without ModDB

The two raiments come from the first *Soul Sacrifice*, and ss-delta can't
ship them. If you own the original game (update 1.30, any region), you can
make the same mod yourself with `tools/og-raiments.py`
([INSTALLING](INSTALLING.md#what-you-need)). [ORIGINAL-CONTENT](ORIGINAL-CONTENT.md#the-collaboration-raiments)
explains why they're missing from Delta.

## Texture packs

A texture pack is a folder of images that ss-delta draws in place of the
game's own textures, for example sharper or repainted ones. It needs a
build with **Custom textures** (0.7.0 or later).

### Using one

1. Put the pack's files in `ss-delta/textures/import/<title ID>/` in the
   game's folder: `PCSA00152` for the US game, `PCSF00532` for the EU one,
   `PCSD00079` for the Asian one. Subfolders are fine. Every player
   (`--player 2` and up) reads this same folder.
2. Turn on **Custom textures** (settings menu, Display page, or
   `[display] custom_textures = true` in `ss-delta.ini`) and start the game
   again. The log (`ss-delta/vita3k.log`) says where it reads from and how
   many textures it found.

**F9** reads the folder again while the game runs, so you can change a
file and see it without restarting. A key or button bound to F9 still
works as before.

### Making one

Each file replaces one texture and is named after that texture's hash:
`<hash>.dds` or `<hash>.png`, any size, like `0A1B2C3D4E5F6071.png`.
There are two ways to find the names.

* **Export what you see:** set `[debug] export_textures = png` (or `dds`,
  which keeps the game's compression) in `ss-delta.ini` and play the
  scenes you want. Every texture the game draws is written once to
  `ss-delta/textures/export/<title ID>/` under the name the import looks
  for. Edit a copy and put it in the import folder.
* **Name every texture at once:** `tools/texture-hashes.py` reads the
  game's archives from your own install and lists every texture with its
  name, without playing through the scenes. With `--extract` it also
  writes each one as a DDS to start from:
  ```
  pip install xxhash
  python -I tools/texture-hashes.py <vita_fs> --out texture-hashes --extract
  ```
  `<vita_fs>` is the folder `vita_fs` in `ss-delta.ini` points to.
  `texture-hashes/index.tsv` lists each texture's archive path, format and
  size, and its two names (see "Gamma" below). It reads the archives the
  game reads with your packaged mods installed (`--no-mods` for the
  game's own), so a texture a mod changes gets the name the game will look
  for. `--check <export folder>` compares it with an export. Textures the
  game makes while it runs aren't in the archives; only an export names
  those.

Things to get right:

* **Gamma:** the same picture has two names, one for each way the game can
  sample it (with gamma correction or without), and only the game knows
  which. The import takes gamma from the file, not from the game: a DDS
  in an `_SRGB` format (`BC7_UNORM_SRGB`, for example) is read as gamma
  corrected, any other DDS and every PNG as not.
  * From an export this is already right: a `dds` export of a texture the
    game samples with gamma on is in an `_SRGB` format, and a `png` export
    of one is converted to linear colours (save your edit of it as a PNG
    or a plain `_UNORM` DDS).
  * From `texture-hashes.py` you don't know which name the game uses, so
    put the file under both: under `hash_gamma0` as a PNG or a plain
    `_UNORM` DDS, and under `hash_gamma1` as a DDS in an `_SRGB` format.
    The wrong one for a texture looks washed out.
* **Mips:** a DDS can carry its own mip levels (a full chain looks best
  when the texture is drawn small); a PNG gets none.
* **Button prompts:** a pack that replaces the button atlases (`com_001_*`)
  or a font page wins over the Xbox, Nintendo and keyboard prompts
  ss-delta draws for your controller (**Button prompts** on the settings
  menu's Game page), and an export skips textures those prompts are
  drawing.
* **Speed:** with Custom textures on, textures are hashed in a way that
  costs a little more. Turn it off when you aren't using a pack.

## Troubleshooting

* **Nothing changed in the game:** check that Mods (rePatch) is on and that
  the log lists the mod. A `.7z` is ignored; unpack it.
* **A mod's install log shows your title ID** (`PCSA00152`, `PCSF00532`
  or `PCSD00079`), even if the mod's folder uses another region's ID.
* **The Undub and the raiments together:** add them in any order. A
  packaged mod is merged into the archive the game reads, so it doesn't
  replace the Undub.
