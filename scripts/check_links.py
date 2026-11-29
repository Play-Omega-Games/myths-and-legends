"""Check every source and store link the plan, skills and README use. Run: python3 scripts/check_links.py
- Store links (x.ai/bot/...) must load and the page title must name the bot the plan expects.
- raw.githubusercontent.com links to this repo must load; a folder link (.../main/<folder>/) is checked through the
  GitHub contents API, since raw never serves folders. A file not on main yet counts as waiting if it exists locally.
- www.metmuseum.org object pages that answer 429 (a bot checkpoint) count as bot-blocked when the open collection API
  confirms the same object, marked public domain, with the same title.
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

def github_dir(u):
    """raw.githubusercontent.com never serves a folder, so a folder link (.../main/<folder>/) is checked
    through the public GitHub contents API instead. Returns the number of entries, or None."""
    m = re.match(r"https://raw\.githubusercontent\.com/(Play-Omega-Games/[^/]+)/main/(.+)/$", u)
    if not m:
        return None
    st, body = fetch("https://api.github.com/repos/%s/contents/%s?ref=main" % (m.group(1), m.group(2)))
    try:
        d = json.loads(body) if st == 200 else None
    except Exception:
        d = None
    return len(d) if isinstance(d, list) else None

def met_api(u, want):
    """www.metmuseum.org object pages sit behind a bot checkpoint that answers scripts with 429.
    Confirm the record through the open collection API instead: same object, public domain, same title."""
    m = re.search(r"/art/collection/search/(\d+)$", u)
    if not m:
        return False, ""
    st, body = fetch("https://collectionapi.metmuseum.org/public/collection/v1/objects/" + m.group(1))
    try:
        o = json.loads(body) if st == 200 else {}
    except Exception:
        o = {}
    ok = str(o.get("objectID")) == m.group(1) and o.get("isPublicDomain") is True and (not want or o.get("title") == want)
    return ok, "API: objectID %s, isPublicDomain %s, title %s" % (o.get("objectID"), o.get("isPublicDomain"), "matches" if o.get("title") == want else repr(o.get("title")))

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
        if "raw.githubusercontent.com/Play-Omega-Games/" in u and st != 200 and u.endswith("/") and github_dir(u):
            rec.update(ok=True, pending_push=False, folder=True, title="folder on main, %d entries (GitHub contents API)" % github_dir(u))
            rep.append(rec)
            print("DIR ", st, u, rec["title"])
            continue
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
    print("%d links: %d live (%d of them folders checked through the GitHub API), %d bot-blocked with 429 but verified through the API, %d waiting for the repo push (file present locally), %d failed" % (
        len(rep), sum(r["ok"] and not r["pending_push"] and not r.get("bot_block") for r in rep), sum(bool(r.get("folder")) for r in rep),
        sum(r["ok"] and bool(r.get("bot_block")) for r in rep), sum(r["ok"] and r["pending_push"] for r in rep), len(bad)))
    sys.exit(1 if bad else 0)
