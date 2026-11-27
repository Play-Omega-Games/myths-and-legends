"""Check every source and store link the plan, skills and README use. Run: python3 scripts/check_links.py
- Store links (x.ai/bot/...) must load and the page title must name the bot the plan expects.
- raw.githubusercontent.com links to this repo can't load until the repo is pushed; until then the
  matching file must exist in the local repo (repo/ beside this folder, or this folder itself).
Writes data/link-report.json."""
import json, re, sys, pathlib, urllib.request, datetime, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (OmegaHomeLibrary link check)"}

def sources():
    files = list((ROOT / "plans").glob("*.json")) + list((ROOT / "skills").rglob("*.md")) + [ROOT / "README.md", ROOT / "SOURCES.md"]
    return [p for p in files if p.exists()]

def urls():
    found = set()
    for p in sources():
        found |= set(re.findall(r"https?://[^\s\"'<>)\]`]+", p.read_text()))
    return sorted(u.rstrip(".,;:") for u in found)

def expected_names():
    names = {}
    for p in (ROOT / "plans").glob("*.json"):
        try:
            d = json.loads(p.read_text())
        except Exception:
            continue
        for ns in (d.get("meta", {}) or {}).get("next_shelf", []) or []:
            if ns.get("link"):
                names[ns["link"]] = ns["name"]
    return names

def fetch(u):
    req = urllib.request.Request(u, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read(400000)
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return str(e)[:80], b""

def local_file(u):
    m = re.match(r"https://raw\.githubusercontent\.com/Play-Omega-Games/[^/]+/main/(.*)$", u)
    rel = m.group(1)
    for base in (ROOT / "repo", ROOT):
        p = base / rel
        if (rel.endswith("/") and p.is_dir()) or (not rel.endswith("/") and p.is_file()):
            return str(p.relative_to(ROOT))
    return None

if __name__ == "__main__":
    names = expected_names()
    rep = []
    for u in urls():
        st, body = fetch(u)
        rec = {"url": u, "status": st}
        if "raw.githubusercontent.com/Play-Omega-Games/" in u and st != 200:
            lf = local_file(u)
            rec.update(ok=bool(lf), pending_push=True, local=lf)
            tag = "PEND" if lf else "FAIL"
        else:
            ok = st == 200
            if ok and u in names:
                t = re.search(rb"<title>(.*?)</title>", body, re.S)
                title = html.unescape(t.group(1).decode("utf-8", "replace")) if t else ""
                rec["title"] = title
                ok = names[u].lower() in title.lower()
            rec.update(ok=ok, pending_push=False)
            tag = "OK  " if ok else "FAIL"
        rep.append(rec)
        print(tag, st, u, ("-> " + rec.get("local")) if rec.get("local") else "", rec.get("title", ""))
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "link-report.json").write_text(json.dumps({"checked": datetime.datetime.now().isoformat(timespec="minutes"), "results": rep}, indent=1, ensure_ascii=False) + "\n")
    bad = [r for r in rep if not r["ok"]]
    print("%d links: %d live, %d waiting for the repo push (file present locally), %d failed" % (
        len(rep), sum(r["ok"] and not r["pending_push"] for r in rep), sum(r["ok"] and r["pending_push"] for r in rep), len(bad)))
    sys.exit(1 if bad else 0)
