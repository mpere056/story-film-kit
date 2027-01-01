"""An example place, a small park, and the parts to build your own: ground, houses, trees, fences, lamps, stalls, flags. Everything is made here in code.
WINTER[0] = True before you build puts snow and icicles on all of it."""
from motion import *

WINTER = [False]
SNOW, GRASS = surf("#EAF0FF", "snow"), surf("#5E9A3E", "fleece", k=.55)
WOODD, WOODL, WOODH = surf("#4E3220", "wood"), surf("#8A5B34", "wood"), surf("#6B432A", "wood", k=-1)
ICE = surf("#BFE4FF", "ice")
BULB = glowmat("#FFC56A", 9)
WARM = glowmat("#FFB04E", 3.2, "window")


def cube(sz, at=(0, 0, 0), rot=(0, 0, 0)):
    x, y, z = [s / 2 for s in sz]
    m = M(at, rot)
    v = [m @ Vector((a * x, b * y, c * z)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [.6] * 8


def snowcap(b, w, d, at, rot=(0, 0, 0), h=.35, seed=0, n=(10, 6, 2)):
    if not WINTER[0]:
        return
    def f(v):
        k = N3.noise(Vector((v.x * .9 + seed, v.y * .9, seed)))
        e = N3.noise(Vector((v.x * 2.1, seed, v.y * 2.1)))
        return Vector((v.x * (1 + .03 * e), v.y * (1 + .04 * k), v.z * (1 + .5 * k) + (.10 * e if v.z > 0 else -.10 * max(0, e))))
    b.add(rbox((w, d, h), h * .48, n), SNOW, M(at, rot), f)


def house(name, w, d, h, wall, roofc, seed, storeys=2):
    """Front faces -Y. Stone foot, plaster, timber frame, lit windows, rows of shingles, a chimney. In winter also snow and icicles."""
    r = random.Random(seed)
    b = Bag()
    st, pl, rf = surf("#7C7A84", "stone"), surf(wall, "plaster"), surf(roofc, "wood", k=1.4)
    b.add(rbox((w + .3, d + .3, 1.3), .12, 3), st, M((0, 0, .65)))
    for i in range(int(w * 1.5)):
        b.add(rbox((r.uniform(.5, .95), .2, r.uniform(.3, .5)), .08, 1), st, M((r.uniform(-w / 2 + .3, w / 2 - .3), -d / 2 - .17, r.uniform(.25, 1.1))))
    b.add(rbox((w, d, h), .05, 3), pl, M((0, 0, h / 2)))
    fy = -d / 2 - .06
    beam = lambda x0, z0, x1, z1, k=.32: b.add(rbox((math.hypot(x1 - x0, z1 - z0) + k * .6, .28, k), .05, (4, 1, 1)), WOODH, M(((x0 + x1) / 2, fy, (z0 + z1) / 2), (0, -math.degrees(math.atan2(z1 - z0, x1 - x0)), 0)))
    fl = (h - 1.3) / storeys
    for s in range(storeys + 1):
        beam(-w / 2, 1.3 + fl * s, w / 2, 1.3 + fl * s, .38)
    nb = max(3, round(w / 2.4))
    for i in range(nb + 1):
        x = -w / 2 + w * i / nb
        beam(x, 1.3, x, h)
        for sx in (-1, 1):
            if i in (0, nb):
                b.add(rbox((.3, .3, h - 1.2), .05, (1, 1, 4)), WOODD, M((math.copysign(w / 2, x) + 0, d / 2 * sx, (h + 1.2) / 2)))
    door = nb // 2
    for s in range(storeys):
        for i in range(nb):
            x, z = -w / 2 + w * (i + .5) / nb, 1.3 + fl * (s + .5)
            if s == 0 and i == door:
                b.add(rbox((1.7, .3, 3.0), .1, (3, 1, 4)), surf("#7A2E24", "paint"), M((x, fy - .05, 1.6)))
                for k in range(3):
                    b.add(rbox((.06, .06, 2.7), .02, 1), WOODD, M((x - .4 + .4 * k, fy - .22, 1.6)))
                b.add(rbox((2.2, .5, .3), .08, 1), WOODD, M((x, fy - .1, 3.25)))
                b.add(ball(.09, 10), surf("#C8A04A", "metal"), M((x + .55, fy - .28, 1.6)))
                continue
            if (i + s + seed) % 4 == 3:
                beam(x - w / nb / 2 + .15, 1.3 + fl * s + .15, x + w / nb / 2 - .15, 1.3 + fl * (s + 1) - .15, .24)
                continue
            ww, wh = w / nb * .52, fl * .52
            b.add(cube((ww, .1, wh), (x, fy + .02, z)), WARM if r.random() < .78 else surf("#30425E", "ice"))
            for sx in (-1, 0, 1):
                b.add(rbox((.12 if sx else .07, .22, wh + .2), .03, 1), WOODL, M((x + sx * ww / 2, fy - .06, z)))
            for sz in (-1, 0, 1):
                b.add(rbox((ww + .2, .22, .12 if sz else .07), .03, 1), WOODL, M((x, fy - .06, z + sz * wh / 2)))
            b.add(rbox((ww + .5, .5, .14), .04, 1), WOODL, M((x, fy - .2, z - wh / 2 - .14)))
            snowcap(b, ww + .4, .42, (x, fy - .24, z - wh / 2 + .0), h=.2, seed=i + s * 3, n=(4, 2, 1))
            shc = surf(("#2F6E68", "#8E2F2A", "#35557E", "#5A6E34")[seed % 4], "paint")
            for sx in (-1, 1):
                b.add(rbox((ww * .42, .1, wh + .15), .03, 1), shc, M((x + sx * (ww * .74), fy - .1, z)))
                for k in range(4):
                    b.add(cube((ww * .34, .05, .05), (x + sx * ww * .74, fy - .17, z - wh * .36 + k * wh * .24)), shc)
    # gable roof, ridge along X
    pitch, ov = math.radians(46), .9
    run = d / 2 + ov
    sl = run / math.cos(pitch)
    zt = h + (d / 2) * math.tan(pitch)
    for sd in (-1, 1):
        b.add(cube((w + 1.4, sl, .2), (0, sd * run / 2, zt - run / 2 * math.tan(pitch)), (-sd * 46, 0, 0)), WOODD)
        rows, cols = int(sl / .62), int((w + 1.4) / .62)
        for i in range(rows):
            for j in range(cols + 1):
                u = (i + .5) / rows * sl
                x = -(w + 1.4) / 2 + (j + (.5 if i % 2 else 0)) * .62
                if abs(x) > w / 2 + .75:
                    continue
                b.add(cube((.58, .80, .10), (x + r.uniform(-.02, .02), sd * u * math.cos(pitch), zt - u * math.sin(pitch) + .20 + r.uniform(-.03, .03)), (-sd * (46 - 5), 0, r.uniform(-3, 3))), rf, smooth=False)
        cv = r.uniform(.62, .8)
        snowcap(b, w + 1.3, sl * cv, (0, sd * (sl * cv / 2) * math.cos(pitch), zt - sl * cv / 2 * math.sin(pitch) + .48), (-sd * 46, 0, 0), .5, seed + sd, (18, 9, 2))
    snowcap(b, w + 1.4, 1.1, (0, 0, zt + .38), h=.5, seed=seed + 5, n=(18, 3, 2))
    for sx in (-1, 1):                                                                                                   # gable ends
        b.add(([Vector((sx * w / 2, -d / 2, h)), Vector((sx * w / 2, d / 2, h)), Vector((sx * w / 2, 0, zt))], [(0, 1, 2) if sx > 0 else (0, 2, 1)], [0] * 3), pl, smooth=False)
        for sd in (-1, 1):
            b.add(rbox((.25, sl, .4), .06, (1, 5, 1)), WOODH, M((sx * (w / 2 + .72), sd * run / 2, zt - run / 2 * math.tan(pitch) + .05), (-sd * 46, 0, 0)))
    ez = zt - run * math.tan(pitch) + .05
    for i in range(int(w * 2.4) if WINTER[0] else 0):
        L = r.uniform(.2, 1.0) ** 1.4
        b.add(tube([(0, 0, 0), (0, 0, -L * .5), (0, 0, -L)], [.075, .045, .005], 6), ICE, M((r.uniform(-w / 2 - .5, w / 2 + .5), -run + .02, ez)))
    cx = r.choice((-1, 1)) * w * .28
    b.add(rbox((1.1, 1.1, 3.0), .06, 2), st, M((cx, d * .16, zt - .2)))
    b.add(rbox((1.35, 1.35, .3), .06, 1), st, M((cx, d * .16, zt + 1.2)))
    snowcap(b, 1.3, 1.3, (cx, d * .16, zt + 1.45), h=.32, seed=seed, n=(3, 3, 1))
    return b.mesh(name)


def put(me, at, yaw=0, k=1.0):
    o = link(bpy.data.objects.new(me.name, me))
    o.location, o.rotation_euler, o.scale = at, (0, 0, math.radians(yaw)), (k,) * 3
    return o


def pine(seed):
    r = random.Random(seed)
    b = Bag()
    gr = [surf(c, "fleece", k=.8) for c in ("#1F4A38", "#2A5C40", "#18403A")]
    b.add(cone(.42, .3, 2.2, 10), WOODD)
    H = 9.0
    for t in range(8):
        z, rad = 1.5 + t * H / 8.6, 3.1 * (1 - t / 8.4) ** .9 + .25
        n = int(8 + rad * 5)
        for i in range(n):
            a = i / n * math.tau + r.uniform(-.1, .1) + t
            L = rad * r.uniform(.82, 1.1)
            c, s = math.cos(a), math.sin(a)
            p = [(c * L * u, s * L * u, z + .75 * (1 - u) - .35 * u * u * L * .5) for u in (0, .35, .7, 1)]
            b.add(tube(p, [.30, .36, .26, .02], 6, .45), r.choice(gr))
            if WINTER[0] and r.random() < .62:
                q = [(x, y, zz + .17) for x, y, zz in p[1:]]
                b.add(tube(q, [.22, .27, .04], 7, .5), SNOW)
    if WINTER[0]:
        b.add(ball(.35, 8, .3, 1, squash=(1, 1, 1.6)), SNOW, M((0, 0, 1.5 + H * .98)))
    return b.mesh("pine")


def lamp():
    b = Bag()
    ir = surf("#23262E", "metal", rough=.45)
    b.add(cone(.42, .30, .5, 12), ir), b.add(cone(.13, .10, 5.2, 10), ir)
    for z in (.7, 2.4, 4.6):
        b.add(ball(.2, 12, squash=(1, 1, .55)), ir, M((0, 0, z)))
    b.add(rbox((.62, .62, .1), .03, 1), ir, M((0, 0, 5.25)))
    b.add(rbox((.40, .40, .75), .06, 1), BULB, M((0, 0, 5.7)))
    for x in (-1, 1):
        for y in (-1, 1):
            b.add(rbox((.07, .07, .85), .02, 1), ir, M((x * .27, y * .27, 5.7)))
    b.add(cone(.5, .1, .42, 4), ir, M((0, 0, 6.1), (0, 0, 45)))
    if WINTER[0]:
        b.add(ball(.42, 12, .15, 3, squash=(1, 1, .45)), SNOW, M((0, 0, 6.38)))
    return b.mesh("lamp")


def stall(seed, c1, c2):
    r = random.Random(seed)
    b = Bag()
    for x in (-2.1, 2.1):
        for y in (-1.1, 1.1):
            b.add(rbox((.2, .2, 3.6 + (.5 if y > 0 else 0)), .04, (1, 1, 3)), WOODL, M((x, y, 1.8 + (.25 if y > 0 else 0))))
    for k in range(5):
        b.add(rbox((4.4, .1, .30), .03, (5, 1, 1)), surf("#8A5B34", "wood", k=-1), M((0, -1.15, .22 + k * .31), (0, r.uniform(-.7, .7), 0)))
    b.add(rbox((4.7, 1.3, .14), .04, (5, 2, 1)), surf("#9A6A3E", "wood", k=-1), M((0, -1.0, 1.75)))
    b.add(cube((4.2, .1, 3.2), (0, 1.15, 1.8)), WOODD)
    n = 10
    for i in range(n):                                                                                                   # striped awning, each stripe sags and ends in a scallop
        x = -2.5 + 5.0 * (i + .5) / n
        m = surf(c1 if i % 2 else c2, "canvas", 1.6)
        def sag(v):
            u = (v.y + 1.75) / 3.5
            return Vector((v.x, v.y, v.z - .22 * math.sin(u * math.pi)))
        b.add(rbox((5.0 / n + .01, 3.5, .07), .03, (1, 8, 1)), m, M((x, -.35, 4.0), (17, 0, 0)), sag, tone=.2)
        b.add(ball(.26, 12, squash=(1, .16, 1.1)), m, M((x, -2.03, 3.42)), tone=.2)
    snowcap(b, 4.9, 2.2, (0, .45, 4.42), (17, 0, 0), .34, seed)
    for i in range(16):                                                                                                  # goods: jars, buns, boxes
        x = -1.95 + .26 * i
        if r.random() < .5:
            b.add(cone(.12, .12, .3, 10), surf(r.choice(("#B5262A", "#D9912A", "#7A3E8A", "#3E7A4A")), "ice"), M((x, -1.2 + r.uniform(-.2, .3), 1.82)))
            b.add(cone(.13, .13, .06, 10), WOODL, M((x, -1.2, 2.12)))
        else:
            b.add(ball(.17, 10, .1, i, squash=(1, 1, .7)), surf(r.choice(("#C98A45", "#B8712E", "#E0B070")), "leather"), M((x, -1.2 + r.uniform(-.2, .3), 1.93)))
    for x in (-1.4, 0, 1.4):
        b.add(ball(.14, 10), BULB, M((x, -1.6, 3.2)))
    return b.mesh("stall")


def tree(seed, col="#4E8A34"):
    """A round leafy tree."""
    r, b = random.Random(seed), Bag()
    b.add(cone(.45, .30, 4.2, 12), WOODL, M((0, 0, 0)))
    gr = [surf(c, "fleece", k=.7) for c in (col, "#5F9A3C", "#417A32")]
    for i in range(16):
        a, h = i * 2.39996, r.uniform(0, 1)
        d = 1.75 * math.sqrt(1 - (h - .35) ** 2)
        b.add(ball(r.uniform(1.0, 1.5), 16, .22, i + seed, 2.0), gr[i % 3], M((math.cos(a) * d, math.sin(a) * d, 4.3 + h * 3.0)))
    b.add(ball(2.2, 18, .2, seed), gr[0], M((0, 0, 5.6)))
    return b.mesh("tree")


def field(xs, ys, seed=3, banks=(), path=None, steps=(), mat=None):
    """Ground on a grid: soft swells, small ripples, trodden paths with banks, footprints. banks = [(x at y, how wide)]; steps = [(x, y, yaw, size)]."""
    X, Y = np.meshgrid(xs, ys)
    Z = np.zeros_like(X)
    rng = np.random.default_rng(seed)
    for n, f, a in ((26, .5, .035), (24, 3.2, .010), (18, 7, .004)):
        for _ in range(n):
            kx, ky, p = rng.normal(0, f), rng.normal(0, f), rng.uniform(0, 6.3)
            Z += a * np.sin(kx * X + ky * Y + p)
    for fx, w in banks:                                             # a path trodden into it, with a soft bank each side
        d = np.abs(X - fx(Y))
        Z += -.16 * np.exp(-(d / w) ** 6) + .20 * np.exp(-((d - w * 1.18) / .5) ** 2) * (1 + .3 * np.sin(Y * 1.1 + X))
    for x, y, yaw, s in steps:
        c, sn = math.cos(yaw), math.sin(yaw)
        m = (np.abs(X - x) < 1.6 * s) & (np.abs(Y - y) < 1.6 * s)
        u, v = (X[m] - x) * c + (Y[m] - y) * sn, -(X[m] - x) * sn + (Y[m] - y) * c
        q = (np.abs(u) / (.40 * s)) ** 4 + (np.abs(v) / (.60 * s)) ** 4
        Z[m] += -.17 * np.exp(-q) + .06 * np.exp(-(q - 1.6) ** 2)
    ny, nx = X.shape
    idx = np.arange(nx * ny).reshape(ny, nx)
    f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("ground")
    me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], f.tolist())
    me.materials.append(mat or (SNOW if WINTER[0] else GRASS))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return link(bpy.data.objects.new("ground", me))


