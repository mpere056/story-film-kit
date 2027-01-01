"""The stage: lights for five times of day, cameras, hands that reach and hold, faces while talking, idling, cheering. scene.py uses it; you should rarely need to change it.
Everyone faces -Y at yaw 0 (yaw 180 faces +Y). People are about 6.6 tall. Two people side by side stand about 3.8 apart and turn a little towards each other.
Arms: La/Ra -90 = straight forward, Lo/Ro = out to the side, "L" is on the viewer's right when they face us."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_up = HERE
while not os.path.isdir(os.path.join(_up, "film_kit")):                 # works from any folder inside the repository
    _up = os.path.dirname(_up)
sys.path[:0] = [HERE, os.path.join(_up, "film_kit")]
from places import *
from cast import *
from hits import Bang
ARGS = sys.argv[sys.argv.index("--") + 1:]
from when import *
LSETS, HIDE = {}, (0, 0, -80)
SHOTS, PROPS, META, BALL = {}, [], {}, {}


def lightset(name, sun, col, e, stops, fc, f, warm, rim):
    old = set(bpy.data.objects)
    lights(sun, col, e, stops, fc, f, warm, rim)
    L = [o for o in bpy.data.objects if o not in old]
    ar = sorted([o for o in L if o.data.type == "AREA"], key=lambda o: -o.data.size)
    LSETS[name] = (SC.world, L, ar[0], ar[1], warm[1], rim[1])


def use(name, pos, at, k=1.0, side=1):
    """Key light beside the camera, rim light behind whoever it looks at, whichever way the camera faces."""
    for n, (wd, L, *_ ) in LSETS.items():
        for o in L:
            o.hide_render = n != name
    wd, L, a, b, ea, eb = LSETS[name]
    SC.world = wd
    at, d = Vector(at), Vector(at) - Vector(pos)
    d.z = 0
    d.normalize()
    r = Vector((d.y, -d.x, 0))
    aim(a, at - d * 9 * k - r * 4 * side * k + Vector((0, 0, 2.5 * k)), at), aim(b, at + d * 6 * k - r * 7 * side * k + Vector((0, 0, 6 * k)), at)
    a.data.energy, b.data.energy = ea * k * k, eb * k * k


DAY = ((-6, -7, 8), "#FFF1D8", 7.0, [(-1, "#8FB6E8"), (0, "#D6EEFF"), (.10, "#A8D6FB"), (.30, "#62ACF0"), (.6, "#2F78D2"), (1, "#1E50A8")], "#A8C8FF", .74, ("#FFE9D2", 620), ("#FFF0D0", 900))
MORN = ((9, -4, 3.2), "#FFD9C2", 5.0, [(-1, "#A9B8DC"), (0, "#FFE6D8"), (.09, "#FBD3CE"), (.24, "#D5CDE6"), (.5, "#A9C4EA"), (1, "#7FA6DC")], "#B4C6F2", .86, ("#FFE4D6", 560), ("#FFE0D0", 700))
SUNSET = ((-9, -.6, 5.0), "#FF9F4C", 8.0, [(-1, "#7C74C8"), (0, "#FFC878"), (.08, "#FFA85C"), (.20, "#F08E74"), (.40, "#A878B8"), (1, "#4454B0")], "#6E90E0", .56, ("#FFD0A0", 900), ("#8FC0FF", 1300))
NIGHT = ((7, 5, 8), "#9DBBFF", 2.1, [(-1, "#1A2658"), (0, "#4A66B8"), (.10, "#32509E"), (.30, "#1E3274"), (.6, "#13204E"), (1, "#0B1434")], "#4C6CC8", .50, ("#FFC890", 300), ("#9CC0FF", 1200))
DUSK = ((-10, 6, 3.0), "#C8B0FF", 2.8, [(-1, "#33407E"), (0, "#F2A98A"), (.06, "#D98FA6"), (.16, "#8A78C2"), (.36, "#4A5CB4"), (1, "#1F2F76")], "#5E7ADC", .86, ("#FFC890", 900), ("#B4C2FF", 1500))


def path_cam(keys, foc=None, stop=2.8, shake=.05, jolts=()):
    """keys: (time, (camera, looked at, roll, field of view), ease). foc: a point (or t -> point) kept sharp. jolts: [(time, size)] knocks."""
    def f(t):
        q = track([(a, (*k[0], *k[1], k[2], k[3]), e) for a, k, e in keys], t)
        pos, look = Vector(q[:3]), Vector(q[3:6])
        j = jolt(jolts, t)
        pos += Vector((shake * wob(t, .5, 1) + j * .4, 0, shake * .7 * wob(t, .43, 4) + j))
        look += Vector((shake * .5 * wob(t, .37, 2), 0, shake * .5 * wob(t, .6, 7) + j * .6))
        p = look if foc is None else Vector(foc(t) if callable(foc) else foc)
        return pos, look, q[6] + j * 2, q[7], max(.5, (p - pos).dot((look - pos).normalized())), stop
    return f


def jolt(keys, t):
    return sum(a * math.exp(-9 * (t - t0)) * math.sin((t - t0) * 62) for t0, a in keys if t >= t0)


def lumps_only_in_their_shot(film, shot, puffs=()):
    """Thrown lumps and powder stay in the shot they were thrown in."""
    for q in puffs:
        if q[1] < shot.t0 - .01:
            q[0].hide_render = True
    for o, fn in film.deform:
        d = getattr(fn, "__self__", None)
        if isinstance(d, Debris):
            t0 = float(d.t0.min())
            o.hide_render = not shot.t0 - .2 <= t0 < shot.t1


def show(o, on):
    for q in family(o):
        q.hide_render = not on


def yawto(dx, dy):
    return math.degrees(math.atan2(dx, -dy))


def tmat(per, q):
    """Where the chest is, in the world, for a pose q."""
    return per.mats({**REST, **q})["T"]


def nmat(per, q):
    return per.mats({**REST, **q})["N"]


def pt(per, q, n, target, off=(0, 0)):
    """The two angles that point arm n straight at a place, for anybody."""
    s = 1 if n == "L" else -1
    d = tmat(per, q).inverted() @ Vector(target) - Vector((s * (1.52 + getattr(per, "big", 0) * .3), 0, 1.74))
    d.normalize()
    return {n + "a": math.degrees(math.asin(max(-1, min(1, d.y)))) + off[0], n + "o": -s * math.degrees(math.atan2(-d.x, -d.z)) + off[1]}


def reach_(per, fn, n, target, u):
    """fn, but arm n goes to target(t) by the amount u(t)."""
    def f(t):
        q, k = {**REST, **fn(t)}, max(0, min(1, u(t)))
        if k > 0:
            for a, v in pt(per, q, n, target(t) if callable(target) else target).items():
                q[a] = q[a] + (v - q[a]) * k
        return q
    return f


def glove(per, q, n):
    """Where the inside of a glove is, in the world, for a pose q."""
    s, q = 1 if n == "L" else -1, {**REST, **q}
    return tmat(per, q) @ (Vector((s * 1.52, 0, 1.74)) + Euler((math.radians(q[n + "a"]), math.radians(-s * q[n + "o"]), 0)).to_matrix() @ Vector((0, -.12, -2.2)))


def handover(giver, gfn, gn, taker, tfn, tn, t0, dur=.20):
    """One object going from glove to glove. Returns at(t): where it is. Aim both arms at the same place with reach_ around t0, and set the ONE object's place from this in extra()."""
    def at(t):
        u = max(0, min(1, (t - t0) / dur))
        return glove(giver, gfn(t), gn).lerp(glove(taker, tfn(t), tn), u * u * (3 - 2 * u))
    return at


