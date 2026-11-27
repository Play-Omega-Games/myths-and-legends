"""Reference dry run of the myths-and-legends-daily skill: three story days, following the skill's rules
deterministically so the output can be checked. Usage: python3 scripts/dry_run.py <plan_dir> <out_dir> <scenario>"""
import json, sys, pathlib, datetime
plan_dir, out_dir, scen = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
plan = json.loads((plan_dir / "myths-and-legends.json").read_text(encoding="utf-8"))
P = {p["id"]: p for p in plan["parts"]}
BOOK = {"greek": "Old Greek Stories", "norse": "In the Days of Giants"}
DAYS = {"tue_thu": {1, 3}, "mon_wed_fri": {0, 2, 4}, "weekdays": {0, 1, 2, 3, 4}, "weekends": {5, 6}}
SCEN = {
    "usual": dict(band="9to10", order="greek_first", days="tue_thu", sitting=1, hardest="read_after_note", start="2026-11-30", time="7:30 PM"),
    "notes-high-read": dict(band="7to8", order="greek_first", days="mon_wed_fri", sitting=1, hardest="read_after_note", start="2026-11-30", time="5:30 PM", position="greek-11-3"),
    "older-skip": dict(band="11to12", order="norse_first", days="weekends", sitting=1, hardest="skip", start="2026-11-28", time="7:30 PM", position="norse-15-2"),
    "turns-mix-two": dict(band="mix", order="turns", days="mon_wed_fri", sitting=2, hardest="read_after_note", start="2026-11-30", time="3:30 PM", position="norse-01-1"),
}[scen]
seq = plan["orders"][SCEN["order"]]
prof = dict(SCEN, tz="America/New_York", position=seq.index(SCEN["position"]) if "position" in SCEN else 0, read=[], skipped=[],
            stories_finished=[], standards={}, streak=0, best_streak=0, last_delivered=None, paused=False)
prof.pop("time", None)
TELL = {"7to8": "Tell it back: what happened first, next and last?",
        "9to10": "Tell it back in your own words. Who would you want on your side, and why?",
        "11to12": "Tell it back in three sentences or less.",
        "mix": "Youngest first: what happened? Then the older ones: what did they leave out?"}
END = {"7to8": "What lesson do you think this story teaches?",
       "9to10": "What lesson or message does this story have? Which part of the story shows it?",
       "mix": "What lesson or message does this story have? Which part of the story shows it?",
       "11to12": "What does this story seem to say about people? Find one detail that shows it, then sum up the whole story in two or three sentences."}
CODE = {"7to8": "RL.2.2", "9to10": "RL.3.2", "mix": "RL.3.2", "11to12": "RL.5.2"}
out = []
def say(s=""): out.append(s)
day_n = 0

def next_part():
    done = {x["id"] for x in prof["read"]} | {x["id"] for x in prof["skipped"]}
    while prof["position"] < len(seq) and seq[prof["position"]] in done:
        prof["position"] += 1
    return P[seq[prof["position"]]] if prof["position"] < len(seq) else None

def finish_story(p, date):
    if p["story_ends"]:
        prof["stories_finished"].append({"story": p["story"], "path": p["path"], "date": date})

def deliver(p, date, first):
    if p["part"] == 1:
        say("[msg] A new story from %s: %s." % (BOOK[p["path"]], p["story"]))
    head = "⚡ Myths and Legends, day %d: " % day_n if first else "⚡ And the next part: "
    pp = "" if p["parts"] == 1 else ", part %d of %d" % (p["part"], p["parts"])
    say("[msg] %s%s%s (about %d minutes)" % (head, p["story"], pp, p["minutes"]))
    sev = p["content"]["severity"]
    if sev == "medium":
        say("[msg] Heads-up for the grown-up: " + p["content"]["heads_up"])
    if sev == "high":
        say("[msg] For the grown-up, before you read: " + p["content"]["note"])
    if sev == "high":
        say("[buttons] Read it | Skip today"); say("[owner taps] Read it")
    chunk = []
    for para in p["text"].split("\n\n"):
        chunk.append(para)
        if sum(len(x) for x in chunk) > 3000:
            say("[msg]\n" + "\n\n".join(chunk)); chunk = []
    if chunk:
        say("[msg]\n" + "\n\n".join(chunk))
    say("[msg] " + TELL[prof["band"]])
    codes = []
    if p["story_ends"]:
        say("[msg] " + END[prof["band"]]); codes.append(CODE[prof["band"]])
        if prof["order"] == "turns" and prof["band"] != "7to8" and p["path"] == "norse":
            pos = plan["orders"]["turns"].index(p["id"])
            prev = [P[i] for i in plan["orders"]["turns"][:pos] if P[i]["path"] == "greek"]
            if prev:
                say("[msg] Compare it with %s: how are they alike, and how are they different? Think about quests, tricks, monsters or good against evil." % prev[-1]["story"])
                codes.append("RL.4.9")
    prof["read"].append({"id": p["id"], "date": date, "minutes": p["minutes"]})
    finish_story(p, date)
    for c in codes:
        prof["standards"][c] = prof["standards"].get(c, 0) + 1

d = datetime.date.fromisoformat(prof["start"]); fired = 0
while fired < 3:
    if d.weekday() in DAYS[prof["days"]]:
        fired += 1; day_n += 1; ds = d.isoformat()
        say("=" * 70); say("ROUTINE FIRES %s (%s) %s ET (day %d)" % (ds, d.strftime("%A"), SCEN["time"], day_n)); say("=" * 70)
        sent = 0
        while sent < prof["sitting"]:
            p = next_part()
            if p is None:
                say("[msg] You've read every story in the library!"); break
            if prof["hardest"] == "skip" and p["content"]["severity"] == "high":
                prof["skipped"].append({"id": p["id"], "date": ds}); finish_story(p, ds)
                say("[msg] Tonight's planned part, %s part %d of %d, is one your settings skip. Here's what happens: %s" % (p["story"], p["part"], p["parts"], p["content"]["skip_summary"]))
                continue
            deliver(p, ds, sent == 0); sent += 1
        prof["streak"] += 1; prof["best_streak"] = max(prof["best_streak"], prof["streak"]); prof["last_delivered"] = ds
        say("[msg] Parts so far: %d of 83 · Stories finished: %d of 31 · Streak: %d story day%s" % (
            len(prof["read"]), len(prof["stories_finished"]), prof["streak"], "" if prof["streak"] == 1 else "s"))
        say("[buttons] We read it | Skip today"); say("[owner taps] We read it")
        nxt = next_part()
        say("[msg] Wonderful reading! Next time: %s." % (nxt["story"] if nxt else "the end of the library"))
        say()
    d += datetime.timedelta(days=1)
(out_dir / ("routine-3-days-%s.txt" % scen)).write_text("\n".join(out) + "\n", encoding="utf-8")
(out_dir / ("library-card-state-%s.json" % scen)).write_text(json.dumps(prof, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(scen, "read", [x["id"] for x in prof["read"]], "skipped", [x["id"] for x in prof["skipped"]], "finished", [x["story"] for x in prof["stories_finished"]], prof["standards"])
