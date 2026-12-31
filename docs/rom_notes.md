# Kidou Keisatsu Patlabor (SFC) - ROM notes

## Source image
| Field | Value |
| --- | --- |
| File | `Kidou Keisatsu Patlabor (Japan).sfc` (no copier header) |
| Size | 1,572,864 bytes (12 Mbit) |
| SHA-1 | `a2bd5fdad41f4687b882c52c040226da0dfcf10e` |
| MD5 | `eae8b035e3494dccc19a1f30c6463128` |
| CRC32 | `0BAC88BB` |
| Header | title `PATLABOR`, map `$30` (LoROM, FastROM), type `$02` (ROM+RAM+battery), ROM size byte `$0B`, SRAM `$03` (8 KB), country 0, version 0 |

LoROM: file offset = `(bank & $7F) * $8000 + (addr & $7FFF)`. Banks `$80-$AF` are used; the ROM has **no free
space** (no `$FF`/`$00` runs), so new code and text go to an expansion (banks `$B0-$BF`, file 0x180000+).
The header size byte already says 16 Mbit, so growing the file to 2 MB needs no header change.
Real-hardware note: a 12 Mbit cart mirrors `$A0-$AF` into `$B0-$BF`; nothing found so far relies on it,
but it has not been proven. See "Hardware risks" below.

## Font
- File 0x30000-0x37EFF (`$86:8000`), 1bpp, 16x16 glyphs, 0x3F0 glyphs.
- Stored as an 8x8 tile sheet 16 tiles wide: each 256-byte block holds 8 glyphs; glyph `g` is at
  block `g/8`, tile column `(g%8)*2`: top-left, top-right tiles in tile row 0, bottom tiles in tile row 1.
  Address of the top half: `$86:8000 + (g>>3)*$100 + (g&7)*$10`, bottom half `+$80`.
- Glyphs 0x000-0x2FF: 768 kanji in order of first use; 0x300-0x3EF: hiragana, katakana, digits, A-Z, a-z,
  punctuation. `tools/charmap.json` (built by `tools/make_charmap.py`) maps every glyph.

## Text encoding (both engines)
| Bytes | Meaning |
| --- | --- |
| `00-EF` | glyph 0x300 + byte (kana, alphanumerics, punctuation) |
| `FF xx` | kanji glyph 0x000 + xx |
| `FA xx` | kanji glyph 0x100 + xx |
| `F9 xx` | kanji glyph 0x200 + xx |
| `FB` | end of string |
| `FC` | new line |
| `FD` | page break, wait for button (dialogue engine only) |
| `FE` | blank cell |
| `F8` | second kind of blank (cutscene engine; used to centre titles) |
| `F7 xx` | set text attribute `$1FB5` (cutscene engine; colour, bit 7 = large) |

## Dialogue engine (in-mission conversations, battle shouts)
- Routine `$80:8CA5`, state at `$180F-$1821`. `$1818` = 16-bit text pointer, `$1810` = columns (`$12`),
  `$1811` = rows (3), `$181B/$181C` = cell position, `$181A` = characters per call.
- Text bank: `$83` when bit 0 of `$181F` is clear, `$84` when set. Missions 0-9 use `$83`, missions 10+ use `$84`
  (`$1F19` = mission number, compared with `$0A` at `$80:8CCF`).
- Each character is copied from the font into a 2bpp tile buffer at `$15FF+` (8 rotating slots) and queued
  for VRAM upload (`JSR $850F`); every cell of the window has its own four tiles, so the window is in
  effect a bitmap. This is what makes a variable-width font possible.
- Pointer setters (`STA/STY $1818`): `$80:B1EB` (script A opcode `F4`), `$80:EE60` (script B opcode `FE`),
  `$80:EA8D`, `$80:F421`, `$80:F628` (hard-coded battle lines such as `$B197`, `$B25B`).

## Scripts
- Script B: interpreter `$80:ED2D`, data bank `$83`, opcode = byte, handler table `$83:851D`
  (index `(op ^ $FF) * 2`, 17 opcodes `FF..EF`).
  - Text command: `FE ptr16 face flag`. `face` selects the portrait (palette from `$81:853F`), bit 6 = clear
    both portraits; `flag` bit 0 = side.
  - Mission table `$83:8587`: 22 words, one per mission, each pointing to that mission's script list.
- Script A: interpreter `$80:B0AE`, data bank `$81`, handler table `$81:873E`, opcode `F4 ptr16` sets the text pointer.
- All 1,320 dialogue strings are reached through bank `$83` script data (file 0x18000-0x1B107).

## Cutscene / title engine
- Routine `$82:C29F`, pointer `$1FA7`, 16x16 glyphs, default page `$E000`; types 2 characters per frame.
- Text in bank `$AF` (file 0x17C4FD-0x17F459): 21 case-file titles, inter-mission scenes, the opening narration.
  A pointer table sits directly before the text (file 0x17C2xx-0x17C4FC).
- Also used with RAM-built strings at `$7E:F000` (`$82:EE2A`).

## Text blocks
| Block | File range | Strings | Bytes | Engine |
| --- | --- | --- | --- | --- |
| `d83` | 0x1B108-0x1F63D | 602 | 17,718 | dialogue |
| `d84` | 0x20072-0x24FB2 | 718 | 20,289 | dialogue |
| `cAF` | 0x17C4FD-0x17F459 | 367 | 12,125 | cutscene |

