"""Keyword scan for the content review: prints every paragraph that has a flagged word, by part. Output: scan/flags-<path>.txt"""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parts import parts
from parse import BOOKS
ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS = r"kill|slay|slew|slain|dead|death|die[ds]?|dying|blood|murder|tortur|wound|devour|cut off|naked|drunk|poison|suicide|threw himself|drown|stab|entrails|sacrific|throat|corpse|skull|eat (him|her|them|men|people|you)|ate (him|her|them)|torn|tore (him|her)|strangl|hang|carried (her|him) off|seized her|kiss|bride|lover|beat (him|her)|whip|slave"
os = (ROOT / "scan"); os.mkdir(exist_ok=True)
for key in BOOKS:
    out, tot = [], 0
    for p in parts(key):
        hits = []
        for i, para in enumerate(p["paragraphs"]):
            f = sorted({m.group(0).lower().strip() for m in re.finditer(r"\b(" + WORDS + r")", para, re.I)})
            if f:
                hits.append((i, f, para))
        tot += len(hits)
        out.append("#### %s %d/%d (%d words, %d flagged paragraphs of %d)" % (p["story"], p["part"], p["parts"], p["words"], len(hits), len(p["paragraphs"])))
        for i, f, para in hits:
            out.append("[%d] {%s} %s" % (i, ",".join(f), " ".join(para.split())))
        out.append("")
    (os / ("flags-%s.txt" % key)).write_text("\n".join(out))
    print(key, "flagged paragraphs", tot)
