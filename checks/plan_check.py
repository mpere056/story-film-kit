"""Will this film hold people? Checks the SHOT PLAN, before anything is rendered. A second to run.

python checks/plan_check.py plan.csv

One row for each shot (starter/plan.csv is a small one to copy):
  shot      its name
  seconds   how long. Leave it empty to have it guessed from the words
  says      the exact words heard in this shot. Empty if nobody talks
  light     any name: day, night, sunset, kitchen... A new name = the picture really changes colour
  camera    low (looks up 7 degrees or more), eye, high (looks down 7 degrees or more)
  kind      to      somebody does something TO somebody, and we see both
            with    two or more people together, nobody doing anything to anybody
            do      one person busy with something
            one     one person facing us, being shown or talking
            thing   an object or a place
  happens   the new thing that happens. Empty = nothing new. Be strict: "she looks sad" is nothing new
  mark      any of: trouble (the storyteller's own trouble starts), want (we know what they want), bad (bad news), answer (something answers it), climax. Several: "bad answer"
            in a one-off story also: event (the one day that isn't like the others), seen (the hero sees the answer), win (the danger is over)
            An early "seen" (before 40%) counts as a clue. "win" also answers bad news

A film with no words at all (a song, a silent story): leave "says" empty everywhere. One row is then one beat of the story, not one cut, and the word checks are left out.
In a one-off, bad news may pile up for about 20 s in the tense half, as long as something new happens every 4 s: our best-liked one does it for 25.

FIX = go back to the script. LOOK = have a reason. It counts what you wrote down; it can't tell a good idea from a dull one.
The limits come from eleven successful story shorts (analyses/) and from films of ours that held their viewers. The numbers show what those films share, not what gets views,
and they can't tell you which film people will like: a film of ours that was turned down had fewer FIX than one that was liked. Use it to find holes, never to rank films.
"""
import csv
import sys

KINDS, CAMS, MARKS = {"to", "with", "do", "one", "thing"}, {"low", "eye", "high"}, {"trouble", "want", "bad", "answer", "climax", "event", "seen", "win"}


def load(path):
    rows = [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(open(path, encoding="utf-8-sig"))]
    t = 0.0
    for i, r in enumerate(rows, 2):
        for col, ok in (("kind", KINDS), ("camera", CAMS)):
            if r[col] not in ok:
                raise SystemExit(f"line {i} ({r['shot']}): {col} is '{r[col]}', it must be one of {', '.join(sorted(ok))}")
        r["marks"] = r.get("mark", "").split()
        if set(r["marks"]) - MARKS:
            raise SystemExit(f"line {i} ({r['shot']}): mark is '{r['mark']}', it must be from {', '.join(sorted(MARKS))}")
        r["n"] = len(r["says"].split())
        r["len"] = float(r["seconds"]) if r["seconds"] else max(.8, r["n"] / 3.0 + .25)
        r["at"], t = t, t + r["len"]
    return rows, t


