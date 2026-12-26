# Debug tools

Run everything from the project folder. Mesen 2.1.1 lives in `work/emulator/mesen` (portable, sound off, volume 0) and runs without a window.
Savestates are in `work/emulator/states`, screenshots in `work/emulator/shots`.

| Task | Command |
| --- | --- |
| Build | `python tools/build.py 0.2.2` |
| Check a built ROM (strings, changed bytes, checksum) | `python tools/verify_rom.py work/output/Patlabor_EN_0.2.2.sfc` |
| Follow the base label on the sortie maps | `python tools/check_map_label.py work/output/Patlabor_EN_0.2.2.sfc 2 5 12` (case index, 0 = case 1) |
| Draw every dialogue page in the running game and compare tiles | `python tools/verify_dialogue.py <rom>` (needs `talk.mss`) |
| Draw every cutscene line in the running game and compare pixels | `python tools/verify_cutscenes.py <rom>` (needs `en_a.mss` from the same build: run `python tools/make_states.py <rom> boot` first) |
| Play the opening of all 21 cases, screenshots + RAM guard | `python tools/tour_all.py <rom> [first last]` -> `shots/all_NN` |
| Play one case from the prologue state | `python tools/tour.py <rom> <case index> [presses] [every]` |
| Preview a between-case scene, ending or staff roll | `python tools/scene.py <rom> 83 <shots> <frames> <out dir>` |
| Find low RAM nothing uses | `python tools/ram_audit.py <rom>` |
| Play step by step with normal controls | `python tools/play.py <rom> <slot> <out> "right%60 a@110 s chase60 s"` (tokens are listed in the file) |
| Random play, several seeds at once | `python tools/monkey.py <rom> <slot> <frames> 1,2,3` |
| Win a fight by keeping the best of six random plays per round | `python tools/climb.py <rom> <slot> <rounds>` |
| Raw screenshots of menus, attract and case openings | `python tools/gallery.py <rom> boot,hq,hangar,case05` |
| Several branches from saved positions, many shots | `python tools/gal_tokens.py <rom> "name=state:tokens" ...` |
| Ending with a clean screen | `python tools/ending2.py <rom> 145 90 <out dir>` |
| Rebuild the labelled screen gallery | edit `tools/gallery_list.txt`, then `python tools/gallery_pick.py` |
| Contact sheet of a shots folder | `python tools/shots.py <dir> [columns] [width]` |
| Disassemble / find references | `python tools/dis65816.py <rom> 808CA5 40 1 0`, `python tools/xref.py <rom> 1FA7` |
| Labelled UI screenshots | `python tools/ui_sheet.py` -> `work/ui` |
| Review sheets (Japanese + English, local only) | `python tools/review_sheet.py` |
| Apply a list of corrected rows | `python tools/apply_fixes.py fixes.txt [--write]` |
| Committable English copies | `python tools/strip_jp.py` |
| Patch make / apply | `python tools/bps.py make <original> <patched> out.bps`, `python tools/bps.py apply <original> patch.bps out.sfc` |

Custom scenarios: `tools/emu.py` takes a list of steps (`wait`, `press`, `shot`, `dump`, `save`, `load`, `poke`, `lua`). Lua helpers in `tools/lua`:
`dmalog.lua` (every VRAM upload), `trace.lua` (first hits of chosen addresses), `pchist.lua` (where the CPU is stuck).

## Finding a line
1. Search the English in `work/translation/en/raw/`; the id is in front of it (`83_0573`).
2. `work/source/scenes/mNN.txt` shows the row in scene order with the portrait id.
3. Edit, build, then run the two `verify_*` commands.

Hot reload is not available: a savestate keeps working after a text change because the text stays in ROM, so rebuild and load the state again.
Old savestates break only if the renderer's RAM address changes.
