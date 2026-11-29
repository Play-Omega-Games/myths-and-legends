"""Group sections and paragraphs into read-aloud parts of about 10 minutes (aiming for at most 1,500 words, split only at paragraph breaks; a part can run a little over when a break falls late)."""
import math
from parse import parse, BOOKS
MAX = 1500

def words(ps):
    return sum(len(p.split()) for p in ps)

def split_even(paras, k):
    """Split paragraphs into k runs of near-equal words, at paragraph breaks."""
    total = words(paras); out, cur, acc = [], [], 0
    for p in paras:
        cur.append(p); acc += len(p.split())
        if len(out) < k - 1 and acc >= total * (len(out) + 1) / k:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out

def parts(key):
    res = []
    for sn, story in enumerate(parse(key), 1):
        units = []   # (headings, paragraphs)
        for sec in story["sections"]:
            w = words(sec["paragraphs"])
            if w > MAX:
                for i, chunk in enumerate(split_even(sec["paragraphs"], math.ceil(w / MAX))):
                    h = [sec["heading"]] if i == 0 and sec["heading"] else []
                    units.append((h, h + chunk))
            else:
                h = [sec["heading"]] if sec["heading"] else []
                units.append((h, h + sec["paragraphs"]))
        # merge neighbours while the total stays within MAX
        merged = []
        for h, ps in units:
            if merged and words(merged[-1][1]) + words(ps) <= MAX:
                merged[-1] = (merged[-1][0] + h, merged[-1][1] + ps)
            else:
                merged.append((list(h), list(ps)))
        for pn, (h, ps) in enumerate(merged, 1):
            res.append({"story_no": sn, "story": story["title"], "part": pn, "parts": len(merged), "sections": h, "paragraphs": ps, "words": words(ps)})
    return res

if __name__ == "__main__":
    for key in BOOKS:
        ps = parts(key)
        print(key, len(ps), "parts", "max", max(p["words"] for p in ps), "min", min(p["words"] for p in ps))
        for p in ps:
            print("  %2d %-32s %d/%d %4d %s" % (p["story_no"], p["story"][:32], p["part"], p["parts"], p["words"], " + ".join(x[:22] for x in p["sections"])))
