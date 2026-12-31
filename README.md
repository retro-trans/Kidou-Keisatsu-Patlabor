# Kidou Keisatsu Patlabor — translation project

An English translation of **Kidou Keisatsu Patlabor** (Mobile Police Patlabor),
the 1994 Super Famicom game, and the tools that build it. It supports the
Japanese cartridge release (header title `PATLABOR`, 12 Mbit).

## Contribute

All the text is in English, but most cases have only been checked at their
openings. The project needs people to play cases 3 to 21 to the end, proofread
the script, and try it on real hardware. If you want to help with this project
or the next, please join my Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

## Play it

The latest release is
**[v0.8.0](https://github.com/retro-trans/Kidou-Keisatsu-Patlabor/releases/tag/v0.8.0)**,
the first public one. It puts the dialogue, cutscenes, case titles, choices,
menu buttons, ending, and the title and Sound Room logos in English.

### Apply

Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest),
choose **Automatic**, and click **Refresh catalog**. Select your Japanese `.sfc`
file, choose **Latest**, and click **Patch**.

To patch by hand, use Delta Patcher or xdelta3 and keep checksum verification on.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| Super Famicom | Japan | Japanese cartridge dump, uncompressed `.sfc` with no copier header, 1,572,864 bytes | `Kidou-Keisatsu-Patlabor-English-v0.8.0.xdelta` |

    xdelta3 -d -s "Kidou Keisatsu Patlabor (Japan).sfc" Kidou-Keisatsu-Patlabor-English-v0.8.0.xdelta "Kidou Keisatsu Patlabor (English v0.8.0).sfc"

| | Japanese ROM | English v0.8.0 |
| --- | --- | --- |
| Size | 1,572,864 bytes | 2,097,152 bytes |
| CRC32 | `0BAC88BB` | `EA4F2E3F` |
| SHA-1 | `a2bd5fdad41f4687b882c52c040226da0dfcf10e` | `4a8d16405834c2d88787cdd8f5f426089294c045` |

If your file is 512 bytes larger, it has a copier header. Remove the header first.

**Start from power-on.** Do not load an emulator save state from the Japanese
game, because it keeps old data in memory. Saves made in the Japanese game have
not been tested, so back yours up first.

## Translate it

You need Python 3 and your own dump of the Japanese cartridge, without a copier
header. Put it in the project folder as `Kidou Keisatsu Patlabor (Japan).sfc`.
Its size and checksums are in the table [above](#apply).

```sh
python tools/extract_text.py                                      # read the Japanese text from your ROM
#   ... edit the English in work/translation/en/raw/*.txt ...
mkdir -p work/output
python tools/build.py 0.8.0                                       # build the English ROM
python tools/verify_rom.py work/output/Patlabor_EN_0.8.0.sfc      # never skip this
```

Each line in `work/translation/en/raw/` starts with its record ID. Keep the ID
and the control codes, and change only the English. The build stops if a line
does not fit. [The translation brief](docs/translation_brief.md) covers voice,
names and layout limits.

To make a patch from your build:

```sh
python tools/bps.py make "Kidou Keisatsu Patlabor (Japan).sfc" work/output/Patlabor_EN_0.8.0.sfc Patlabor_EN_0.8.0.bps
```

## What is here

| Path | Contents |
| --- | --- |
| [work/translation/en/](work/translation/en/) | The English script. Edit the files in `raw/`; the `.en.json` files are generated from them |
| [work/glossary/glossary.json](work/glossary/glossary.json) | Names and terms, with sources |
| [work/font/](work/font/) | The dialogue, case title and button fonts, as editable text |
| [work/ui/](work/ui/) | Logo and map label data, and labelled screenshots |
| [asm/vwf.asm](asm/vwf.asm) | The proportional text renderer and other code added to the game |
| [tools/](tools/) | Extractor, builder, checkers and emulator scripts |
| [docs/rom_notes.md](docs/rom_notes.md) | How the game stores and draws its text, and the hardware risks |
| [docs/debug_tools.md](docs/debug_tools.md) | Every tool and its command |
| [docs/coverage.md](docs/coverage.md) | What is translated, checked and still untested |
| [CHANGELOG.md](CHANGELOG.md) | Every build and what changed |

## Using these tools

Extracting, building, checking a ROM and making patches need only Python 3.
The screenshot and image tools also need Pillow.

The in-game checks run on Windows with
[Mesen 2.1.1](https://github.com/SourMesen/Mesen2/releases/tag/2.1.1) unpacked
in `work/emulator/mesen/`. They also need savestates, which are not included.
See [the tool guide](docs/debug_tools.md).

## Do not sell this

This translation is free. Do not sell it, and do not sell anything made with it:
no pre-patched ROMs or cartridges, no loaded consoles, no paywalled or ad-gated
downloads.

This is an unofficial fan translation. The game belongs to its owners, credited
on its title screen as HEADGEAR, EMOTION, TFC, SHOGAKUKAN and BEC. This
repository has no ROM and no dump of the Japanese script. You supply your own
copy of the game.

You are welcome to fork this, change it, or translate the game into another
language, as long as it is noncommercial and you give credit. The tools use the
PolyForm Noncommercial license and the translation uses CC BY-NC 4.0. See
[LICENSE.md](LICENSE.md).

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tooling and reverse engineering were done with Claude (Anthropic),
directed by pow. The translation is machine-produced and then edited.

Testing uses the [Mesen](https://github.com/SourMesen/Mesen2) emulator.

## Status

| | |
| --- | --- |
| Translation | Complete: 1,320 dialogue records (one is empty) and 307 title and cutscene records |
| Text check | All 1,615 dialogue pages and 286 cutscene lines match the intended text in the emulator |
| Case openings | All 21 checked |
| Played to the end | Cases 1 and 2, on build 0.1.0 |
| Human proofreading | None recorded yet |
| Real hardware | Not tested. The ROM grows from 12 to 16 Mbit |

[docs/coverage.md](docs/coverage.md) lists what has not been tested.
