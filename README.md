# Myths and Legends

Story plan for the ⚡ Myths and Legends Grok Bot template by Omega Games, part of the Omega Home Library (Story Shelf, ages 7 to 12). A grown-up reads the great myths aloud, a few times a week, about 10 minutes at a sitting, word for word from two public domain books:

- Old Greek Stories, James Baldwin, 1895 (Project Gutenberg #11582): 15 stories, 41 parts
- In the Days of Giants, Abbie Farwell Brown, 1902 (Project Gutenberg #44622): 16 Norse stories, 42 parts

After each part the child tells it back, and when a story ends there is a question about what it teaches.

## Quick start

```
python3 scripts/build.py --fetch
python3 tests/test_plan.py
python3 tests/test_skills.py   # needs the skills/ folder beside the plan; skips without it
python3 scripts/check_links.py
python3 scripts/check_standards.py
```

A bot loads `plans/myths-and-legends.json` and `plans/standards.json` from `https://raw.githubusercontent.com/Play-Omega-Games/myths-and-legends/main/plans/`. If that fails, it downloads `scripts/parse.py`, `scripts/parts.py`, `scripts/build.py` and `curation/content.tsv` and rebuilds both from the public sources.

## Plan format

`meta`, `paths`, `orders` and `parts`.

- `parts` (83): `id` (path, story number, part number), `path` (greek or norse), `book`, `story_no`, `story`, `part`, `parts`, `sections` (the book's own section headings in this part), `words`, `minutes` (words at 150 a minute, at least 5), `text`, `story_ends`, `content`, `source` and `standards`.
- Parts aim for at most 1,500 words and are split only at paragraph breaks, keeping the book's section headings in place. Two parts run a little over (the longest is 1,574 words, about 10 minutes); `meta.max_words` and `meta.minutes_range` give the true figures.
- `meta.compare_book` names, for each order, the book whose story endings get the compare question (RL.4.9): Norse for Greek first and taking turns, Greek for Norse first. Every story end carries the RL.4.9 tag; it counts only when the question is asked.
- `content`: `severity` (none, low, medium, high), `note` (a full note for grown-ups, shown before high parts), `heads_up` (one line for grown-ups, shown before medium parts) and, for high parts, `skip_summary`. No part is left out.
- `orders`: `greek_first`, `norse_first` and `turns` (a whole Greek story, then a whole Norse story).
- `standards`: Common Core reading codes the tell-back and story-end questions support practice toward. Text and the required copyright notice are in `plans/standards.json`. Not accredited, and not a replacement for any state requirement.
- `meta.next_shelf`: bots suggested for later. A `link` of null means that bot isn't published yet, and the bot leaves it off the card.

Story text is copied word for word. The build drops only illustration captions and italic underscores; spelling, punctuation and paragraphs are the books'.

## Files

- `plans/`: the plan and `standards.json`.
- `curation/content.tsv`: the content review: severity, the high-part note or medium-part heads-up, and skip summary for each part that needs one.
- `scripts/parse.py` splits each book into stories, sections and paragraphs. `scripts/parts.py` groups them into read-aloud parts. `scripts/scan.py` lists paragraphs with words worth a second look, for review. `scripts/build.py --fetch` downloads the sources into `./src` and rebuilds `plans/` (standard library only).
- `scripts/check_links.py` checks every link in the plan, skills and README. `scripts/check_standards.py` downloads the official standards PDF and checks every code's text word for word (needs `pdftotext`).
- `scripts/dry_run.py` prints three story days for a sample setup, following the daily skill's rules.
- `tests/test_plan.py`: offline checks: every paragraph word for word and in order against the source, no words dropped, part sizes, notes, summaries and standards.
- `MANIFEST.txt`: every file with its size and SHA-256.

## License

The plan and the curation text are CC0 1.0. Code is MIT. The quoted standards text keeps its own license and notice. See `LICENSE`.

Questions or ideas? Contact Omega Games at john@playomega.games.
