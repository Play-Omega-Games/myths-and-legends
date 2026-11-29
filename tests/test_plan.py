"""Checks for plans/myths-and-legends.json. Run from the bot or repo root: python3 tests/test_plan.py
Needs src/pg11582.txt and src/pg44622.txt (python3 scripts/build.py --fetch downloads them)."""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from parse import BOOKS, load
plan = json.load(open(ROOT / "plans" / "myths-and-legends.json", encoding="utf-8"))
std = json.load(open(ROOT / "plans" / "standards.json", encoding="utf-8"))
fails, n = [], 0

def check(name, ok, got=None):
    global n
    n += 1
    if not ok:
        fails.append("%s: %r" % (name, got))

def norm(s):
    return " ".join(s.replace("_", "").split())

P = plan["parts"]; byid = {p["id"]: p for p in P}
check("83 parts", len(P) == 83, len(P))
check("ids unique", len(byid) == len(P))
for key in ("greek", "norse"):
    src = norm(load(key))
    mine = [p for p in P if p["path"] == key]
    check(key + " path lists its parts in book order", plan["paths"][key] == [p["id"] for p in mine])
    check(key + " every story present", sorted({p["story_caps"] for p in mine}) == sorted(BOOKS[key]["stories"]))
    pos = 0
    for p in mine:
        for para in p["text"].split("\n\n"):
            t = norm(para)
            i = src.find(t, pos)
            check(p["id"] + " paragraph word for word, in order", i >= 0, t[:60])
            if i >= 0:
                pos = i + len(t)
        check(p["id"] + " at most about 1,500 words", p["words"] <= 1600, p["words"])
        check(p["id"] + " words counted", p["words"] == len(p["text"].split()), p["words"])
        check(p["id"] + " minutes", p["minutes"] == max(5, round(p["words"] / 150)), p["minutes"])
        check(p["id"] + " no illustration captions", "[Illustration" not in p["text"])
        check(p["id"] + " source is the Gutenberg mirror text", p["source"].startswith("https://gutenberg.pglaf.org/") and ("/%d/" % BOOKS[key]["gutenberg"]) in p["source"], p["source"])
    # nothing between the first and last story is lost: total words match the parsed stories
    from parse import parse
    total = sum(len(" ".join(x for s in parse(key)[i]["sections"] for x in ([s["heading"]] if s["heading"] else []) + s["paragraphs"]).split())
                for i in range(len(BOOKS[key]["stories"])))
    check(key + " no words dropped", total == sum(p["words"] for p in mine), (total, sum(p["words"] for p in mine)))
    for sn in range(1, len(BOOKS[key]["stories"]) + 1):
        sp = [p for p in mine if p["story_no"] == sn]
        check("%s story %d parts numbered" % (key, sn), [p["part"] for p in sp] == list(range(1, len(sp) + 1)) and all(p["parts"] == len(sp) for p in sp))
        check("%s story %d ends once" % (key, sn), [p["story_ends"] for p in sp] == [False] * (len(sp) - 1) + [True])
turns = plan["paths"]["turns"]
check("taking turns has every part once", sorted(turns) == sorted(byid), len(turns))
for k, v in plan["orders"].items():
    check(k + " order has every part once", sorted(v) == sorted(byid) and len(v) == 83)
