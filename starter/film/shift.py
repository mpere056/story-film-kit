"""The clock moved by a few pictures: keep the finished ones instead of rendering the film again.
python shift.py OLD_when.py OLDFRAMES NEWFRAMES changed,shots      (keep a copy of when.py before you change it; run this in film/)
Links every picture of every unchanged shot to its new number. Refuses if an unchanged shot got longer or shorter: then nudge a gap by 0.001."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import when as N
O = {"__file__": N.__file__, "__name__": "old"}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), "old", "exec"), O)
new = sys.argv[4].split(",") if len(sys.argv) > 4 else []
S, L, n = [s for s in N.SHOT if s not in new], lambda q: round(q[1] * 30) - round(q[0] * 30), 0
bad = [(s, L(O["SHOT"][s]) if s in O["SHOT"] else "new", L(N.SHOT[s])) for s in S if s not in O["SHOT"] or L(O["SHOT"][s]) != L(N.SHOT[s])]
if bad:
    sys.exit(f"these shots changed length (old, new): {bad}")
os.makedirs(sys.argv[3], exist_ok=True)
if [f for f in os.listdir(sys.argv[3]) if f.endswith(".jpg")]:
    sys.exit(f"{sys.argv[3]} already has pictures in it: use a new folder, then render the changed shots into it")
for s in S:
    c, d = (round(v * 30) for v in O["SHOT"][s])
    for f in range(c, d):
        q = f"{sys.argv[2]}/{f:04d}.jpg"
        if os.path.exists(q):
            os.link(q, f"{sys.argv[3]}/{f + round(N.SHOT[s][0] * 30) - c:04d}.jpg"); n += 1
print("kept", n, "pictures; render:", {s: (round(N.SHOT[s][0] * 30), round(N.SHOT[s][1] * 30) - 1) for s in new})
