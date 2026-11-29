"""Build plans/myths-and-legends.json and plans/standards.json.
Sources (public domain in the United States):
- Old Greek Stories, James Baldwin, 1895 (Project Gutenberg #11582)
- In the Days of Giants, Abbie Farwell Brown, 1902 (Project Gutenberg #44622)
Usage: python3 scripts/build.py [--fetch]
--fetch downloads both source texts from the Project Gutenberg mirrors first.
"""
import json, sys, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from parse import BOOKS
from parts import parts

BUILT = "2026-11-26"
WPM = 150  # read-aloud pace used for the minute estimates
MIRRORS = {
    "greek": ["https://gutenberg.pglaf.org/1/1/5/8/11582/11582-0.txt",
              "https://gutenberg.pglaf.org/cache/epub/11582/pg11582.txt",
              "https://www.gutenberg.org/cache/epub/11582/pg11582.txt"],
    "norse": ["https://gutenberg.pglaf.org/4/4/6/2/44622/44622-0.txt",
              "https://gutenberg.pglaf.org/cache/epub/44622/pg44622.txt",
              "https://www.gutenberg.org/cache/epub/44622/pg44622.txt"],
}
CCSS = "https://www.cde.ca.gov/be/st/ss/documents/finalelaccssstandards.pdf"
STANDARDS = [
    {"code": "RL.2.2", "framework": "CCSS-ELA", "grade": "2", "ages": "7 to 8", "printed_page": 11, "activity": "tellBack",
     "text": "Recount stories, including fables and folktales from diverse cultures, and determine their central message, lesson, or moral."},
    {"code": "RL.3.2", "framework": "CCSS-ELA", "grade": "3", "ages": "9 to 10", "printed_page": 12, "activity": "tellBack",
     "text": "Recount stories, including fables, folktales, and myths from diverse cultures; determine the central message, lesson, or moral and explain how it is conveyed through key details in the text."},
    {"code": "RL.5.2", "framework": "CCSS-ELA", "grade": "5", "ages": "11 to 12", "printed_page": 12, "activity": "theme",
     "text": "Determine a theme of a story, drama, or poem from details in the text, including how characters in a story or drama respond to challenges or how the speaker in a poem reflects upon a topic; summarize the text."},
    {"code": "RL.4.9", "framework": "CCSS-ELA", "grade": "4", "ages": "9 to 12 and a mix of ages, every order (when the compare question is asked)", "printed_page": 13, "activity": "compare",
     "text": "Compare and contrast the treatment of similar themes and topics (e.g., opposition of good and evil) and patterns of events (e.g., the quest) in stories, myths, and traditional literature from different cultures."},
]
ACTIVITIES = {
    "tellBack": "Tell it back: after each reading the child retells the part in their own words, then answers the lesson question when a story ends",
    "theme": "Ages 11 to 12: when a story ends, name what the story seems to say and find the details that show it, then sum the story up in two or three sentences",
    "compare": "Ages 9 and up and a mix of ages, every order: when a story from the book met second ends, compare it with the most recent story finished from the other book (a quest, a trick, a monster, good against evil)",
}
SMALL = {"a", "an", "and", "the", "of", "to", "in", "on", "at", "for"}

def fetch():
    for key, urls in MIRRORS.items():
        dest = ROOT / "src" / BOOKS[key]["file"]; last = None
        for u in urls:
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "OmegaHomeLibrary/1.0"})
                data = urllib.request.urlopen(req, timeout=60).read()
                if BOOKS[key]["title"].upper().encode() in data.upper():
                    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(data); print("fetched", u); break
            except Exception as e:
                last = e
        else:
            raise SystemExit("could not download %s: %s" % (key, last))

def title_case(s):
    out = []
    for i, w in enumerate(s.lower().split()):
        if i and w in SMALL:
            out.append(w)
        else:
            out.append(w[0].upper() + w[1:])
    return " ".join(out)