FLAGS = ("#C43A32", "#E8B040", "#2F7A72", "#EDE2CC", "#D9731E")


def bunting(a, c, sag=1.8, bulbs=False, n=22, cols=FLAGS):
    a, c, b = Vector(a), Vector(c), Bag()
    P = lambda u: a.lerp(c, u) - Vector((0, 0, sag * 4 * u * (1 - u)))
    d = (c - a).normalized()
    b.add(tube([P(i / 30) for i in range(31)], .035, 5), WOODD)
    r = random.Random(n)
    for i in range(n):
        p = P((i + .7) / (n + .4))
        if bulbs:
            b.add(ball(.15, 10, squash=(1, 1, 1.25)), BULB, M(p - Vector((0, 0, .22)))), b.add(cone(.07, .07, .14, 6), WOODD, M(p - Vector((0, 0, .12))))
        else:
            w, t, s = .42, r.uniform(-.25, .25), Vector((-d.y, d.x, 0))
            b.add(([p - d * w, p + d * w, p + d * w * .5 + s * t * .5 - Vector((0, 0, .62)), p + s * t - Vector((0, 0, 1.12)), p - d * w * .5 + s * t * .5 - Vector((0, 0, .62))], [(0, 1, 2, 3, 4)], [0] * 5), surf(cols[i % len(cols)], "canvas", 1.4), smooth=False, tone=.2)
    return b.obj("bunting")


