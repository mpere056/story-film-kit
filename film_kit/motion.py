"""How everything moves: timed poses, swinging parts, cuts, movement blur, light, camera. A film is a list of Shots.

Shot(t0, t1, acts, cam, ...)   acts = {person: (function t -> pose, [(time, face), ...])}; times are film times.
Film(shots, extra, swap).frame(t) poses one picture; setup() sets quality. Anything not named in a shot is hidden in it."""
from people import *

FPS = 30
wob = lambda t, f, s: math.sin(t * f * math.tau + s) * .6 + math.sin(t * f * 2.3 * math.tau + s * 2.1) * .4
ease = {"io": lambda u: u * u * (3 - 2 * u), "out": lambda u: 1 - (1 - u) ** 3, "in": lambda u: u ** 3, "lin": lambda u: u, "snap": lambda u: 1 - (1 - u) ** 5,
        "back": lambda u: 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2, "in2": lambda u: u * u}


def track(keys, t):
    """keys: (time, number, tuple or dict, ease into this key)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t < t1:
            u = ease[e]((t - t0) / (t1 - t0))
            if isinstance(a, dict):
                return {k: a.get(k, REST.get(k, 0)) + (b.get(k, REST.get(k, 0)) - a.get(k, REST.get(k, 0))) * u for k in {*a, *b}}
            return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, (tuple, Vector)) else a + (b - a) * u
    return keys[-1][1]


def alive(keys, seed=0, calm=1.0, base=None):
    """Turns timed poses into a person who breathes and never quite stands still."""
    base = base or {}
    ks = [(t, {**base, **d}, e) for t, d, e in keys]
    def f(t):
        p = {**REST, **base, **track(ks, t)}
        b = math.sin(t * math.tau / 1.9 + seed)
        p["squash"] = p.get("squash", 1) + .010 * b * calm
        p["bend"] += .5 * b * calm
        p["Lo"] += 1.0 * b * calm
        p["Ro"] += 1.0 * b * calm
        p["turn"] += .9 * wob(t, .5, seed + 1) * calm
        p["lean"] += .5 * wob(t, .33, seed + 3) * calm
        return p
    return f


class Shot:
    def __init__(self, t0, t1, acts, cam, show=(), hide=(), light=None, pre=None):
        self.t0, self.t1, self.acts, self.cam, self.show, self.hide, self.light, self.pre = t0, t1, acts, cam, show, hide, light, pre


SUB = 10


def simulate(per, fn, t0, t1, wind=None):
    """Chains, coat hem and bobble of one person through one shot, from 1.1 s before it so they hang right when it starts."""
    dt = 1 / FPS / SUB
    out, st = [], None
    hem, hv, last = Vector(), Vector(), None
    pw, pv, plast = Vector(), Vector(), None
    fall = lambda c: Vector((0, 0, -c.grav))
    n0, n1 = -int(1.1 * FPS) * SUB, int((t1 - t0 + .1) * FPS) * SUB
    for n in range(n0, n1):
        t = t0 + n * dt
        p = fn(max(t0, t))
        Ms = per.mats(p)
        Ti, Ni = Ms["T"].inverted(), Ms["N"].inverted()
        k = p.get("k", 1.0)
        W = Vector((1.6 * wob(t, .45, 3), 1.2 * wob(t, .37, 1), 0)) + (wind(t) if wind else Vector())
        if st is None:
            st = []
            for c in per.chains:
                a = Ms[c.node] @ c.at
                pts = [a + Vector((0, 0, -c.long * k * i / c.n)) for i in range(c.n + 1)]
                st.append([pts, [q.copy() for q in pts]])
        for c, S in zip(per.chains, st):
            pts, old = S
            a = Ms[c.node] @ c.at
            seg = c.long * k / c.n
            damp = 1 - c.drag * dt
            new = [a] + [q + (q - o) * damp + (fall(c) + W) * dt * dt for q, o in zip(pts[1:], old[1:])]
            for _ in range(5):
                for i in range(1, c.n + 1):
                    d = new[i] - new[i - 1]
                    ex = d.normalized() * (d.length - seg)
                    if i == 1:
                        new[1] = new[1] - ex
                    else:
                        new[i - 1], new[i] = new[i - 1] + ex * .5, new[i] - ex * .5
                for i in range(1, c.n + 1):                              # out of the chest, the coat and the head
                    q = Ti @ new[i]
                    hx, hy = 1.12 + c.rad + (.2 if q.z < 0 else 0), .66 + c.rad + (.22 if q.z < 0 else 0)
                    if abs(q.x) < hx and abs(q.y) < hy and -1.0 < q.z < 2.15 + c.rad:
                        dx, dy, dz = hx - abs(q.x), hy - abs(q.y), 2.15 + c.rad - q.z
                        if dy <= dx and dy <= dz * 1.6:
                            q.y = math.copysign(hy, q.y)
                        elif dx <= dz * 1.6:
                            q.x = math.copysign(hx, q.x)
                        else:
                            q.z = 2.15 + c.rad
                        new[i] = Ms["T"] @ q
                    q = Ni @ new[i]
                    h = .74 + c.rad
                    if abs(q.x) < h and abs(q.y) < h - .05 and .1 < q.z < 1.6:
                        if h - abs(q.x) < h - .05 - abs(q.y):
                            q.x = math.copysign(h, q.x)
                        else:
                            q.y = math.copysign(h - .05, q.y)
                        new[i] = Ms["N"] @ q
            S[0], S[1] = new, pts
        hip = Ms["T"] @ Vector((0, 0, 0)) + Vector((0, -math.radians(p["bend"]) * .9, 0))
        last = last or hip.copy()
        want = (last - hip) / dt * .05
        last = hip.copy()
        hv += ((want - hem) * 200 - hv * 11) * dt
        hem += hv * dt
        top = Ms["H"] @ Vector((0, 0, 1.0))
        plast = plast or top.copy()
        want = (plast - top) / dt * .045
        plast = top.copy()
        pv += ((want - pw) * 420 - pv * 13) * dt
        pw += pv * dt
        if n >= -SUB and n % (SUB // 5) == 0:
            yaw = math.radians(p["yaw"])
            loc = lambda v: Vector((v.x * math.cos(yaw) + v.y * math.sin(yaw), -v.x * math.sin(yaw) + v.y * math.cos(yaw), v.z)) / k
            out.append(([[q.copy() for q in S[0]] for S in st], loc(hem), loc(pw)))
    return out


def soft_at(sim, s):
    x = max(0, min(len(sim) - 1.001, (s * FPS + 1) * 5))
    i, u = int(x), x - int(x)
    a, b = sim[i], sim[i + 1]
    return [[p.lerp(q, u) for p, q in zip(A, B)] for A, B in zip(a[0], b[0])], a[1].lerp(b[1], u), a[2].lerp(b[2], u)


def setkeys(o, a, b):
    kb = o.data.shape_keys.key_blocks
    kb["now"].data.foreach_set("co", np.asarray(a, np.float32).ravel())
    kb["next"].data.foreach_set("co", np.asarray(b, np.float32).ravel())
    o.data.update()


def family(o):
    yield o
    for c in o.children:
        yield from family(c)


cam = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
SC.camera = cam
cam.rotation_mode = "QUATERNION"
cam.data.dof.use_dof = True
cam.data.clip_end = 900
SHUT = .5


class Film:
    """extra(t, shot): poses anything else (called twice a picture, for the blur). once(t, shot): switches, lights, faces of creatures. deform: [(object with shape keys, t -> points)]."""

    def __init__(self, shots, extra=None, once=None, deform=(), wind=None, only=None):
        self.S, self.extra, self.once, self.deform = shots, extra or (lambda t, s: None), once or (lambda t, s: None), list(deform)
        self.people = list({id(p): p for s in shots for p in s.acts}.values())
        self.sims, self.M, self.keyed, self.cur, self.wind = {}, None, set(), None, wind

    def sim(self, s, p):
        k = (self.S.index(s), id(p))
        if k not in self.sims:
            self.sims[k] = simulate(p, s.acts[p][0], s.t0, s.t1, self.wind)
        return self.sims[k]

    def at(self, t):
        return next((s for s in self.S if t < s.t1 - 1e-6), self.S[-1])

    def pose(self, s, t):
        for p, (fn, _) in s.acts.items():
            q = fn(t)
            p.pose(q)
            if isinstance(p, Person):
                _, _, pw = soft_at(self.sim(s, p), t - s.t0)
                if getattr(p, "pom", None):
                    p.pom.rotation_euler = (-pw.y * 1.1, pw.x * 1.1, 0)
                for g, sx in getattr(p, "puff", []):
                    g.rotation_euler = (-pw.y * .7, pw.x * .7 , 0)
                    g.scale = (1, 1, 1 + max(-.2, min(.2, pw.z * .5)))
        self.extra(t, s)
        pos, look, roll, *_ = s.cam(t)
        pos, look = Vector(pos), Vector(look)
        cam.location = pos
        cam.rotation_quaternion = (look - pos).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))

    def state(self):
        return {o: (o.location[:], (o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler)[:], o.scale[:]) for o in self.M}

    def frame(self, t):
        s = self.at(t)
        if self.M is None:
            self.M = [o for o in bpy.data.objects if o.type in ("EMPTY", "CAMERA") or o.get("mover")]
            bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
            self.D = [c.o for p in self.people if isinstance(p, Person) for c in p.chains] + [p.skirt.o for p in self.people if getattr(p, "skirt", None)] + [o for o, _ in self.deform]
            for d in self.D:
                kb = d.data.shape_keys.key_blocks["next"]
                for f, v in ((10 - SHUT / 2, 0), (10 + SHUT / 2, 1)):
                    kb.value = v
                    kb.keyframe_insert("value", frame=f)
        if s is not self.cur:
            self.cur = s
            for p in self.people:
                on = p not in s.acts
                for o in family(p.root):
                    o.hide_render = on
                for c in getattr(p, "chains", []):
                    c.o.hide_render = on
            for o, v in [(o, False) for o in s.show] + [(o, True) for o in s.hide]:
                for q in family(o):
                    q.hide_render = v
        h = SHUT / 2 / FPS
        ta, tb = max(s.t0, t - h), min(s.t1 - 1e-4, t + h)
        for p, (_, fc) in s.acts.items():
            if fc:
                p.face([f for a, f in fc if a <= t + 1e-6][-1])
        self.once(t, s)
        for p, (fn, _) in s.acts.items():
            if not isinstance(p, Person):
                if getattr(p, "skirt", None):
                    q = [fn(x) for x in (ta, tb)]
                    setkeys(p.skirt.o, *[p.skirt.shape((0, 0, 0), z.get("Ll", 0), z.get("Rl", 0)) for z in q])
                continue
            sm = self.sim(s, p)
            A, B = soft_at(sm, ta - s.t0), soft_at(sm, tb - s.t0)
            pa, pb = fn(ta), fn(tb)
            for i, c in enumerate(p.chains):
                sd = [(p.mats(q)[c.node].to_3x3() @ c.side).normalized() for q in (pa, pb)]
                k = pa.get("k", 1.0)
                setkeys(c.o, c.bend(A[0][i], sd[0] * k), c.bend(B[0][i], sd[1] * k))
            if p.skirt:
                setkeys(p.skirt.o, *[p.skirt.shape((q[1].x, q[1].y, q[1].z * .5), z["Ll"], z["Rl"]) for q, z in ((A, pa), (B, pb))])
        for o, fn in self.deform:
            if not o.hide_render:
                setkeys(o, fn(ta), fn(tb))
        self.pose(s, ta)
        A = self.state()
        self.pose(s, tb)
        B = self.state()
        for o in self.M:
            if A[o] == B[o] and o not in self.keyed:
                continue
            self.keyed.add(o)
            q = o.rotation_mode == "QUATERNION"
            for f, st in ((10 - SHUT / 2, A[o]), (10 + SHUT / 2, B[o])):
                o.location, o.scale = st[0], st[2]
                if q:
                    e = Quaternion(st[1])
                    if e.dot(Quaternion(A[o][1])) < 0:
                        e.negate()
                    o.rotation_quaternion = e
                else:
                    e = Euler(st[1])
                    if f > 10:
                        e.make_compatible(Euler(A[o][1]))
                    o.rotation_euler = e
                for pth in ("location", "rotation_quaternion" if q else "rotation_euler", "scale"):
                    o.keyframe_insert(pth, frame=f)
        _, _, _, fov, foc, stop = s.cam(t)
        cam.data.angle, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = math.radians(fov), foc, stop
        SC.frame_set(10)


def lamp_(kind, col, e, frm=None, to=None, size=1.0):
    l = bpy.data.lights.new("l", kind)
    l.color, l.energy = lin(col), e
    if kind == "SUN":
        l.angle = .02
    elif kind == "AREA":
        l.size = size
    else:
        l.shadow_soft_size = size
    o = link(bpy.data.objects.new("l", l))
    if frm is not None:
        o.location = frm
        if to is not None:
            aim(o, frm, to)
    return o


def aim(o, frm, to):
    o.location = frm
    o.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


def sky(stops, light, strength, clouds="#FFFFFF", amount=.5):
    """A painted sky: stops = [(height -1..1, colour)], with soft streaky clouds; `light` is what the shadows fill with."""
    w = bpy.data.worlds.new("w")
    SC.world = w
    w.use_nodes = True
    g = G(w)
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    co = g.N("ShaderNodeTexCoord").outputs["Generated"]
    sep, ramp = g.N("ShaderNodeSeparateXYZ"), g.N("ShaderNodeValToRGB")
    g.L(co, sep.inputs[0])
    g.L(g.map(sep.outputs[2], -1, 1), ramp.inputs[0])
    e = ramp.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for x, (h, c) in zip(e, stops):
        x.position, x.color = (h + 1) / 2, (*lin(c), 1)
    n = g.noise(g.scale(co, (1.0, 1.0, 5.0)), 2.6, 7, .62, .6)
    col = g.mix(g.math("MULTIPLY", g.map(n, .50, .70), g.math("MULTIPLY", g.map(sep.outputs[2], .0, .12), amount)), ramp.outputs[0], lin(clouds))
    lp = g.N("ShaderNodeLightPath")
    g.L(g.mix(lp.outputs["Is Camera Ray"], lin(light), col), bg.inputs[0])
    bg.inputs[1].default_value = strength


class Flakes:
    def __init__(self, n, box, speed=1.5, seed=5, size=(.016, .045)):
        r = np.random.default_rng(seed)
        self.n, self.lo, self.hi, self.v = n, np.array(box[0], float), np.array(box[1], float), speed
        self.b = r.uniform(self.lo, self.hi, (n, 3))
        s = r.uniform(*size, n)
        b = Bag()
        for i in range(n):
            b.add(ball(s[i], 4), surf("#F2F5FF", "snow", k=1.6), tone=0)
        self.o = b.obj("flakes")
        self.L, self.i = np.array([tuple(v) for v in b.v]), np.repeat(np.arange(n), len(b.v) // n)
        self.o.shape_key_add(name="now"), self.o.shape_key_add(name="next")

    def at(self, t):
        p, ph = self.b.copy(), np.arange(self.n) * 1.7
        H = self.hi[2] - self.lo[2]
        p[:, 2] = self.lo[2] + (p[:, 2] - self.lo[2] - self.v * (t + 3) * (.7 + .6 * (ph % 1)) + 50 * H) % H
        p[:, 0] += .4 * np.sin(t * 1.3 + ph)
        p[:, 1] += .3 * np.sin(t * 1.1 + ph * 2)
        return p[self.i] + self.L


def puffmat(name, col, glow=.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    g, b = G(m), principled(m)
    ob, lw = g.N("ShaderNodeObjectInfo"), g.N("ShaderNodeLayerWeight")
    co = g.N("ShaderNodeTexCoord").outputs["Object"]
    lw.inputs[0].default_value = .5
    add = g.N("ShaderNodeVectorMath")
    g.L(co, add.inputs[0]), g.L(ob.outputs["Random"], add.inputs[1])
    nz = g.noise(g.scale(add.outputs[0], (3, 3, 3)), .55, 5, .62)
    core = g.map(g.math("SUBTRACT", 1.0, lw.outputs["Facing"]), .12, .92)
    a = g.math("MULTIPLY", g.math("POWER", core, 1.5), g.map(nz, .36, .62))
    g.put(b.inputs["Alpha"], g.math("MULTIPLY", a, ob.outputs["Alpha"], clamp=True))
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 1, 0
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*lin("#C9D6FF"), 1), .10 + glow
    m.surface_render_method = "BLENDED"
    m.use_transparent_shadow = True
    return m


class Puffs:
    def __init__(self, mat, seed=1):
        self.me, self.L, self.r = Bag().add(ball(1, 24), mat).mesh("puff"), [], random.Random(seed)

    def add(self, t0, life, p, v, s0, s1, a, drag=3.0):
        o = link(bpy.data.objects.new("puff", self.me))
        o.visible_shadow, o["mover"] = False, 1
        o.rotation_euler = [self.r.uniform(0, 6) for _ in range(3)]
        self.L.append((o, t0, life, Vector(p), Vector(v), s0, s1, a, drag))

    def ring(self, t0, at, r, speed, n=12, size=(.3, .9), a=.6, up=.8, life=(.4, .8)):
        for i in range(n):
            q = i / n * math.tau + self.r.uniform(-.2, .2)
            d = Vector((math.cos(q), math.sin(q), 0))
            self.add(t0 + self.r.uniform(0, .03), self.r.uniform(*life), Vector(at) + d * r, d * speed * self.r.uniform(.7, 1.3) + Vector((0, 0, up)), size[0], size[1] * self.r.uniform(.7, 1.2), a, 4)

    def pose(self, t):
        for o, t0, life, p, v, s0, s1, a, k in self.L:
            u, s = (t - t0) / life, t - t0
            if not 0 <= u <= 1:
                o.scale, o.location = (0, 0, 0), (0, 0, -60)
                continue
            o.location = p + v * (1 - math.exp(-k * s)) / k + Vector((.25 * s, 0, .22 * s))
            o.scale = (s0 + (s1 - s0) * (1 - (1 - u) ** 2.6),) * 3

    def look(self, t):
        for o, t0, life, *_, a, k in self.L:
            u = (t - t0) / life
            o.hide_render = not 0 <= u <= 1
            if 0 <= u <= 1:
                o.color = (1, 1, 1, a * min(1, u * 14) * (1 - u) ** 1.3)


class Debris:
    """Many small bodies in one mesh, thrown at a moment, exact at any time: they fly, land, hop once and stay."""

    def __init__(self, name, shapes, mats, P, V, t0, size, spin, floor, grav=27.0, drag=.5, seed=0):
        rng = np.random.default_rng(seed)
        b, n, idx = Bag(), len(P), []
        for i in range(n):
            sh = shapes[i % len(shapes)]
            b.add(sh, mats[i % len(mats)], tone=rng.random() * .5)
            idx += [i] * len(sh[0])
        self.idx, self.o = np.array(idx), b.obj(name)
        self.L = np.array([tuple(v) for v in b.v]) * np.asarray(size)[self.idx][:, None]
        self.P, self.V, self.t0 = np.asarray(P, float), np.asarray(V, float), np.asarray(t0, float)
        ax = rng.normal(size=(n, 3))
        self.ax = ax / np.linalg.norm(ax, axis=1)[:, None]
        self.w, self.fl, self.g, self.k = np.asarray(spin, float), np.asarray(floor, float), grav, drag
        vz, z0 = self.V[:, 2], np.maximum(self.P[:, 2] - self.fl, 0)
        self.sl = (vz + np.sqrt(np.maximum(vz ** 2 + 2 * grav * z0, 0))) / grav
        self.vb = .30 * np.abs(vz - grav * self.sl)
        self.vb[self.vb < 1.2] = 0
        self.o.shape_key_add(name="now"), self.o.shape_key_add(name="next")

    def at(self, t):
        s = t - self.t0
        on = s >= 0
        s = np.maximum(s, 0)
        a, c = np.minimum(s, self.sl), np.maximum(s - self.sl, 0)
        tr = (1 - np.exp(-self.k * a)) / self.k
        slide = np.exp(-self.k * a) * .45 * (1 - np.exp(-4.5 * c)) / 4.5
        p = self.P.copy()
        p[:, :2] += self.V[:, :2] * (tr + slide)[:, None]
        z = self.P[:, 2] + self.V[:, 2] * a - .5 * self.g * a * a
        cc = np.minimum(c, 2 * self.vb / self.g)
        p[:, 2] = np.where(c > 0, self.fl + self.vb * cc - .5 * self.g * cc * cc, z)
        ang = self.w * (a + .35 * (1 - np.exp(-4 * c)) / 4)
        cs, sn, ax, L = np.cos(ang)[self.idx][:, None], np.sin(ang)[self.idx][:, None], self.ax[self.idx], self.L
        q = p[self.idx] + L * cs + np.cross(ax, L) * sn + ax * (ax * L).sum(1)[:, None] * (1 - cs)
        q[~on[self.idx]] = (0, 0, -50)
        return q


def spray(name, n, at, spread, speed, up, size, t0, seed, push=(0, 0, 0), dur=.05, floor=0.0, grav=27):
    rng = np.random.default_rng(seed)
    d = rng.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    P = np.array(at) + d * spread * rng.random((n, 1)) ** .4
    P[:, 2] = np.maximum(P[:, 2], floor + .05)
    V = d * rng.uniform(*speed, (n, 1)) + np.array(push) * rng.random((n, 1)) + np.array([0, 0, 1]) * rng.uniform(*up, (n, 1))
    s = rng.lognormal(math.log(size), .5, n)
    return Debris(name, [ball(1, 13 if n < 300 else 9, .30, i, 1.5) for i in range(5)], (surf("#F2F5FF", "snow", k=1.6), surf("#EAF0FF", "snow")), P, V, t0 + rng.random(n) * dur, s, rng.uniform(2, 13, n), floor + s * .5, grav, .5, seed)


def setup(scale=100, samples=32, exposure=.34, look="AgX - High Contrast"):
    r = SC.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, scale, FPS
    e = SC.eevee
    e.taa_render_samples = samples
    e.use_raytracing = True
    e.ray_tracing_options.resolution_scale = "2"
    e.use_fast_gi, e.fast_gi_distance = True, 6
    e.motion_blur_steps = 2 if samples < 24 else 4
    e.shadow_pool_size = "1024"
    e.light_threshold = .02
    r.use_motion_blur, r.motion_blur_shutter = True, SHUT
    SC.view_settings.view_transform, SC.view_settings.look, SC.view_settings.exposure = "AgX", look, exposure
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 95


def run(film, args, **kw):
    """run(film, sys.argv after --): OUT SCALE SAMPLES a-b[:step] or a,b,c"""
    import time
    out, scale, samples, what = os.path.abspath(args[0]), int(args[1]), int(args[2]), args[3]
    if "-" in what:
        a, _, st = what.partition(":")
        x, y = map(int, a.split("-"))
        F = range(x, y, int(st or 1))
    else:
        F = [int(x) for x in what.split(",")]
    setup(scale, samples, **kw)
    for f in F:
        p = os.path.join(out, f"{f:04d}.jpg")
        if os.path.exists(p) and os.path.getsize(p) > 5000 and len(args) > 4:
            continue
        t0 = time.time()
        film.frame(f / FPS)
        t1 = time.time()
        SC.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} pose {t1 - t0:.2f} draw {time.time() - t1:.2f}", flush=True)
