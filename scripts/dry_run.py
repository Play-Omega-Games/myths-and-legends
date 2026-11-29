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
    # the round 1 test family: typed "ages 7 to 9" (one child, mapped to the younger band), taking turns, skip,
    # setup finished Sat Nov 28 at 11:43 PM ET, after story time, on a day that isn't one of the chosen days
    "setup-late": dict(band="7to8", order="turns", days="mon_wed_fri", sitting=1, hardest="skip", start="2026-11-28", time="7:30 PM", setup_late="11:43 PM"),
    # taking turns, skip: the last Norse story ends on a skipped high part; the story-end and compare questions are still asked
    "turns-skip-end": dict(band="9to10", order="turns", days="tue_thu", sitting=1, hardest="skip", start="2026-12-01", time="7:30 PM", position="norse-16-2"),
}[scen]
seq = plan["orders"][SCEN["order"]]
prof = dict(SCEN, tz="America/New_York", position=seq.index(SCEN["position"]) if "position" in SCEN else 0, read=[], skipped=[],
            stories_finished=[], standards={}, streak=0, best_streak=0, last_delivered=None, paused=False)
prof.pop("time", None); prof.pop("setup_late", None)
# a family starting mid-plan has already read everything before the position (dated before the dry run; no streak)
for pid in seq[:prof["position"]]:
    prof["read"].append({"id": pid, "date": "earlier", "minutes": P[pid]["minutes"]})
    if P[pid]["story_ends"]:
        prof["stories_finished"].append({"story": P[pid]["story"], "path": P[pid]["path"], "date": "earlier"})
# Tell it back: in the bot's own words, varied night to night; these are the skill's examples plus one variant each
TELL = {"7to8": ["Tell it back: what happened first, next and last?", "Tell it back: how did it start, and how did it end?"],
        "9to10": ["Tell it back, then: who would you want on your side, and why?", "Tell it back, then: who was the cleverest in this part, and why?"],
        "11to12": ["Tell it back in three sentences or less.", "Tell it back in two sentences: the problem, then what happened."],
        "mix": ["Tell it back, youngest first: what happened? Then the older ones: what did they leave out?",
                "Tell it back, youngest first: who was in it? Then the older ones: what did they leave out?"]}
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

def story_end(p, codes):
    """Story-end question, plus the compare question for ages 9 and up and mix when a story from the book met second ends."""
    say("[msg] " + END[prof["band"]]); codes.append(CODE[prof["band"]])
    if prof["band"] != "7to8" and p["path"] == plan["meta"]["compare_book"][prof["order"]]:
        other = [x for x in prof["stories_finished"] if x["path"] != p["path"]]
        if other:
            say("[msg] Compare it with %s: how are they alike, and how are they different? Think about quests, tricks, monsters or good against evil." % other[-1]["story"])
            codes.append("RL.4.9")

def add_codes(codes):
    for c in codes:
        prof["standards"][c] = prof["standards"].get(c, 0) + 1

def skip_message(ps):
    if len(ps) == 1:
        p = ps[0]
        return "Tonight's planned part, %s part %d of %d, is one your settings skip. Here's what happens: %s" % (p["story"], p["part"], p["parts"], p["content"]["skip_summary"])
    if len({p["story"] for p in ps}) == 1:
        nums = [str(p["part"]) for p in ps]
        name = "%s parts %s and %s of %d" % (ps[0]["story"], ", ".join(nums[:-1]), nums[-1], ps[0]["parts"])
    else:
        names = ["%s part %d" % (p["story"], p["part"]) for p in ps]
        name = ", ".join(names[:-1]) + " and " + names[-1]
    return "Tonight's planned parts, %s, are ones your settings skip. Here's what happens: %s" % (name, " ".join(p["content"]["skip_summary"] for p in ps))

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
    tell = TELL[prof["band"]]
    say("[msg] " + tell[len(prof["read"]) % len(tell)])
    codes = []
    if p["story_ends"]:
        story_end(p, codes)
    prof["read"].append({"id": p["id"], "date": date, "minutes": p["minutes"]})
    finish_story(p, date)
    add_codes(codes)

def next_day(d):
    d += datetime.timedelta(days=1)
    while d.weekday() not in DAYS[prof["days"]]:
        d += datetime.timedelta(days=1)
    return d

