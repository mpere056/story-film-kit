"""The clock. Pictures, words on screen, sound and music all read this, so change a voice or a gap and everything moves together.
python film/when.py          prints every shot: starts, ends, length, what is said in it
python film/when.py plan     also writes the real seconds and words into plan.csv, so plan_check.py checks what you really have
Edit the two marked places. Never type a time anywhere else: use w("a3", "this"), s0("a1"), e0("a2")."""
import json, os
FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
LINES = {k: v for k, v in json.load(open(os.path.join(FILM, "lines.json"), encoding="utf-8")).items() if k != "cast"}
W = json.load(open(os.path.join(FILM, "voice", "words.json")))
clean = lambda s: s.lower().strip(".,!?\"").replace("’", "'")
T, SAY, end = {}, {}, 0.0                                                # T: when each voice file starts. SAY: [(word, from, to)] on the film's clock
for k, L in LINES.items():
    T[k] = end + L["gap"] - W[k][0][1]
    SAY[k] = [(x, T[k] + a, T[k] + b) for x, a, b in W[k]]
    end = SAY[k][-1][2]
R = lambda t: round(t * FPS + 1e-3) / FPS                                # the tiny extra keeps a cut from jumping one picture when the clock moves


def w(line, word, n=0, e=False):
    """When a word is said (e=True: when it ends)."""
    return [x for x in SAY[line] if clean(x[0]) == clean(word)][n][2 if e else 1]


s0, e0 = lambda k: SAY[k][0][1], lambda k: SAY[k][-1][2]

# ================================================================== EDIT: the big moments, then where each shot starts
HAND = w("a1", "gave", e=True)                                           # both hands are on the balloon
BURST = e0("a3") + .08                                                   # just AFTER the word, so the bang doesn't hide it
LUMP = BURST + .42                                                       # the funny touch: within 1.5 s of its cause
END = R(e0("a4") + .30)                                                  # cut while something is still happening
CUT = [("p1", 0), ("p2", s0("a2") - .12), ("p3", s0("a3") - .10), ("p4", s0("a4") - .14)]
# ==================================================================
CUT = [(n, R(t)) for n, t in CUT] + [("end", END)]
SHOT = {n: (a, b) for (n, a), (_, b) in zip(CUT, CUT[1:])}
FRAMES = round(END * FPS)
if __name__ == "__main__":
    for n, (a, b) in SHOT.items():
        print(f"{n:5}{a:7.2f}{b:7.2f}{b - a:6.2f}  " + " ".join(q[0] for k in SAY for q in SAY[k] if a <= q[1] < b) + ("   <<<< under half a second" if b - a < .5 else ""))
    import csv, sys
    if "plan" in sys.argv:
        p = os.path.join(FILM, "plan.csv")
        rows = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
        if [r["shot"] for r in rows] != list(SHOT):
            sys.exit(f"plan.csv has {[r['shot'] for r in rows]}, the clock has {list(SHOT)}: make them the same first")
        said = {n: [q[0] for k in SAY for q in SAY[k] if a - .02 <= q[1] < b - .02] for n, (a, b) in SHOT.items()}
        for r in rows:
            r["seconds"], r["says"] = f"{SHOT[r['shot']][1] - SHOT[r['shot']][0]:.2f}", " ".join(said[r["shot"]])
        with open(p, "w", encoding="utf-8", newline="") as f:
            o = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
            o.writeheader(), o.writerows(rows)
        print("plan.csv now has the real seconds and words")
    print(f"end {END:.2f}, {FRAMES} pictures, {len(SHOT)} shots, {sum(map(len, SAY.values())) / END * 60:.0f} words a minute")
