# Myths and Legends: sources and licenses

Checked Nov 26, 2026 (ET).

## Story text (public domain)

| Path | Book | Author | Year | Source | License |
|---|---|---|---|---|---|
| greek | Old Greek Stories | James Baldwin | 1895 | Project Gutenberg #11582, text from the Project Gutenberg mirror https://gutenberg.pglaf.org/1/1/5/8/11582/11582-0.txt | Public domain in the USA |
| norse | In the Days of Giants | Abbie Farwell Brown | 1902 | Project Gutenberg #44622, text from the Project Gutenberg mirror https://gutenberg.pglaf.org/4/4/6/2/44622/44622-0.txt | Public domain in the USA |

Both books were published in the United States before 1931, so they are in the public domain in the US. Project Gutenberg's own label for both is "Public domain in the USA." The plan uses the books' text only; it does not use the Project Gutenberg name or license header in the bot, and the build drops the Gutenberg header and footer. The plan links each part to the mirror text, because www.gutenberg.org answered 503 "Temporarily Down for Maintenance" during the Nov 26 link check. The books' illustrations are not used.

What the build changes: it drops illustration captions and italic underscores, and splits stories into parts at paragraph breaks. Every other character is the book's, including old spellings ("to-day", "quoth") and the books' double-hyphen dashes. tests/test_plan.py checks every paragraph word for word, in order, against the downloaded source, and that no words are dropped.

Not used:
- Each book's front matter, contents, preface and list of illustrations.
- Baldwin's spelling "AEgeus" and similar are kept as printed.

## Standards (licensed text, quoted)

Common Core State Standards for English Language Arts, Reading Standards for Literature: RL.2.2 (printed page 11), RL.3.2 and RL.5.2 (page 12), RL.4.9 (page 13), from the California Department of Education's official PDF, https://www.cde.ca.gov/be/st/ss/documents/finalelaccssstandards.pdf, checked word for word by scripts/check_standards.py (4 of 4 OK).
License: the Common Core State Standards public license allows copying and display of selected standards with this notice, which the plan carries in plans/standards.json and the Library Card shows: "© Copyright 2010. National Governors Association Center for Best Practices and Council of Chief State School Officers. All rights reserved." Worded "supports practice toward". Not accredited, and not a replacement for any state requirement.

## Written by Omega Games (CC0)

Grown-up notes, one-line heads-ups, skip summaries, tell-back and story-end questions, the parts split and the three reading orders.

## Content review method

1. scripts/scan.py lists every paragraph with a word worth a second look (killing, death, blood, drowning, poison, torture, slavery, weddings and kisses, and similar). 131 Greek and 146 Norse paragraphs were flagged (scan/flags-*.txt).
2. Then all 83 parts were read in full, line by line, start to finish (2026-11-26), looking especially for violence, abduction, cruelty, adult themes, and dated or hurtful words that a keyword scan would miss. Every part has a recorded verdict in curation/full-read.tsv: 56 confirmed, 12 with a corrected or fuller note, 15 raised. Old-fashioned lines that deserve a word now have a note: "hussies" in In the Giant's House, "All girls like secrets" in The Magic Apples, a king who says a girl is good for nothing in The Story of Atalanta, and Hela described as half black and half white. The full read also found that the last part of each book carried Project Gutenberg back matter (a transcriber's note and an "End of" line); it is now cut, and a test checks that no part contains it.
3. Each part got a level: none 6, low 27, medium 42, high 8 (before the full read: none 12, low 31, medium 33, high 7). As John approved on Nov 26, 2026, the 8 high parts carry a full grown-up note and a one-line summary for skipping, and the 42 medium parts carry a one-line heads-up instead of a full note. Notes and heads-ups were checked against the text. No part is left out.

The 8 high parts: The Story of Atalanta 4 of 5 (Meleager's death and his mother's), The Adventures of Theseus 3 of 7 (the Pine-bender), 6 of 7 (Procrustes), Kvasir's Blood 1 of 2 (murders by two dwarfs), The Giantess Who Would Not 2 of 2 (Gerd threatened until she agrees to marry), Balder and the Mistletoe 2 and 3 of 3 (Balder's death, Nanna's death and the funeral fire), The Punishment of Loki 3 of 3 (Loki bound and tortured).

## Held back, and why

- Thomas Bulfinch, The Age of Fable (1855, public domain): a fuller Greek and Roman collection, but written for adults, with frequent adult themes (seductions, assaults told plainly) that would need too many skips for ages 7 to 12. Held.
- Andrew Lang, Tales of Troy and Greece (1907, public domain): the Trojan War and Odyssey for children, but long battle passages with graphic wounds; it needs its own review pass. Held for a later version.
- Any modern retelling (copyrighted): not used.