def picket(a, c, seed=1, col="#E9E1CF", h=1.9):
    """A picket fence."""
    a, c, b, r = Vector((*a, 0)), Vector((*c, 0)), Bag(), random.Random(seed)
    L, d = (c - a).length, (c - a).normalized()
    yaw, wd = math.degrees(math.atan2(d.y, d.x)), surf(col, "wood", k=1.4)
    for z in (.55, 1.35):
        b.add(rbox((L, .10, .18), .03, (8, 1, 1)), wd, M(a + d * L / 2 + Vector((0, 0, z)), (0, 0, yaw)))
    k = int(L / .62)
    for i in range(k + 1):
        p, hh = a + d * (L * i / k), h * r.uniform(.94, 1.06)
        mx = M(p, (0, r.uniform(-3, 3), yaw))
        b.add(rbox((.36, .12, hh), .03, (1, 1, 3)), wd, mx @ M((0, -.09, hh / 2)), tone=r.random() * .5)
        b.add(rbox((.26, .12, .26), .03, 1), wd, mx @ M((0, -.09, hh), (0, 45, 0)), tone=.2)
        if WINTER[0]:
            b.add(ball(.24, 10, .15, i, squash=(1, .8, .55)), SNOW, mx @ M((0, -.08, hh + .17)))
    return b.obj("picket")