check("taking turns starts Greek", turns[0].startswith("greek-01"))
LEVELS = {"none", "low", "medium", "high"}
for p in P:
    c = p["content"]; i = p["id"]
    check(i + " severity", c["severity"] in LEVELS, c["severity"])
    if c["severity"] == "high":
        check(i + " full note before high", bool(c["note"]) and len(c["note"]) < 300, c["note"])
    else:
        check(i + " full note only for high", c["note"] is None, c["note"])
    if c["severity"] == "medium":
        h = c["heads_up"] or ""
        check(i + " one-line heads-up before medium", 0 < len(h) <= 120 and "\n" not in h and h.endswith((".", ".\"")), h)
    else:
        check(i + " heads-up only for medium", c["heads_up"] is None, c["heads_up"])
    if c["severity"] == "high":
        check(i + " skip summary", bool(c["skip_summary"]) and len(c["skip_summary"]) < 160, c["skip_summary"])
    else:
        check(i + " skip summary only for high", c["skip_summary"] is None)
    for s in (c["note"] or "", c["heads_up"] or "", c["skip_summary"] or ""):
        check(i + " no em dash in our words", "\u2014" not in s and "--" not in s, s)
    check(i + " standards known", set(p["standards"]) <= {s["code"] for s in std["standards"]}, p["standards"])
check("no part excluded silently", plan["meta"]["excluded"] == [])
# every part was read in full: curation/full-read.tsv lists each part once, and its "after" matches the plan
fr = [l.split("|") for l in (ROOT / "curation" / "full-read.tsv").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
check("full read lists every part once", sorted(r[0] for r in fr) == sorted(byid) and len(fr) == 83, len(fr))
for r in fr:
    check(r[0] + " full read verdict", len(r) == 5 and r[4] in ("confirmed", "note revised", "raised"), r)
    if r[0] in byid:
        check(r[0] + " full read matches the plan", byid[r[0]]["content"]["severity"] == r[3], (r[3], byid[r[0]]["content"]["severity"]))
for p in P:
    check(p["id"] + " no Gutenberg back matter", "Project Gutenberg" not in p["text"] and "Transcriber" not in p["text"])
# standards text against the official PDF text (standards-src/raw.txt from pdftotext -raw), when present
raw = ROOT / "standards-src" / "raw.txt"
if raw.exists():
    r = re.sub(r"[^a-z0-9]", "", raw.read_text(encoding="utf-8", errors="replace").lower())
    for s in std["standards"]:
        check(s["code"] + " text word for word in the official PDF", re.sub(r"[^a-z0-9]", "", s["text"].lower()) in r, s["code"])
check("standards wording", std["meta"]["wording"] == "supports practice toward")
check("not accredited line", "Not accredited" in std["meta"]["note"])
for nx in plan["meta"]["next_shelf"]:
    check(nx["name"] + " next shelf link", nx["link"] is None or nx["link"].startswith("https://x.ai/bot/"), nx["link"])
own = json.dumps(plan["meta"], ensure_ascii=False) + json.dumps(std, ensure_ascii=False)
check("no em dash in meta or standards", "\u2014" not in own)
# round 1: meta.length tells the truth, and the compare question (RL.4.9) is reachable in every order
m = plan["meta"]
check("meta.max_words is the true longest part", m["max_words"] == max(p["words"] for p in P))
check("meta.length names the longest part", format(m["max_words"], ",") in m["length"])
check("meta.minutes_range is true", m["minutes_range"] == [min(p["minutes"] for p in P), max(p["minutes"] for p in P)])
for order, seq in plan["orders"].items():
    second = m["compare_book"][order]; finished_other = []; asked = 0
    for pid in seq:
        q = byid[pid]
        if q["story_ends"] and q["path"] != second:
            finished_other.append(q["story"])
        if q["story_ends"] and q["path"] == second:
            check(order + " " + pid + " compare has a story from the other book to compare with", bool(finished_other))
            check(order + " " + pid + " carries RL.4.9", "RL.4.9" in q["standards"])
            asked += 1
    check(order + " asks the compare question at every second-book story end", asked == (16 if second == "norse" else 15))
check("RL.4.9 only on story ends", all(("RL.4.9" in p["standards"]) == p["story_ends"] for p in P))
print("plan:", len(P), "parts,", plan["meta"]["severity_counts"])
if fails:
    print("\n".join(" - " + f for f in fails)); print(len(fails), "FAILED of", n); sys.exit(1)
print(n, "checks passed"); print("ALL CHECKS PASSED")