def flight(p, q, t0, t1, high=1.0):
    """A thrown thing: at(t) goes from p to q between t0 and t1 in a curve, high units above the straight line at its top."""
    p, q = Vector(p), Vector(q)
    def at(t):
        u = max(0, min(1, (t - t0) / (t1 - t0)))
        return p.lerp(q, u) + Vector((0, 0, 4 * high * u * (1 - u)))
    return at


def throw(base, t0, n="L", after=.6):
    """Timed poses for a throw that leaves the hand at t0, for alive(). Starts .5 s before. base: where the person stands. Turn them side on (yaw about 38) so the arm shows."""
    s = 1 if n == "L" else -1
    return [(t0 - .5, dict(base, **{n + "a": -60, n + "o": 10}), "io"), (t0 - .12, dict(base, bend=-10, twist=12 * s, **{n + "a": -165, n + "o": 42}), "io"),
            (t0, dict(base, bend=10, twist=-10 * s, **{n + "a": -115, n + "o": 24}), "in2"), (t0 + after, dict(base, bend=16, twist=-16 * s, **{n + "a": -50}), "out")]


def hold_both(per, fn, at, r=.85, u=lambda t: 1):
    """Both arms round something r wide whose middle is at(t). Keep that middle at 2.75 or lower and about 2.1 in front of them, or it hides the face."""
    base = fn
    for n, s in (("L", 1), ("R", -1)):
        def side(t, s=s):
            y = math.radians({**REST, **base(t)}["yaw"])
            return Vector(at(t) if callable(at) else at) + Vector((s * (r + .1) * math.cos(y), s * (r + .1) * math.sin(y), -.35))
        fn = reach_(per, fn, n, side, u)
    return fn