def lampset(L):
    l = lamp()
    for x, y in L:
        put(l, (x, y, 0), 20 * x)
        lamp_("POINT", "#FFB45A", 420, (x, y, 5.7), size=.3)


def park():
    """Free floor: x -7 to 7, y -10 to 6. Behind it a fence, two houses, trees; flags across at y = 5."""
    path = lambda y: 1.2 * np.sin((y + 4) * .10)
    field(np.concatenate([np.linspace(-120, -15, 26), np.linspace(-14.5, 14.5, 160), np.linspace(15, 120, 26)]), np.concatenate([np.linspace(-44, -19, 10), np.linspace(-18.5, 14, 170), np.linspace(15, 170, 40)]), 9)
    H = [house("hA", 9, 7, 7.2, "#EAD8B0", "#8A4030", 21), house("hB", 7.5, 7, 8.2, "#9CC0C4", "#4A5470", 22)]
    for h, x, y, yaw, k in ((0, -13.0, 15, 28, 1), (1, 13.5, 14, -30, 1), (1, -23, 27, 36, 1.05), (0, 23, 26, -36, 1.05)):
        put(H[h], (x, y, 0), yaw, k)
    P = [tree(1), tree(5), pine(2)]
    for i, (x, y, k) in enumerate(((-7.2, 13, .95), (7.6, 14.5, 1.0), (-1.6, 24, 1.15), (4.4, 30, 1.3), (-9, 34, 1.4), (12, 38, 1.5), (-19, 40, 1.7), (22, 42, 1.7), (-31, 30, 1.6), (33, 30, 1.6), (0, 48, 1.8), (-12, 54, 2.0), (13, 56, 2.0))):
        put(P[i % 3], (x, y, -.1), i * 67, k)
    picket((-15, 8.2), (-2.4, 8.2), 1), picket((2.4, 8.2), (15, 8.2), 2)
    lampset([(-6.4, 7.0), (6.6, 7.2)])
    bunting((-13, 5, 11.6), (13.6, 5.5, 12.2), 2.4)


def lights(sun, col, e, sky_, fill_col, fill, warm=("#FFE0B8", 260), rim=("#9CC4FF", 900)):
    """Sun, a painted sky, and two soft lights that follow whoever the shot is about. Returns a function place(at, k) to move them."""
    s = lamp_("SUN", col, e)
    aim(s, sun, (0, 0, 0))
    sky(sky_, fill_col, fill)
    a, b = lamp_("AREA", warm[0], warm[1], size=5), lamp_("AREA", rim[0], rim[1], size=4)
    def place(at, k=1.0, side=1):
        x, y, z = at
        aim(a, (x - 4 * side * k, y - 9 * k, z + 2.5 * k), at), aim(b, (x - 7 * side * k, y + 6 * k, z + 6 * k), at)
        a.data.energy, b.data.energy = warm[1] * k * k, rim[1] * k * k
    place((0, 0, 4))
    return place
