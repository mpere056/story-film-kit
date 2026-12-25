"""Mistakes a program can find in a scene before the full render. No pictures, about 20 seconds.
bash film/go.sh check       (or, in film/: T=60 bash b.sh check_scene.py scene.py)
Prints which bodies sink into each other and how deep, and how far each camera looks up (+) or down (-). 7 degrees or more counts as low or high in plan.csv.
It can't see props, hair or scarves: look at those yourself."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F_ = sys.argv[-1]
sys.argv = sys.argv[:-1] + ["x", "10", "1", "1"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), F_), encoding="utf-8").read().split('if __name__ == "__main__"')[0]
exec(compile(src, F_, "exec"), globals())
from mathutils import geometry


def caps(per, q):
    if not hasattr(per, "mats") and not hasattr(per, "LEG"):
        return []
    T_, N_ = tmat(per, q), nmat(per, q)
    k = q.get("k", 1.0) or 1.0
    P = [("trunk", T_ @ Vector((s * .5, 0, z0)), T_ @ Vector((s * .5, 0, z1)), .50 * k) for s in (-1, 1) for z0, z1 in ((.2, 1.8),)]
    P += [("head", N_ @ Vector((s * .4, 0, .3)), N_ @ Vector((s * .4, 0, 1.2)), .62 * k) for s in (-1, 1)]
    for n, s in (("L", 1), ("R", -1)):
        a, o = math.radians(q[n + "a"]), math.radians(s * q[n + "o"])
        R_ = Euler((a, -o, 0)).to_matrix()
        S_ = Vector((s * 1.52, 0, 1.74))
        P.append(("arm" + n, T_ @ S_, T_ @ (S_ + R_ @ Vector((0, 0, -1.75))), .46 * k))
    return P


def gap(p, q):
    best = 1e9
    for i in range(9):
        x = p[1].lerp(p[2], i / 8)
        for j in range(9):
            best = min(best, (x - q[1].lerp(q[2], j / 8)).length)
    return best - p[3] - q[3]


names = {}
for n_, v_ in list(globals().items()):
    try:
        names.setdefault(id(v_), n_)
    except Exception:
        pass
for n in ORDER:
    s, (a, b) = SHOTS[n], SHOT[n]
    bad = {}
    for t in np.linspace(a + .02, b - .02, 9):
        A = [(names.get(id(p), "someone"), caps(p, {**REST, **(f[0] if isinstance(f, tuple) else f)(t)})) for p, f in s.acts.items()]
        for i in range(len(A)):
            for j in range(i):
                for p in A[i][1]:
                    for q in A[j][1]:
                        g = gap(p, q)
                        if g < -.12:
                            k = (A[j][0], q[0], A[i][0], p[0])
                            if g < bad.get(k, (0,))[0]:
                                bad[k] = (g, t)
    for k, (g, t) in sorted(bad.items(), key=lambda x: x[1][0])[:4]:
        hand = "arm" in k[1] or "arm" in k[3]
        print(f"{n:4} {t:5.1f}s  {k[0]} {k[1]} x {k[2]} {k[3]}  {-g:.2f} deep   " + ("fine if one is meant to touch the other" if hand and -g < .7 else "look at it" if -g < .25 or hand else "MOVE THEM APART"))
for n in ORDER:
    a, b = SHOT[n]
    P = [SHOTS[n].cam(a + (b - a) * u)[:2] for u in (.1, .5, .9)]
    print(f"{n:5} camera", " ".join(f"{math.degrees(math.asin((Vector(l) - Vector(p)).normalized().z)):+.0f}" for p, l in P), f"degrees, moves {(Vector(P[2][0]) - Vector(P[0][0])).length:.1f}")
print("done", F_)