def hair_in_front(per, now, lim=1.06):
    """Plaits and bunches sink into the coat when somebody leans forward. This lays them on the front instead. now() gives the person's pose at this moment, or None to leave them alone."""
    def lay(pts):
        q0 = now()
        if q0 is None:
            return pts
        m = tmat(per, q0)
        mi, out = m.inverted(), []
        for i, p in enumerate(pts):
            q = mi @ Vector(p)
            if q.z < 2.5:
                q.y += (min(q.y, -lim) - q.y) * min(1, i / 3)
            out.append(m @ q)
        return out
    for c in per.chains:
        c.bend = (lambda f: lambda pts, side: f(lay(pts), side))(c.bend)


def ramp(*ks):
    return lambda t: track([(a, float(b), "io") for a, b in ks], t)


def cam_(keys, foc=None, stop=2.8, shake=.05, jolts=()):
    return path_cam([(t, (p, l, r, f), e) for t, p, l, r, f, e in keys], foc, stop, shake, jolts)


def shot(n, acts, cam, light, k=1.0, side=1, props=(), at=None):
    a, b = SHOT[n]
    SHOTS[n] = Shot(a, b, acts, cam)
    META[n] = dict(light=light, k=k, side=side, props=props, at=at)


def talkf(k, fa="talk", fb="talk2", a=0, b=99):
    return [(x[1], fa if i % 2 else fb) for i, x in enumerate(SAY[k]) if a <= i < b] + [(SAY[k][min(b, len(SAY[k])) - 1][2] + .02, None)]


def moodf(k, mood, a=0, b=99):
    """Talking with a feeling: the mouth moves on every word, the eyes and brows keep the mood (MOODS in bigfaces.py: calm really suspect cross cheese yikes wobble smug delight fright sad). Run bigfaces.py once first."""
    out, W = [], SAY[k]
    for i, (x, p, q) in enumerate(W):
        if a <= i < b:
            v = [c for c in x.lower() if c in "aeiouy"][:2] or ["e"]
            out += [(p - .02 + (q - p) * j / len(v), f"b-{mood}." + {"a": "ah", "o": "oh", "u": "oh"}.get(c, "ee")) for j, c in enumerate(v)]
            if i + 1 < len(W) and W[i + 1][1] - q > .08:                     # a gap between words: the mouth shuts
                out.append((q, f"b-{mood}.mm"))
    return out + [(W[min(b, len(W)) - 1][2] + .02, f"b-{mood}")]