## Text drawn as graphics
| Text | Where | How the patch replaces it |
| --- | --- | --- |
| Battle and briefing buttons (29) | 2bpp 64x16 labels, uploaded by the scene lists `$81:809E` (battle), `$81:EC85` / `$81:EC8C` (briefing) to VRAM word `$4D00` / `$5D00` | English tiles from bank `$B6` uploaded over them |
| Headquarters buttons (6 + digits 2, 3) | list entry `$81:EC59`, VRAM word `$4D00`, length `$C00` | same |
| Title logo | Mode 7 tiles 1-`$7F`, `$D6`-`$EA`; map entry `$81:F825` = width, height, VRAM word, source | own tiles and map in bank `$B7`, built from the game's English logo (tiles `$80`-`$D5`) |
| Sound Room logo | list entry `$81:ECB1`, 4bpp tiles `$10`, `$26`-`$2F`, `$36`-`$3F`, `$A9`-`$C2` | same method |
| Base label on the Tokyo map | Mode 7 tiles 202-207 (24x16 px, compressed in the ROM), list entry `$81:EC20` | tiles replaced with water by hook `$82:B969`; "SV. II" (original: "SV.II") drawn as two 16x16 sprites (tiles `$130`/`$132`, date palette) by hook `$80:9345`; data in bank `$B7` |
| (label risks) | 640 bytes are sent while the screen is blanked; flag byte `$7E:1C18` (looked unused in the RAM audit); two extra sprites per map frame | not tested on real hardware. During a sideways scroll the label can drift a few pixels from the base marker for a moment |
| Save date (year/month/day signs) | string `$81:F28A`, drawn with the original 16x16 font | three font glyphs (`$0C2`, `$288`, `$06B`) redrawn as `.` `.` and blank |

Unit data screens, gauges, menus of the title and Sound Room were already English. The game spells Asuma's surname
`SINOHARA` on the unit data screen; this is original art and was left alone.

## Display
Text windows run in a hi-res mode (512 half-width pixels). One text cell is 16 half-width pixels = four plain 2bpp tiles
(left, right, and both `+$10` for the lower half). Dialogue: 18 cells x 3 lines = 288 px per line. Cutscenes: 16 cells = 256 px,
speaker name + 3 lines; every line after the first is indented one cell by the engine. Mission dialogue pages advance with A only.

## English patch layout (16 Mbit)
| Bank | Content |
| --- | --- |
| `$B0` | renderer (`asm/vwf.asm`), tables, version tag at `$B0:FFE0` |
| `$B1`-`$B4` | dialogue |
| `$B5` | cutscene text, titles, credits |
| `$B6` | button tiles |
| `$B7` | title and Sound Room logos, base label |
| `$B8`-`$BD` | fonts, pre-shifted to 28 pixel positions: codes `$20`-`$7F` dialogue face, `$80`-`$DF` narrow face for the double-width case titles |

No script or pointer table is changed. The first bytes of each old string hold a redirect: dialogue = bank index 0-3 + 15-bit address,
cutscene = 15-bit address. The engine's text pointer has bit 15 set for an old location and clear for a new one.

| Hook | Purpose |
| --- | --- |
| `$80:8D28` | dialogue: next cell |
| `$80:8EDF` | dialogue: after a cell is queued |
| `$82:C2C7` | cutscene: next cell (also entered with a 16-bit accumulator after a line break) |
| `$80:856A` | scene-load uploads: English buttons and logos |
| `$82:B969` | Mode 7 tile load: base label on the Tokyo map |
| `$80:9345` | end of the per-frame sprite pass: adds the base label sprites |

Renderer RAM: `$7E:1C15`-`$1C17` (pen position, dialogue bank, cutscene pen). `tools/ram_audit.py` found `$1C0D`-`$1C1C` untouched in
all 21 case openings, the menus and the attract sequence, and no code refers to it. (An earlier choice, `$1D14`-`$1D16`, was wrong: it lies in the
unit gauge table `$1D01`-`$1D1E`, filled only in cases with several enemies.)

Between-case scenes: `$1F31` = scene number, player `$82:F157`. `$82` prologue, `$83` ending and staff roll, `$84`-`$88` attract,
`$89`/`$8A` before the last cases.

## Real-hardware risks
Tested in Mesen 2.1.1 only; not on a console or flash cart.
- **ROM size.** The file grows from 12 to 16 Mbit. The header already said 16 Mbit. A 12 Mbit cartridge mirrors `$A0-$AF` into `$B0-$BF`;
  no read of `$B0-$BF` by the original code was found, but this is a search result, not a proof. A reproduction board needs a 16 Mbit ROM.
- **Upload time.** The extra uploads (up to `$1F00` bytes for the title) run in the game's scene-load routine with the screen blanked
  (checked in the emulator for title and scene loads). They must never be called during display.
- **DMA registers.** The title upload switches channel 0 to `$2119` and restores `$2118`; the others use the registers as the game left them.
- **Speed.** The renderer draws the same two cells per frame as the original. No slowdown was seen in Mesen.
- **FastROM.** All new code runs from banks `$B0+` at the speed the game itself selects.
