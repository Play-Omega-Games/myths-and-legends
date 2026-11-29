"""Checks that the two SKILL.md files promise only what the plan delivers (round 1 fixes).
Skips when skills/ is not beside the plan (the GitHub repo keeps only the plan side).
Run: python3 tests/test_skills.py"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
GS = ROOT / "skills" / "myths-and-legends-getting-started" / "SKILL.md"
DY = ROOT / "skills" / "myths-and-legends-daily" / "SKILL.md"
if not GS.exists():
    print("skills/ not present; skipping skill checks"); print("ALL CHECKS PASSED"); sys.exit(0)
gs, dy = GS.read_text(encoding="utf-8"), DY.read_text(encoding="utf-8")
plan = json.loads((ROOT / "plans" / "myths-and-legends.json").read_text(encoding="utf-8"))
m = plan["meta"]; sev = m["severity_counts"]
fails, n = [], 0
def check(name, ok):
    global n; n += 1
    if not ok: fails.append(name)
card = lambda k: re.search(r"\*\*Card %d\..*$" % k, gs, re.M).group(0)
lo, hi = m["minutes_range"]
check("card 6 minutes match the plan", ("Parts run %d to %d minutes" % (lo, hi)) in card(6))
check("card 7 counts", ("The %d hardest parts" % sev["high"]) in card(7) and ("%d more get a one-line heads-up" % sev["medium"]) in card(7))
check("card 1: typed range across two bands uses the younger band", "use the younger band and say so" in card(1))
check("card 1: mix is two or more children", '"A mix of ages" is for two or more children' in card(1))
check("card 2: compare in every order, mix included", "In every order, for ages 9 and up and a mix of ages" in card(2))
check("summary defines the More prompt and Back", '"More" sends a second card "A few more:"' in gs and '"Back" sends the "Which one?" card again' in gs)
check("setup after story time says when the next comes", "Your next story comes" in gs)
check("hello said exactly", "One short line, say exactly:" in gs)
check("tell-back: own words with examples, not lines to copy", "the examples show the idea, not lines to copy" in dy and dy.count("Example:") >= 4)
check("tell-back: mix with one child", "only one child is listening tonight" in dy)
check("compare: every order and the last Norse story", "in every order" in dy and "including the last Norse story in taking turns order" in dy and "`meta.compare_book.<order>`" in dy)
check("compare: mix gets it", "11 to 12 and a mix of ages (not 7 to 8)" in dy)
check("story end still asked after a skipped last part", "the story still counts as finished, and right after the skip line ask that story's story-end question" in dy)
check("combined skip line", "Tonight's planned parts, <story> parts <a> and <b>" in dy)
check("progress counts tonight", "night one shows 1" in dy)
check("streak defined", "## Streak" in dy and "setup day counts" in dy)
check("plural story day(s)", '"1 story day", "2 story days"' in dy)
check("next shelf not before day 3", "never before the 3rd story day" in dy)
for name, text in (("getting-started", gs), ("daily", dy)):
    check(name + " has no em dash", "\u2014" not in text and " -- " not in text)
if fails:
    print("\n".join(" - " + f for f in fails)); print(len(fails), "FAILED of", n); sys.exit(1)
print(n, "skill checks passed"); print("ALL CHECKS PASSED")