d = datetime.date.fromisoformat(prof["start"]); fired = 0
while fired < 3:
    late = fired == 0 and SCEN.get("setup_late")
    if d.weekday() in DAYS[prof["days"]] or late:
        fired += 1; day_n += 1; ds = d.isoformat()
        say("=" * 70)
        if late:
            say("SETUP FINISHED %s (%s) %s ET, after story time (%s): the first story is sent now (day 1, though %s isn't a chosen day)" % (ds, d.strftime("%A"), SCEN["setup_late"], SCEN["time"], d.strftime("%A")))
        else:
            say("ROUTINE FIRES %s (%s) %s ET (day %d)" % (ds, d.strftime("%A"), SCEN["time"], day_n))
        say("=" * 70)
        sent = 0
        while sent < prof["sitting"]:
            p = next_part()
            if p is None:
                say("[msg] You've read every story in the library!"); break
            if prof["hardest"] == "skip" and p["content"]["severity"] == "high":
                run = []
                while p is not None and p["content"]["severity"] == "high":
                    prof["skipped"].append({"id": p["id"], "date": ds}); run.append(p)
                    if p["story_ends"]:
                        break
                    p = next_part()
                say("[msg] " + skip_message(run))
                last = run[-1]
                if last["story_ends"]:
                    codes = []
                    finish_story(last, ds)
                    prof["stories_finished"][-1]["skipped_end"] = True
                    say("[note] the story ended on a skipped part, so its story-end question still comes:")
                    # story_end looks at stories finished before this one
                    sf = prof["stories_finished"].pop(); story_end(last, codes); prof["stories_finished"].append(sf)
                    add_codes(codes)
                continue
            deliver(p, ds, sent == 0); sent += 1
        prof["streak"] += 1; prof["best_streak"] = max(prof["best_streak"], prof["streak"]); prof["last_delivered"] = ds
        say("[msg] Parts so far: %d of 83 · Stories finished: %d of 31 · Streak: %d story day%s" % (
            len(prof["read"]), len(prof["stories_finished"]), prof["streak"], "" if prof["streak"] == 1 else "s"))
        say("[buttons] We read it | Skip today"); say("[owner taps] We read it")
        done = {x["id"] for x in prof["read"]} | {x["id"] for x in prof["skipped"]}
        fits = [P[i] for i in seq[prof["position"]:] if i not in done and not (prof["hardest"] == "skip" and P[i]["content"]["severity"] == "high")]
        nxt = fits[0] if fits else None
        rest = [P[i] for i in seq[prof["position"]:] if i not in done]
        if nxt:
            say("[msg] Wonderful reading! Next time: %s." % nxt["story"])
        elif rest:
            say("[msg] Wonderful reading! Next time: how %s ends, in one line (your settings skip that part)." % rest[0]["story"])
        elif sent:
            say("[msg] Wonderful reading! That was the last part in the library.")
        if late:
            say("[msg] Your next story comes %s at %s." % (next_day(d).strftime("%A"), SCEN["time"]))
        finished = 1 if prof["stories_finished"] and all(x["date"] != "earlier" for x in prof["stories_finished"]) else 0  # the first story ever finished is a milestone
        say("[check] Next shelf: %s" % ("not mentioned (never before the 3rd story day%s)" % (", though the first story is finished" if finished else "") if day_n < 3
              else ("mentioned now: the first story finished was reached earlier, so it comes on the 3rd story day" if finished else "not mentioned (no milestone yet)")))
        say()
        done = {x["id"] for x in prof["read"]} | {x["id"] for x in prof["skipped"]}
        if all(i in done for i in seq):
            say("[check] every part is read or skipped: no more story days"); break
    d += datetime.timedelta(days=1)
(out_dir / ("routine-3-days-%s.txt" % scen)).write_text("\n".join(out) + "\n", encoding="utf-8")
(out_dir / ("library-card-state-%s.json" % scen)).write_text(json.dumps(prof, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(scen, "read", [x["id"] for x in prof["read"] if x["date"] != "earlier"], "skipped", [x["id"] for x in prof["skipped"]], "finished", [x["story"] for x in prof["stories_finished"] if x["date"] != "earlier"], prof["standards"])