def not_on(names, lights_):
    """Keep these lights off some things, for example the lamps for the faces off pale ground, which they bleach: not_on(["ground"], LSETS["night"][2:4]).
    names: how the objects' names begin. Then light the ground by itself: a sun or moon from the side, coloured lamps behind."""
    c = bpy.data.collections.new("unlit")
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.split(".")[0] in names:
            c.objects.link(o)
    for x in c.collection_objects:
        x.light_linking.link_state = "EXCLUDE"
    for l in lights_:
        l.light_linking.receiver_collection = c


def faces(*F):
    """(time, face) pairs in order; None = back to the face before the talking."""
    out, rest = [], "calm"
    for t, f in sorted(F, key=lambda q: q[0]):
        out.append((t, f or rest))
        if f and f not in ("talk", "talk2", "blink"):
            rest = f
    return out


def idle(x, y, yaw, i, k=1.0, **more):
    def f(t):
        a, b = wob(t, .7, i * 1.7), wob(t, .6, i * 2.2)
        return {**REST, "x": x, "y": y, "yaw": yaw + 4 * a, "k": k, "bend": 2 + 1.5 * b, "La": -12 + 8 * a, "Ra": -12 + 8 * b, "Lo": 10, "Ro": 10, "nod": 3 * a, "tilt": 5 * b, "turn": 6 * b, "squash": 1 + .01 * math.sin(t * 3.3 + i), **more}
    return f


def cheer(x, y, yaw, i, t0, k=1.0, big=1.0, end=99):
    """Watches, then throws both arms up and hops."""
    g = idle(x, y, yaw, i, k)
    def f(t):
        q = g(t)
        u = track([(t0, 0.0, "io"), (t0 + .20, 1.0, "back"), (end, 1.0, "io"), (end + .5, 0.0, "io")], t) * big
        q.update(La=q["La"] * (1 - u) - 14 * u, Ra=q["Ra"] * (1 - u) - 14 * u, Lo=10 + (138 + 8 * math.sin(t * 13 + i)) * u, Ro=10 + (138 + 8 * math.sin(t * 13 + i + 1)) * u, nod=q["nod"] - 9 * u, z=q.get("z", 0) + .34 * u * abs(math.sin((t - t0) * 7.4 + i)))
        return q
    return f


def film(extra, once, deform, rows=()):
    order = [n for n in SHOT if n in SHOTS]
    name = lambda s: next(n for n in order if SHOTS[n] is s)
    seen = {}
    def ex(t, s):
        extra(t, name(s))
    def on(t, s):
        n = name(s)
        m = META[n]
        if seen.get("s") is not s:
            seen["s"] = s
            for p in PROPS:
                show(p, p in m["props"])
            cs = [s.cam(s.t0 + (s.t1 - s.t0) * i / 12) for i in range(13)]
            for y, o in rows:                                         # strings of flags that would hang in the camera's way
                o.hide_render = any(min(c[0][1], c[1][1]) - 1 < y < max(c[0][1], c[1][1]) and abs(y - c[0][1]) < 10 for c in cs)
        pos, look = s.cam((s.t0 + s.t1) / 2)[:2]
        use(m["light"], pos, m["at"](t) if callable(m["at"]) else m["at"] or look, m["k"], m["side"])
        once(t, n)
    F = Film([SHOTS[n] for n in order], ex, on, deform)
    return F, order


def main(F, order, exposure=.28):
    """OUT SCALE SAMPLES what [keep]: what = mid, mid3 (the third is the shot's last picture), mid:NAME,NAME | all, all2, all:NAME | numbers"""
    A = list(ARGS)
    wh = A[3]
    if wh[:3] in ("mid", "all"):
        k = int(wh[3]) if wh[3:4].isdigit() else 1
        want = [n for n in (wh.split(":")[1].split(",") if ":" in wh else order) if n in order]
        S = SHOT
        A[3] = ",".join(str(round(S[n][1] * 30) - 1 if i and i == k - 1 else int((S[n][0] + (S[n][1] - S[n][0]) * (i + .55) / k) * 30)) for n in want for i in range(k)) if wh[:3] == "mid" else ",".join(str(f) for n in want for f in range(round(S[n][0] * 30), round(S[n][1] * 30)) if f % k == 0)
    run(F, A, exposure=exposure)
