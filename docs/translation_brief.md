# Translation brief (Japanese -> English) - Kidou Keisatsu Patlabor (SFC, 1994)

Read `BASE_RULES.md` (project root) first; it is binding. This brief adds the game-specific parts.

## The game
A tactical game based on Mobile Police Patlabor. The player commands Division 2 of Special Vehicles
Section 2 through 21 "case files". In most cases the player picks Ingram Unit 1 (pilot Noa, commander Asuma,
carrier Hiromi) or Unit 2 (pilot Ohta, commander Kumagami, carrier Shinshi), so many scenes exist twice with
different speakers. Tone: workplace comedy with police procedure; later cases carry a serious plot about a
researcher, Sawami, and the "Gustav Project".

## Source files (local only, never commit)
- `work/source/scenes/mNN.txt`: one case file per file, rows in **script order** (not always play order:
  branches for Unit 1 / Unit 2 and for choices sit one after another).
  Row format: `fXX <id>  <Japanese>`. `fXX` is the portrait id = the speaker. `(repeat)` rows show a string
  used again by another speaker or branch; they tell you who else says the line. Translate each id once.
- `work/source/scenes/cutscenes.txt`: scenes between cases, case titles and the opening narration (`cAF_nnnn`).
- `work/glossary/glossary.json`: names and terms. Use these spellings exactly. If a name or term is missing,
  do not invent a spelling silently: pick the most likely reading, use it consistently, and list it in your report.

## Portrait ids (speaker)
| id | speaker | id | speaker |
| --- | --- | --- | --- |
| f00 | Gotoh (briefing room) | f12 | Gotoh (in the field) |
| f02 | Noa (briefing) | f14 | Noa |
| f04 | Ohta (briefing) | f16 | Ohta |
| f06 | Asuma (briefing) | f18 | Asuma |
| f08 | Kumagami (briefing) | f1A | Kumagami |
| f0A | Hiromi (briefing) | f1E | Shinshi |
| f0C | Shinshi (briefing) | f1C | Hiromi |
| f0E | Sakaki (chief mechanic) | f10 | Shige (mechanic) |
| f20 and up | guest characters of that case | fFF | no portrait: narration, or a `Name:` label inside the text |

Lines from f16/f14 that hold two short alternatives separated by `\n` are **player choices** (see below).

## Voices
- Noa: cheerful, earnest, casual. Asuma: sharp, sarcastic, bossy with Noa. Ohta: loud, hot-headed, gruff,
  formal-military toward superiors ("sir"). Kumagami: calm, precise, polite; calls Ohta by name without honorific.
  Shinshi: mild, fretful, polite. Hiromi: gentle and soft-spoken. Gotoh: laid-back, dry, never raises his voice.
  Sakaki: gruff old craftsman. Shige: breezy.
- Honorifics are dropped; show the relationship through register. 隊長 = "Captain", 巡査部長 = "Sergeant",
  太田巡査 = "Officer Ohta". Characters address each other as in the source (Noa, Asuma by given name;
  Ohta, Shinshi, Kumagami, Izumi-san -> "Izumi", Shinohara by surname).
- Dialect and broken speech carry over as dialect and broken speech of the same strength. Insults and crude
  lines keep their full force.

## Output format
Write one UTF-8 text file, one row per string id, in the order the ids first appear:

    83_0079|English text

- Use the id exactly as shown in the scene file (`83_0079`, `84_0123`, `cAF_0042`).
- Plain ASCII only: straight quotes `'` `"`, three dots `...`, `-` for dashes. No accented letters.
- **Line wrapping is automatic.** The Japanese `\n` inside ordinary speech is only layout: drop it and write
  the sentence normally. Keep a literal `\n` (backslash, n) only where the break has meaning:
  - between the alternatives of a player choice (keep the same number and order; each must fit one 288 px line, the build checks this);
  - after a speaker label (`監督:\n...` -> `Foreman:\n...`);
  - between two speakers sharing one string;
  - between the lines of a list or a sign.
- `{FD}` is a page break (the player presses a button). Keep every `{FD}` at the matching point of the sentence.
- `{FE}` is a blank cell. After `!` or `?` it is just a space: write a normal space. Do not keep `{FE}` in
  dialogue. Leading `{FE}`/`{F8}` padding in case titles is centring: drop it (titles are centred by the build).
- A hyphen at the end of a Japanese line before `\n` (`見つかって-\n`) only marks a continued line: drop it.
- Cutscene rows look like `{F7:03}沢弥\n{F7:01}text`. Keep `{F7:xx}` codes and the `\n` after the name:
  `{F7:03}Sawami\n{F7:01}English text`. A cutscene row that starts with `{FE}` continues the previous
  speaker on a new page: start the English with `{FE}` too.
- An empty Japanese string stays empty (`83_0019|`).
- One row in, one row out. Never merge or split rows.

## Length
Write the full, natural line. Do not shorten in the draft. The build measures the rendered width and reports
overflows; shortening is a later step.

## Report
Write `work/translation/en/raw/<slice>.report.md` with:
- rows in slice / rows translated / rows examined against neighbours;
- every non-obvious decision (id + one line): inferred referents, ties you broke, kept ambiguities,
  lines where you kept the source's omission, glossary gaps and the spelling you chose;
- rows you could not verify (leave your best draft and flag them).

## Reference
`work/translation/en/raw/m01.txt` to `m04.txt` are finished drafts by the lead translator; read one of them next
to its scene file to match tone and conventions before you start.