def load_content():
    c = {}
    for line in (ROOT / "curation" / "content.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        path, sn, pn, sev, text, skip = line.split("|")
        # high parts carry a full grown-up note; medium parts a one-line heads-up (approved by John, Nov 26, 2026)
        c[(path, int(sn), int(pn))] = {"severity": sev, "note": (text or None) if sev == "high" else None,
                                       "heads_up": (text or None) if sev == "medium" else None, "skip_summary": skip or None}
    return c

def build():
    content = load_content()
    used = set()
    plan_parts, paths = [], {}
    for key in ("greek", "norse"):
        bk = BOOKS[key]; ids = []
        for p in parts(key):
            k = (key, p["story_no"], p["part"]); used.add(k)
            c = content.get(k, {"severity": "none", "note": None, "heads_up": None, "skip_summary": None})
            pid = "%s-%02d-%d" % (key, p["story_no"], p["part"])
            plan_parts.append({
                "id": pid, "path": key, "book": bk["title"], "story_no": p["story_no"],
                "story": title_case(p["story"]), "story_caps": p["story"], "part": p["part"], "parts": p["parts"],
                "sections": p["sections"], "words": p["words"], "minutes": max(5, round(p["words"] / WPM)),
                "text": "\n\n".join(p["paragraphs"]),
                "story_ends": p["part"] == p["parts"],
                "content": c,
                "source": MIRRORS[key][0],
                "standards": ["RL.2.2", "RL.3.2", "RL.5.2"],
            })
            ids.append(pid)
        paths[key] = ids
    missing = set(content) - used
    assert not missing, missing
    # taking turns: a whole Greek story, then a whole Norse story, and so on
    by = {}
    for p in plan_parts:
        by.setdefault((p["path"], p["story_no"]), []).append(p["id"])
    g = [by[("greek", n)] for n in range(1, 16)]; n_ = [by[("norse", n)] for n in range(1, 17)]
    alt = []
    for i in range(max(len(g), len(n_))):
        if i < len(g): alt += g[i]
        if i < len(n_): alt += n_[i]
    paths["turns"] = alt
    orders = {"greek_first": paths["greek"] + paths["norse"], "norse_first": paths["norse"] + paths["greek"], "turns": alt}
    # compare question (RL.4.9): at the end of every story from the book met second in the order,
    # so it is reachable in every order. A story end in either book can carry it, depending on the order.
    compare_book = {"greek_first": "norse", "turns": "norse", "norse_first": "greek"}
    for p in plan_parts:
        if p["story_ends"]:
            p["standards"] = p["standards"] + ["RL.4.9"]
    counts = {}
    for p in plan_parts:
        counts[p["content"]["severity"]] = counts.get(p["content"]["severity"], 0) + 1
    plan = {
        "meta": {
            "name": "Myths and Legends", "series": "Omega Home Library: Story Shelf", "version": 1, "built": BUILT,
            "ages": "7 to 12", "pace_words_per_minute": WPM,
            "books": [{"path": k, "title": BOOKS[k]["title"], "author": BOOKS[k]["author"], "year": BOOKS[k]["year"],
                       "gutenberg": BOOKS[k]["gutenberg"], "source": MIRRORS[k][0],
                       "license": "Public domain in the USA (Project Gutenberg)", "stories": len(BOOKS[k]["stories"]),
                       "parts": len(paths[k])} for k in ("greek", "norse")],
            "paths": {"greek": "Greek myths: Old Greek Stories, in book order", "norse": "Norse myths: In the Days of Giants, in book order",
                      "turns": "Taking turns: a whole Greek story, then a whole Norse story"},
            "orders": {"greek_first": "All the Greek myths, then all the Norse myths", "norse_first": "All the Norse myths, then all the Greek myths", "turns": "Taking turns, a Greek story then a Norse story"},
            "length": "one part, about 5 to 10 minutes read aloud (parts aim for at most 1,500 words and split only at paragraph breaks; %d parts run a little over, the longest %s words)" % (
                sum(1 for p in plan_parts if p["words"] > 1500), format(max(p["words"] for p in plan_parts), ",")),
            "max_words": max(p["words"] for p in plan_parts),
            "minutes_range": [min(p["minutes"] for p in plan_parts), max(p["minutes"] for p in plan_parts)],
            "compare_book": compare_book,
            "severity_levels": {
                "none": "nothing flagged",
                "low": "a fight, a threat or a monster told in passing, with nobody badly hurt on the page",
                "medium": "a one-line heads-up for the grown-up first: a death, a killing, a cruel trick or a frightening punishment",
                "high": "a full grown-up note first, then the part waits for Read it; can be skipped with a one-line summary",
                "no": "never shown; left out of the plan (none in this plan)",
            },
            "severity_counts": counts, "excluded": [],
            "content_notes": "Omega Home Library skip-list pattern (approved by John Bianchi, Nov 26, 2026): a full grown-up note before every high part and a one-line heads-up before every medium part (John, Nov 26, 2026); high parts wait for Read it; families may skip high parts with a one-line summary; parts marked no never appear.",
            "review_method": "Every part was scanned for a list of violence, death and romance words, and then all 83 parts were read in full, line by line, with a recorded verdict for each in curation/full-read.tsv.",
            "standards_note": "Each reading supports practice toward the listed Common Core reading standards through the named activity. Not accredited, and not a replacement for any state requirement. Text is in plans/standards.json.",
            "activities": ACTIVITIES,
            "next_shelf": [
                {"name": "Great Books: Reading Paths", "shelf": "Scholar Shelf", "link": "https://x.ai/bot/k232Uq3GOPgOdh63JWIWp",
                 "why": "Guided reading paths through the great books, for older readers and grown-ups.",
                 "when": "around age 12, when your reader wants the full Iliad and Odyssey"},
                {"name": "Story of America", "shelf": "Story Shelf", "link": "https://x.ai/bot/xkJs5oOBYvS1yMpIlFvwa",
                 "why": "America's story read aloud at bedtime, for ages 6 to 12.",
                 "when": "any time, on the nights you don't read myths"},
            ],
            "note": "Story text is word for word from the two books, public domain in the United States. Illustration captions and italic marks are dropped; spelling, punctuation and paragraphs are the books'. Notes, summaries and questions are written by Omega Games.",
        },
        "paths": paths,
        "orders": orders,
        "parts": plan_parts,
    }
    std = {"meta": {"verified": BUILT, "wording": "supports practice toward", "activities": ACTIVITIES,
                    "note": "Code text copied word for word from the official document named in source. Not accredited, and not a replacement for any state requirement.",
                    "attribution": "\u00a9 Copyright 2010. National Governors Association Center for Best Practices and Council of Chief State School Officers. All rights reserved.",
                    "license": "Common Core State Standards public license (attribution required, quoted for reference)"},
           "standards": [dict(s, source=CCSS) for s in STANDARDS]}
    (ROOT / "plans").mkdir(exist_ok=True)
    (ROOT / "plans" / "myths-and-legends.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "plans" / "standards.json").write_text(json.dumps(std, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return plan

if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    p = build()
    print(len(p["parts"]), "parts;", {k: len(v) for k, v in p["paths"].items()}, ";", p["meta"]["severity_counts"])
