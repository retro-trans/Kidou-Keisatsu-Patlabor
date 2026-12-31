# Changelog

## 0.8.0 (2026-12-31) - first public release
- The game is the same as 0.2.3 except for the version tag inside the ROM and its checksum.
- Checks repeated: 1,686 strings, 1,615 dialogue pages and 286 cutscene lines match. An in-game save from 0.2.3 loads.
- Released as an xdelta patch for the Japanese ROM. Added the licenses: PolyForm Noncommercial for the tools, CC BY-NC 4.0 for the translation.

## 0.2.3 (2026-12-26) - map label style, local only, not released
- The base label on the Tokyo map is now bold yellow with a black edge, chosen by the project lead, and reads "SV. II". The original's pixels show "SV.II" with one dot, after the V.
- Only the label's picture changed. Text checks repeated: 1,615 dialogue pages and 286 cutscene lines match. Seen on day and night maps and during a sortie.

## 0.2.2 (2026-12-26) - map label as text, local only, not released
- The base label on the Tokyo map now reads "S.V II" in the dialogue font, white with a black edge. It replaces the "SV2" drawing of 0.2.1.
- The label painted on the map is covered with plain water and the new one is two sprites, so the map's 1.6x stretch no longer distorts it.
  It follows the map while it scrolls and disappears when the map zooms in (the original label grew with the map).
- New hook at `$80:9345`; new check `tools/check_map_label.py`. Seen on the day, dusk and night maps and the sortie maps of cases 1, 3-8, 10 and 12-18. Cases 19-21 show no map; the sorties of cases 2, 9 and 11 were not followed.
- Text checks repeated: 1,615 dialogue pages and 286 cutscene lines match.

## 0.2.1 (2026-12-26) - map label, local only, not released
- The base label on the Tokyo map, "S.V.II" in the original, is redrawn larger as "SV2" at the owner's request. The date is original art and stays.
- New hook at `$82:B969` copies 384 bytes over six map tiles after the game loads them, with the screen blanked. New tool `tools/map_label.py`.
- All text checks repeated: 1,615 dialogue pages and 286 cutscene lines match. Looked at on the day, dusk and night maps.

## 0.2.0 (2026-12-26) - normal-width font, local only, not released
### Game
- New dialogue and cutscene font with normal letter proportions (capitals 5.5 x 8 pixels, small letters 4.5 x 6); 0.1.0 used 3.5 x 10 and 3.5 x 7.
  Case titles keep the narrow letters because the engine doubles their width.
- Text re-wrapped for the wider letters: 1,615 dialogue pages (was 1,545). 38 cutscene lines and 5 answer choices in case 2 shortened to fit.
- Buttons redrawn at the same height; the thin face is gone. Renamed to fit: `2x Punch` -> `2xPunch`, `Dropkick` -> `D-Kick`, `R-Cannon` -> `Cannon`,
  `Baton Hit` / `Baton Jab` / `Baton Low` -> `Baton` / `Jab` / `Low Jab`, `Surrender` -> `Yield`. Six longer labels use a slightly narrower face.
- Staff roll: names moved left so every row fits in 16 cells. The build now rejects longer rows (the engine starts the next row before they finish).
### Notes
- Font data now fills banks `$B8`-`$BD`. No renderer code or hook changed. In-game saves from 0.1.0 work; emulator quick saves should not be carried over.
### Tools
- `make_states.py <rom> boot` remakes the start state from power-on; needed for each build. `verify_cutscenes.py` runs in parallel parts.

## 0.1.0 (2026-12-23) - first complete English build, local only, not released
### Game
- All 1,626 Japanese strings translated (dialogue, case titles, cutscenes, ending, narration).
- New proportional-font renderer for mission dialogue and cutscenes; text moved to expanded ROM (12 -> 16 Mbit).
- 35 menu buttons, title logo, Sound Room logo and save dates in English.
- Staff roll re-spaced for the new font; closing hint about hidden techniques put into correct English.
### Fixed while testing
- Continue screen froze: the cutscene hook assumed an 8-bit accumulator, which is not true after a line break.
- Renderer variables overlapped the enemy gauge table in cases with several enemies; moved to `$1C15`-`$1C17`.
- Three choice pairs in case 2 wrapped onto extra lines; shortened, and the build now rejects this.
- Staff roll rows with deep indents ran into the next line.
### Review
- Accuracy, editorial and proofreading passes over every translated row; 40 rows changed.
### Playtest (2026-12-23)
- Cases 1 and 2 played to the end: no UI fault, no Japanese text. ROM unchanged. Details in `docs/coverage.md`.
- 2026-12-25: 285 labelled screenshots of the build in `work/ui/screens_0.1.0`, including sparring, Combo, Counter and fights in later cases. No fault found; ROM unchanged.
### For the project owner
- Decided 2026-12-23: the names stay `Ohta` and `Gotoh`. Still open:
- Game-original names marked `needs check` in the glossary, and the reading `Isawa` (`83_0528`).
- `84_0668`: the Ingram and the Gustav are "stepbrothers"; "half brothers" is also possible.
- `cAF_0009`: title "The Survival" copies the original's English; "Survival Game" would be clearer.
- `83_0163`: a schoolgirl's crude insult; the English uses a different image of about the same strength.
- `83_0336` / `83_0354`: the sum differs between the two branches in the original (one or ten million yen); kept.
### Tools
- `build.py`, `asm65816.py`, `verify_rom.py`, `verify_dialogue.py`, `verify_cutscenes.py`, `tour_all.py`, `scene.py`, `ram_audit.py`, `hw_check.py`,
  `bps.py`, `strip_jp.py` and others; see `docs/debug_tools.md`.

## Before the first build
### Tools
- `tools/dis65816.py`: 65816 disassembler for LoROM addresses.
- `tools/xref.py`: finds absolute-address references to a RAM/ROM address.
- `tools/gfxdump.py`, `tools/fontdump.py`, `tools/fontsheet.py`: tile and font viewers.
- `tools/make_charmap.py` -> `tools/charmap.json`: glyph table for all 1,008 glyphs.
- `tools/patlib.py`: ROM access, address mapping and the text decoder.
- `tools/extract_text.py`: extracts 1,687 strings (dialogue banks `$83`/`$84`, cutscene bank `$AF`) to
  `work/source/` with ids, fingerprints, pointer references, mission number and portrait id.
- `tools/dump_scenes.py`: per-mission reading scripts in script order with portrait ids (local only).
### Glossary
- `work/glossary/glossary.json`: first pass, 46 entries (cast, ranks, organisations, Labor names) with sources;
  game-original names are marked `needs check`.
### Docs
- `docs/rom_notes.md`: ROM identification, font format, text encoding, both text engines, script commands.
- `docs/coverage.md`: coverage inventory.
