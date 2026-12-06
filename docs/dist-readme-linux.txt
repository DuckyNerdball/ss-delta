ss-delta: Soul Sacrifice Delta 1.30 (US PCSA00152, EU PCSF00532, AS PCSD00079) on Linux
(x86-64; Steam Deck).

Start ss-delta.x86_64 (from a file manager, or ./ss-delta.x86_64 in a
terminal; on a Steam Deck in desktop mode the first time). The first time, it
builds the game from your own dump: a window asks for it (a folder, .zip or
.vpk of the game with its 1.30 update, or the PSN .pkg files with their
licence), downloads the PS Vita firmware from Sony (about 180 MB; the
compiler is in setup/toolchain), installs the game and compiles its code on
this computer, which takes a few minutes. Play then starts the game, and from then on
ss-delta.x86_64 goes straight to it. It needs Vulkan, glibc 2.30 or newer and
nothing else from the system.

Everything stays in this folder: the game (fs), its code compiled for this
computer (ssd_aot_*.so), settings (ss-delta.ini), saves, logs and the shader
cache. The downloads are deleted once the game is built; delete the folder and
the game is gone (apart from the menu entry and Steam entry, if you let the
importer add them). Nothing of the game leaves your computer.

Command line (./ss-delta.x86_64 --help lists it all): --install opens the
importer again (another dump, add-ons); --update rebuilds outdated code from
the installed game (also runs automatically after unpacking a newer release);
--dump <file> builds without the window; --add-to-steam adds the game to Steam;
--fullscreen or --windowed; --set section.key=value sets any setting of
ss-delta.ini for one run; --game <folder> plays the game in another folder.

