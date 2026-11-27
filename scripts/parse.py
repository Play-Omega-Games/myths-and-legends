"""Split the two source books into stories, sections and paragraphs, word for word.
- Old Greek Stories (James Baldwin, 1895), Project Gutenberg #11582
- In the Days of Giants (Abbie Farwell Brown, 1902), Project Gutenberg #44622
Only [Illustration] blocks, italic underscores and the Gutenberg back matter after the last story
(transcriber's notes and the "End of ... Project Gutenberg" line) are dropped; every other character is the book's."""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOKS = {
    "greek": dict(file="pg11582.txt", gutenberg=11582, title="Old Greek Stories", author="James Baldwin", year=1895,
                  stories=["JUPITER AND HIS MIGHTY COMPANY", "THE GOLDEN AGE", "THE STORY OF PROMETHEUS", "THE FLOOD", "THE STORY OF IO",
                           "THE WONDERFUL WEAVER", "THE LORD OF THE SILVER BOW", "ADMETUS AND ALCESTIS", "CADMUS AND EUROPA",
                           "THE QUEST OF MEDUSA'S HEAD", "THE STORY OF ATALANTA", "THE HORSE AND THE OLIVE", "THE ADVENTURES OF THESEUS",
                           "THE WONDERFUL ARTISAN", "THE CRUEL TRIBUTE"],
                  body_start="OLD GREEK STORIES."),
    "norse": dict(file="pg44622.txt", gutenberg=44622, title="In the Days of Giants", author="Abbie Farwell Brown", year=1902,
                  stories=["THE BEGINNING OF THINGS", "HOW ODIN LOST HIS EYE", "KVASIR'S BLOOD", "THE GIANT BUILDER", "THE MAGIC APPLES",
                           "SKADI'S CHOICE", "THE DWARF'S GIFTS", "LOKI'S CHILDREN", "THE QUEST OF THE HAMMER", "THE GIANTESS WHO WOULD NOT",
                           "THOR'S VISIT TO THE GIANTS", "THOR'S FISHING", "THOR'S DUEL", "IN THE GIANT'S HOUSE", "BALDER AND THE MISTLETOE",
                           "THE PUNISHMENT OF LOKI"],
                  body_start="IN THE DAYS OF GIANTS"),
}
SECTION = re.compile(r"^([IVX]+)\. (.+?)\.?$")

def load(key):
    t = (ROOT / "src" / BOOKS[key]["file"]).read_text(encoding="utf-8").replace("\r\n", "\n")
    a = t.index("*** START OF"); a = t.index("\n", a) + 1
    b = t.index("*** END OF")
    # the book ends before any transcriber's notes or the "End of ... Project Gutenberg" line
    back = [m.start() for m in re.finditer(r"^(Transcriber's Notes:|End of (the )?Project Gutenberg)", t[:b], re.M)]
    if back:
        b = min(back)
    return t[a:b]

def strip_illustrations(lines):
    out, skip = [], False
    for l in lines:
        s = l.strip()
        if s.startswith("[Illustration"):
            skip = not s.endswith("]")
            continue
        if skip:
            if s.endswith("]"):
                skip = False
            continue
        out.append(l)
    return out

def paragraphs(lines):
    paras, cur = [], []
    for l in lines:
        if l.strip():
            cur.append(l.rstrip())
        elif cur:
            paras.append("\n".join(cur)); cur = []
    if cur:
        paras.append("\n".join(cur))
    return [p.replace("_", "") for p in paras]

def parse(key):
    bk = BOOKS[key]
    lines = load(key).split("\n")
    # body starts at the last line equal to body_start (after the contents)
    starts = [i for i, l in enumerate(lines) if l.strip() == bk["body_start"]]
    lines = lines[starts[-1] + 1:]
    heads = []
    for i, l in enumerate(lines):
        s = l.strip().rstrip(".")
        if s in bk["stories"] and (not heads or heads[-1][1] != s):
            heads.append((i, s))
    assert [h[1] for h in heads] == bk["stories"], [h[1] for h in heads]
    stories = []
    for n, (i, title) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        body = strip_illustrations(lines[i + 1:end])
        sections, cur = [], {"heading": "", "lines": []}
        for k, l in enumerate(body):
            m = SECTION.match(l.strip())
            alone = (k == 0 or not body[k - 1].strip()) and (k + 1 == len(body) or not body[k + 1].strip())
            if m and alone and len(l.strip()) < 60:
                if cur["lines"] and any(x.strip() for x in cur["lines"]):
                    sections.append(cur)
                cur = {"heading": l.strip(), "lines": []}
            else:
                cur["lines"].append(l)
        sections.append(cur)
        stories.append({"title": title, "sections": [{"heading": s["heading"], "paragraphs": paragraphs(s["lines"])} for s in sections]})
    return stories

if __name__ == "__main__":
    for key in BOOKS:
        st = parse(key)
        for s in st:
            print(key, s["title"], [(x["heading"][:25], sum(len(p.split()) for p in x["paragraphs"])) for x in s["sections"]])
