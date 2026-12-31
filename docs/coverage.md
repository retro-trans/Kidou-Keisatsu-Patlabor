# Coverage - build 0.8.0

## Translation
| Category | Source | Records | Status |
| --- | --- | --- | --- |
| Dialogue, cases 1-10 + common battle lines | `d83` | 602 (1 empty) | all translated, reviewed, inserted |
| Dialogue, cases 11-21 | `d84` | 718 | all translated, reviewed, inserted |
| Case titles, scenes between cases, ending, opening narration | `cAF` | 307 | all translated, reviewed, inserted |
| Staff roll and attract credits | `cAF` | 60 | English in the original; re-spaced. Three rows of the closing hint reordered into correct English |
| Battle, briefing and headquarters buttons | graphics | 35 + 2 digit cells | all replaced |
| Title logo, Sound Room logo | graphics | 2 | replaced |
| Save date | font glyphs | 3 | replaced by dots |

Left as in the original: `SINOHARA` on the unit data screen, other English screen text, and the police lettering painted on the Ingram's shield.

## Checks on the running game (Mesen 2.1.1, no sound)
| Check | Result |
| --- | --- |
| Every dialogue page drawn by the engine, tiles compared | 1,615 of 1,615 match |
| Every translated cutscene line drawn by the engine, pixels compared | 286 of 286 match (21 case titles checked by eye) |
| Strings re-extracted from the ROM by id | 1,686 of 1,686 match |
| Changed bytes of the original outside known sites | none |
| Opening of all 21 cases (title, briefing, start of the mission) | no Japanese text, no hang, no stray write to the renderer's RAM |
| Save, reset, continue | works |
| Attract sequence, ending, staff roll | shown correctly; ending reached with a debug jump |

## Screens rechecked on 0.2.0 (2026-12-26)
All 21 case openings, headquarters, move lists, sparring start, attack menus (case 1, and all moves unlocked), the first two answer choices of case 2, Game Over,
save and Continue, ending and staff roll. No fault left. Cases were not replayed to the end on 0.2.0; the full playthrough below was on 0.1.0.

## Play-tested (2026-12-23, build 0.1.0, new game, normal controls, savestates between steps)
| Part | Seen |
| --- | --- |
| Case 1, Unit 1 | prologue, briefing, sortie, encounter, battle to the win (Radio > Surrender), epilogue; also defeat, Game Over and Continue |
| Case 2, Unit 2 | Unit 1 refusal, Moves screen, sortie, one enemy attack, negotiation with the correct answers, epilogue, start of case 3; also the first wrong answer and the restart after it |

No Japanese text and no UI fault found. A disabled enemy must be told to surrender by Radio; standing on top of it hides it and looks like a hang,
but the original has the same rule. Greyed-out menu entries answer with a hint.

## Screen gallery (2026-12-25)
`work/ui/screens_0.1.0` (local only, not in the repository): 285 labelled screenshots; its README says how each group was reached. No Japanese text except the lettering on the Ingram's shield, no layout fault.

## Not play-tested
- Cases 3 to 21 beyond their openings.
- Case 1 with Unit 2; the later wrong answers in case 2; the "Keep going / I'm done" choice.
- Backup and Assist (never offered so far). Combo, Counter, every single move, sparring and late-case Radio were seen on 2026-12-25 after a debug jump; no fault.
- The ending was not reached by winning the last case.
- Real hardware.

## Open wording questions
See `CHANGELOG.md`, "For the project owner".
