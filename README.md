# Scratch Archive

A personal offline archive of Scratch projects from 2010-2013: my accounts (Arcade828, IllAddMyself, TheAMVGuy), their favourites, two friends and two creators I admired. It looks like the 2011 site and plays every project offline in the TurboWarp player. Windows only.

`README.txt` is the original brief.

**To open it:** double-click `Scratch Archive.exe`. It serves the site at http://localhost:8311 and opens the browser. To quit, right-click its system tray icon and choose Exit.

Result (2026-12-16):
- 79 of 85 projects playable offline, including all 30 shared by the owner. 76 came from Scratch, 3 from Wayback: 1336591 WHAT IS LOVE, 1741820 TRON LEGACY THE GAME, 1641547 McDonald's Tycoon.
- 6 favourites have no known copy; shown as placeholders: 1828845 Dynamite AMV \*FIXED\*, 1759421 Fruit Catcher, 1731719 RUR, 1711290 iPad Mini, 1852137 For Bwado, 1769039 Higher-AMV (feat. X-cube). Authors of 1731719 and 1852137 are unknown.
- 2011 look uses the original stylesheet and graphics. 44 projects have their 2011-2013 page saved, giving 2,496 comments plus tags.
- Following and follower lists are shown for all three accounts.
- Friends added at the owner's request, shared projects only: JAK18 (51) and madcow2000 (6). All 57 playable; 3 were already in the owner's favourites. The archive now holds 139 projects, 133 playable. Wayback had no further project pages for either friend.
- "Scratch Greats" (owner's request; creators admired at the time, not friends), shared projects only: 08jackt (58, Australia, 2010-2020) and goalkeepery (80, Netherlands, 2009-2011). The owner wrote "goalhangery"; that account does not exist, and goalkeepery (followed by Arcade828) was confirmed. All 135 new projects are playable; 3 were already in the archive. The archive now holds 274 projects, 268 playable. Wayback added old pages for 88 of their projects, so 132 projects now have a 2011-2013 page and 9,014 comments in total. The top menu links to "friends" and "greats" on the home page instead of naming every account.
- Several 08jackt games open on a "Please Switch to the Flash Viewer!" notice; pressing Space continues. It is part of the original. 10 more lost text labels were redrawn (1664101, 1518139, 981946, 2238353), and 1 pen image in 1458347 3D Chamber 1 is missing.
- 2238353 Fable Quest 3 lacks 2 images that Scratch had already lost by 2022 (the "Destiny Forrest" backdrop and one enemy attack frame). Scratch serves an empty placeholder for them, so `download.py` now checks every asset against its MD5 name and records mismatches as missing.
- Full retest of all 268 playable projects (2026-12-17): all load, no external requests, sound heard in 150 of the 179 that use it. In 6 projects (734457, 869168, 985163, 1324515, 1432662, 2135298) a few scripts cannot use TurboWarp's compiler; they run in its normal interpreter instead, which was checked.
- Code view (owner's request, Arcade828 only): each of the 12 project pages has a read-only "See inside" section. It covers 589 scripts, drawn with scratchblocks 3.7.2 in the Scratch 2 style. The text comes from `tools/export_code.js` (parse-sb3-blocks 0.5.2) and is saved twice: `site/code/<id>.json` for the page and `raw/code/<id>.txt` as plain text. Block wording follows Scratch 3, e.g. "start sound" where Scratch 1.4 said "play sound". Empty input slots are kept as they were, e.g. one in 1699327 Jumper Man!.
- Not done, by the owner's choice: more comments from around 2013 (dropped 2026-12-17). Scratch still holds 97 comments on the owner's projects, dated 2011-2022, if it is ever wanted.
- Git: the whole `Scratch Archive` folder is the repo https://github.com/asmerdon/scratch-archive (`tools/node_modules` excluded).
- To add another account: add the name to `FRIENDS` or `GREATS` in `tools/accounts.py`, then run `download.py`, `wayback.py` and `rebuild-site.bat`.

Layout:
- `raw/`: originals from Scratch and Wayback. `manifest.json` has sources, hashes and failures.
- `site/`: generated pages and the player (TurboWarp Scaffolding 0.4.0).
- `tools/`: `download.py`, `wayback.py`, then `rebuild-site.bat` (runs `rebuild_text.py`, `watchers.py`, `build.py`). `build-launcher.bat` compiles `Launcher.cs` (close the archive first). `export_code.js` and `tests/check-all.js` need `npm install` in `tools/` and the archive running. `tests/check-all.js` is the test used (needs Chrome; paths are hard-coded; optional project IDs as arguments).

Fixes made for playback, to keep if the player is ever replaced:
- TurboWarp's Scratch 1 importer drops on-screen counters, lists and timer readouts. `watchers.py` reads them from the `.sb` files and `player.js` restores them.
- 25 text labels missing from Scratch's servers (1851826 and 1664101) were redrawn from wording stored in the project. They are approximations, kept in `site/rebuilt/`.
- 1 pen image in 879463 is still missing.

The friends' 54 new projects passed the same test. The details below are for the owner's 79.

Tested in headless Chrome with outside hosts blocked: all 79 load and start, no broken images or sounds, no external requests. Sound was heard in 56 of the 68 projects that use it. Of the rest, those examined play sound only later in the game or after a certain action, or were triggered by hand. Games were not played through to the end.

Known quirks that come from the originals: 1611110 Super PONG! needs the green flag clicked twice; 1814337 Nyan Cat entry has no music in its file.

## Third-party code

TurboWarp Scaffolding (MPL-2.0), scratchblocks (MIT) and parse-sb3-blocks (BSD-3-Clause); the first two are in `site/vendor/` with their licences; parse-sb3-blocks is installed by `npm install` in `tools/`. Projects belong to their authors and were shared on Scratch under CC BY-SA 2.0.