Android (64-bit ARM with Vulkan; made for Snapdragon handhelds such as the AYN
Thor): once the game is built here, ./ss-delta.x86_64 --android
puts it on the device over USB or Wi-Fi debugging: a window asks how the device
is connected, builds the game's code for Android, downloads adb from Google and
copies the app (setup/android/ss-delta.apk), the game's files and its code.
Saves already on the device stay. The APK also builds the game on the device
itself from your dump, with no PC: install it there and start it (Android in
https://github.com/vita-recomps/ss-delta/blob/main/docs/INSTALLING.md).

US and EU share the recompiled modules. Asia needs its own recompiled eboot,
so keep it in a separate installation. The frontend picks the first installed
title in US, EU, Asia order. To select EU, pass --title-id PCSF00532. To
select Asia, pass --title-id PCSD00079.

Steam Deck: the importer adds the game to Steam as a non-Steam game (its "Add
the game to Steam" box; Steam must be running), so it starts from Game Mode. If
it didn't, run ./ss-delta.x86_64 --add-to-steam, or add ss-delta.desktop from
this folder with "Add a Non-Steam Game" (Steam, Games menu, in desktop mode).
No compatibility tool is needed: it is a Linux program, not a Windows one. The
Deck's controls are a gamepad to the game; the touchscreen is the Vita's front
touchscreen.

Settings: press F1, or hold Select (the View button) on a gamepad for a
second, to open the settings menu over the paused game (Up/Down choose,
Left/Right or Cross change, L1/R1 or Q/E switch pages, Circle, Esc or F1
close). Its last page, Exit, quits the game: press Cross (X) twice on Exit
the game. Window size, fullscreen, vsync, filter, FPS counter, volume and frame rate change
at once; the rest are marked * and take effect the next time the game starts.
The menu writes ss-delta.ini, which can also be edited by hand (paths are there only).

Settings are in ss-delta.ini: resolution, window, fullscreen (F11 or
Alt+Enter while playing), filter, frame rate (frame_rate under [display]:
60 by default, 30 as on the Vita, 40 / 45 for matching or variable-refresh
screens, or 90 / 120 on a high-refresh screen), volume, keyboard and
gamepad bindings. The mouse is the touchscreen: left button front, right
button rear. The Black Rite icon (touch and hold) is also on F and the
gamepad's left trigger ([touch] in ss-delta.ini). F12 saves a screenshot to
ss-delta/screenshots. F5 writes a mark into ss-delta/vita3k.log: press it
when something goes wrong, and mention the mark in a bug report.

Mouse camera: press Tab or click the middle mouse button to capture the
cursor; moving the mouse then turns the camera. Tab, the middle button or
Esc releases it, and the mouse is the touchscreen again. Sensitivity and
Invert vertical are on the menu's Mouse page ([mouse] in ss-delta.ini).
The cursor hides after 3 seconds without mouse motion, or when you use a
key or the gamepad, and comes back when the mouse moves (Hide idle cursor
on the Mouse page; [mouse] hide_cursor).

Intro logos: Skip intro logos on the menu's Game page ([game] skip_intro in
ss-delta.ini) skips the health warning and the company logos at start; the
game opens on its title screen.

Cheats: the menu's Cheats page ([cheats] in ss-delta.ini), all off by
default and switched while the game runs: Infinite health, Unlimited
offerings (casts never run out), Lasting offerings (arms and buffs stay for
the whole quest) and One-hit kills in quests (bosses take five hits),
Invincible (enemies' attacks neither hurt you nor knock you down), Max Lacrima
and Max levels (Life and Magic 99, once the story has opened your Right Arm's
levels). Lacrima and levels are kept when the game saves; export a save first
to go back. In Ad Hoc Play they change only your own sorcerer.

Language: the game has no language option of its own; it uses the console's
language, which ss-delta.x86_64 sets from Language on the menu's Game page
([game] language in ss-delta.ini; takes effect at the next start). The US
game has English, French, Spanish and Portuguese (Brazil), the EU game
English, French, Spanish, German and Italian, and the Asia game Traditional
Chinese, Simplified Chinese and Korean. Other choices fall back to English
on US/EU or Traditional Chinese on Asia.

Button prompts: Xbox, Nintendo or keyboard labels in place of the PlayStation
symbols, from Button prompts on the menu's Game page ([game] button_labels =
xbox, nintendo, keyboard, or auto to follow the device you used last; switches
at once). Each symbol shows the gamepad button bound to it in [gamepad] (A, B,
X, Y, LB, RB, and Xbox's Menu and View for START and SELECT; for nintendo a
Switch Pro Controller's: A on the right, B at the bottom, L, R, + and -), or
the key bound to it in
[keyboard] in a keycap (X, C, Z, V, Q, E, ENT, SHF ...), also in the tutorial
pictures and the text.

Controls: the menu's Controls page lists each Vita button with its key, a
second key, its gamepad button and a second gamepad button, and the Black
Rite. Pick one, press Cross, then the new key, mouse button or gamepad button
(Esc cancels); Square clears it, Triangle restores its default, Reset all
controls (Cross twice) restores them all. A key or button already in use
changes places with the old one. The gamepad's triggers (LT, RT) can be bound
to any Vita button too, e.g. RT as a second D-pad up ([gamepad] up = dpup,
righttrigger); they still work as L2 and R2 as well, which the game reads only
with PS TV controls on. The mouse's
side buttons can be bound; its left and right buttons too, which then act only
while the mouse camera has the cursor.

The add-ons (raiments, hoods, additional pacts) are unlocked: their content
is in the game since update 1.30, and ss-delta.x86_64 records them in your
save once ([game] dlc in ss-delta.ini; a copy of the previous file goes to
ss-delta/save-backups). The ones PSN gave as gifts at Cassus (Soulbinder and
other raiments, hoods, the Fox Sigil) appear in the loaded save, marked NEW,
and so do the raiments only Japan had (Sylvan, Benkei; [game] japan_raiments).
So do the original Soul Sacrifice's 20 pre-order offerings (Spirits' Flamepike
and the rest; [game] spirits_offerings), which Delta keeps switched off: ss-delta
switches them on in a copy of the game's patch archive in fs/ux0/rePatch.
The original Soul Sacrifice's ARKS Armor and Dragonslayer can be added as a mod
made from your own copy of that game (INSTALLING on the project's page).
Sortiara, who fights beside you in the early story, can join your allies:
[game] sortiara_ally = true (off by default). The game keeps her once it saves.

US and EU take the Japanese Voice-over Pack. Asia includes Japanese voices
and takes the English Voice-over Pack. You can add your region's pack (a
decrypted folder or .zip, or its .pkg with its work.bin or .rif beside it)
without building again:
  ./ss-delta.x86_64 --dump "<the pack>"
or with ./ss-delta.x86_64 --install, the add-on alone in the importer. In
the game: Options, Lang/Sub Settings, Voice Language, Japanese (US/EU) or English (Asia).

Mods made for rePatch, such as the Undub patch (Japanese voices from the
start on US/EU), are added the same way: unpack the .7z and give the folder
that holds rePatch (or a .zip of it). The mod
is kept in fs/ux0/rePatch, the game's files stay as they are; Mods
(rePatch) on the menu's Game page ([game] repatch) turns it off. A
packaged mod (a .zip with an ss-delta-mod.json in it, such as the original
game's raiments) is added the same way, as it is, without unpacking it:
it is merged with the Undub instead of replacing it, in either order.
./ss-delta.x86_64 --remove-mod <id> takes one out again.

Saves are in ux0/user/00/savedata under your title ID (PCSA00152, PCSF00532
or PCSD00079). To use a save from a Vita (decrypted, e.g. with
VitaShell or Apollo), or from the Windows port, run
  ./ss-delta.x86_64 --import-save <folder or .zip> [--slot 2]
The game has three save slots (default 1); the save folder as it was is kept
in ss-delta/save-backups. To copy a slot out:
  ./ss-delta.x86_64 --export-save <folder> [--slot 2]

Ad Hoc Play (Librom, Network, Ad Hoc Play) works between copies of the game:
start ss-delta.x86_64 for player 1 and run-player2.sh (ss-delta.x86_64
--player 2) for player 2, up to --player 4. One copy creates a room, the
others use Search for Room. Each player has its own saves (ux0/user/0<N-1>,
copied from player 1's on its first start), log and config
(ss-delta/player<N>); ss-delta-player<N>.ini next to ss-delta.ini overrides
settings for player N. [multiplayer] in ss-delta.ini: network = lan (the
default: computers and devices in one network, Windows, Linux, macOS or
Android, each running the game; over the internet through a VPN such as
Tailscale or ZeroTier, the
other players enter the host's VPN address in Peers on the settings menu's
Multiplayer page: docs/ONLINE-PLAY.md in the source repository) or local (copies on this
computer), and gamepad = 1-4 to give each copy its own gamepad.

ss-delta is built from Vita3K (https://github.com/Vita3K/Vita3K) and is under
the GNU GPL version 2. The ssd_aot_*.so files and the game files are derived
from your own copy of the game: do not share them.