def check(rows, end):
    N, out = len(rows), []
    pc = lambda f: 100 * sum(map(f, rows)) / N
    def say(level, what, value, want):
        out.append(("LOOK" if level == "FIX" and N < 12 and "%" in value else level, what, value, want))      # shares mean little in a film of a few shots
    def upto(v, good, bad, big=True):                               # big: more is better
        return "ok" if (v >= good if big else v <= good) else "LOOK" if (v >= bad if big else v <= bad) else "FIX"

    silent = not any(r["n"] for r in rows)
    if not silent:
        v = sum(r["n"] for r in rows) / end * 60
        say(upto(v, 125, 110), "words a minute", f"{v:.0f}", "125 or more")
    v = pc(lambda r: r["kind"] == "to")
    say(upto(v, 25, 18), "somebody does something to somebody", f"{v:.0f}% of shots", "25% or more, 35% is better (hits 22 to 49)")
    v = pc(lambda r: r["kind"] == "one")
    say(upto(v, 28, 38, False), "one person facing us", f"{v:.0f}% of shots", "28% or less")
    run = best = 0
    for r in rows:
        run = run + 1 if r["kind"] in ("one", "thing") else 0
        if run > best:
            best, where = run, r
    if best:
        say(upto(best, 3, 4, False), "shots in a row of one person or a thing", f"{best}" + (f", ending at {where['shot']} ({where['at']:.0f} s)" if best > 3 else ""), "3 or fewer")
    v = pc(lambda r: r["camera"] != "eye")
    say(upto(v, 28, 18), "low or high camera", f"{v:.0f}% of shots", "about 30% or more")
    v, need = len({r["light"] for r in rows}), 4 if end >= 60 else 3 if end >= 40 else 1
    one = any(m in r["marks"] for r in rows for m in ("seen", "win"))      # a one-off: its clock is a share of the film, not seconds
    say("LOOK" if one and 2 <= v < need else upto(v, need, need - 1), "different lights", f"{v}", f"{need} or more for {end:.0f} s" + (" (a one-off set in one place may use 2 if the shadow or weather changes)" if one else ""))
    starts = sum(1 for a, b in zip([None] + rows, rows) if a and b["n"] and (not a["says"] or a["says"][-1:] in ".!?\"'"))
    cuts = sum(1 for a, b in zip(rows, rows[1:]) if b["n"])
    v = 100 * starts / max(1, cuts)
    if not silent:
        say(upto(v, 65, 78, False), "cuts that land where a new line starts", f"{v:.0f}%", "65% or less (hits 25 to 55): cut inside lines too")
    gap, last, spot = 0.0, 0.0, rows[0]
    for r in rows + [dict(at=end, happens="end", shot="the end")]:
        if r["happens"]:
            if r["at"] - last > gap:
                gap, spot = r["at"] - last, (last, r["at"])
            last = r["at"]
    say(upto(gap, 4.5, 6, False), "longest wait for something new", f"{gap:.1f} s" + (f", {spot[0]:.0f} to {spot[1]:.0f} s" if gap > 4.5 else ""), "about 4 s")
    at = lambda m, after=0.0: next((r["at"] for r in rows if m in r["marks"] and r["at"] >= after), None)
    if one:
        v = at("trouble")
        say("FIX" if v is None else upto(100 * v / end, 26, 32, False), "the hero, and what they're laughed at for", "not marked: put trouble there" if v is None else f"{100 * v / end:.0f}% in", "by about 25% in (a one-off)")
    elif end >= 40:
        for m, good, bad, name in (("trouble", 15, 20, "the storyteller's own trouble starts"), ("want", 25, 33, "we know what they want")):
            v = at(m)
            say("FIX" if v is None else upto(v, good, bad, False), name, "not marked" if v is None else f"{v:.0f} s", f"by {good} s")
    for i, r in enumerate(rows):
        if "bad" in r["marks"]:
            ans = {"answer", "win"} if one else {"answer"}
            v = 0 if ans & set(r["marks"]) else next((q["at"] - r["at"] for q in rows[i + 1:] if ans & set(q["marks"])), None)
            good, most, want = (20, 30, "within about 20 s in a one-off, if something new keeps happening") if one and gap <= 6 else (7, 12, "within about 5 s, 12 at most")
            say("FIX" if v is None else upto(v, good, most, False), f"bad news at {r['at']:.0f} s is answered", "never" if v is None else f"after {v:.0f} s", want)
    c = at("climax")
    if c is not None:
        near = [r for r in rows if c - 4 <= r["at"] < c and not r["happens"]]
        say("ok" if len(near) < 2 else "LOOK", "shots with nothing new just before the climax", f"{len(near)}", "0 or 1")
    for m, lo, hi, name in (("event", 18, 47, "the day that isn't like the others starts"), ("seen", 49, 78, "the hero sees the answer"), ("win", 70, 88, "the winning starts")):      # one-offs only
        first = {"event": at("trouble") or 0, "seen": .4 * end}.get(m, 0)      # before that it's the rule being shown, or a clue
        v = at(m, first) if at(m, first) is not None else at(m)
        if v is not None:
            v = 100 * v / end
            say("ok" if lo <= v <= hi else "LOOK", name, f"{v:.0f}% in", f"{lo} to {hi}% in")
    lastthree = [r for r in rows if r["at"] + r["len"] > end - 5]
    does = [r["shot"] for r in lastthree if r["kind"] in ("to", "do") and r["happens"]]
    say("ok" if does else "FIX", "something is done in the last 5 seconds", ", ".join(does) or "no", "somebody does something big, then cut")
    v = lastthree[-1]["n"] or next((r["n"] for r in reversed(rows) if r["n"]), 0)
    if not silent:
        say(upto(v, 11, 15, False), "last words", f"{v} words", "11 or fewer")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rows, end = load(sys.argv[1])
    res = check(rows, end)
    print(f"{sys.argv[1]}: {len(rows)} shots, {end:.0f} s, {sum(r['n'] for r in rows)} words" + ("" if all(r["seconds"] for r in rows) else "  (some lengths guessed from the words)"))
    for level, what, value, want in sorted(res, key=lambda q: ("FIX", "LOOK", "ok").index(q[0])):
        print(f"  {level:4}  {what:44} {value:34} want {want}")
    if end < 40:
        print("  Under 40 s: not checked are the hero's trouble by 15 s, the want by 25 s and four lights. One light is fine." + (" With under 12 shots the shares only ever say LOOK." if len(rows) < 12 else ""))
    bad = sum(q[0] == "FIX" for q in res)
    print(f"{bad} to fix before rendering" if bad else "Nothing here stops you rendering a rough. Now read it to someone who doesn't know the story.")
    sys.exit(bool(bad))
