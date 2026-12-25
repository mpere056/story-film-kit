"""Main characters. One body, one set of pose() words (body.REST); clothes, hat, hair and extras are chosen by name, and soft things swing.
p = Person("ann", "girl", coat="puffer", col="#2F78C8", ...). Everyone faces -Y, feet at 0, about 6.6 units tall."""
from fur import *
from body import *

KIT = os.path.dirname(os.path.abspath(__file__))
FURS = {}


def trim(col, dark=None):
    if (col, dark) not in FURS:
        c = lin(col)
        FURS[col, dark] = furmat(dark or "#%02X%02X%02X" % tuple(int(255 * (x * .42) ** (1 / 2.2)) for x in c), col, "trim " + col, .7)
    return FURS[col, dark]


def furball(parent, col, r, at=(0, 0, 0), n=2600, long_=None, squash=(1, 1, 1), seed=1, dark=None, curl=.15, thick=.011):
    o = Bag().add(ball(r * .72, 16, squash=squash), surf(col, "fleece")).obj("pomcore", parent, at)
    fur(o, parent, trim(col, dark), n * 4, long_ or r * .55, int(n / 3), lift=.95, bunch=.30, thick=thick * .50, droop=.10, seed=seed, curl=.45, seg=6)
    return o


def furband(parent, size, at, col, n=3000, long_=.16, seed=1, r=.12, dark=None, rot=(0, 0, 0)):
    """Sheepskin round a cuff or a brim: small woolly knobs, with a short fuzz on top."""
    b = Bag().add(rbox(size, r, (4, 4, 2)), surf(col, "fleece"))
    lumps(b, size, int(36 * (size[0] * size[1] + size[1] * size[2] + size[0] * size[2]) * 2), surf(col, "fleece"), (.075, .125), seed)
    return b.obj("band", parent, at, rot)


def coils(parent, col, spots, seed=1, r=.085, long_=.30, thick=.030):
    """Tight curls: short springs standing on the surface. spots = [(point, outward direction)]."""
    rng, b = random.Random(seed), Bag()
    m = [surf(c, "hair", rough=.62) for c in (col, "#%02X%02X%02X" % tuple(min(255, int(255 * (x * 1.9 + .012) ** (1 / 2.2))) for x in lin(col)))]
    for i, (p, d) in enumerate(spots):
        d = (d + Vector([rng.gauss(0, .22) for _ in range(3)])).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        n, turns, a0, L = 15, rng.uniform(1.5, 2.3), rng.uniform(0, 6.3), long_ * rng.uniform(.7, 1.2)
        pts = []
        for j in range(n):
            t = j / (n - 1)
            a, q = a0 + turns * math.tau * t, r * (1 - .25 * t) * rng.uniform(.95, 1.05)
            pts.append(p + d * (L * t - .05) + (u * math.cos(a) + v * math.sin(a)) * q)
        b.add(tube(pts, [thick * (1 - .45 * j / (n - 1)) for j in range(n)], 6), m[i % 3 == 0], tone=rng.random() * .5)
    return b.obj("coils", parent)


class Chain:
    """Something that hangs and swings: a plait, a scarf end, a cord. Mesh made along -Z from its root, bent every picture along simulated points."""

    def __init__(self, person, node, at, bag, long_, n=7, rad=.12, stiff=0.0, rest=(0, 0, -1), drag=3.0, grav=30.0, side=(1, 0, 0)):
        self.P, self.node, self.at, self.n, self.long, self.rad = person, node, Vector(at), n, long_, rad
        self.stiff, self.rdir, self.drag, self.grav, self.side = stiff, Vector(rest).normalized(), drag, grav, Vector(side)
        bag.rest = True
        self.o = bag.obj("chain " + person.name)
        me = self.o.data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        self.co = co.reshape(-1, 3).astype(float)
        self.o.shape_key_add(name="now"), self.o.shape_key_add(name="next")
        self.o.data.shape_keys.key_blocks["next"].value = 0

    def bend(self, pts, side):
        """pts: n+1 points in the world; side: the direction of the mesh's own X."""
        p = np.array(pts)
        s = np.clip(-self.co[:, 2] / self.long, -.02, 1.02) * (len(p) - 1)
        i = np.clip(s.astype(int), 0, len(p) - 2)
        u = (s - i)[:, None]
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        C_ = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
        T_ = unit(.5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * u + 3 * (3 * b - a - 3 * c + d) * u * u))
        X = np.tile(np.array(side), (len(C_), 1))
        X = unit(X - T_ * (X * T_).sum(1)[:, None])
        Y = np.cross(-T_, X)
        return C_ + X * self.co[:, :1] + Y * self.co[:, 1:2]


def scarf_end(col, cols, w=.52, long_=1.7, fringe=True):
    b = Bag()
    kn = surf(col, "knit", rest=True)
    b.add(rbox((w, .15, long_), .07, (4, 1, 14)), kn, M((0, 0, -long_ / 2)), folds(.02, 3, 4), tone=.15)
    for z, c in cols:
        b.add(rbox((w * 1.03, .165, .17), .07, (4, 1, 2)), surf(c, "knit", rest=True), M((0, 0, -long_ * z)), folds(.02, 3, 4), tone=.3)
    if fringe:
        for i in range(8):
            x = -w / 2 + w * (i + .5) / 8
            b.add(tube([(x, 0, -long_ + .04), (x * 1.05, .01, -long_ - .13), (x * 1.12, 0, -long_ - .28)], [.035, .032, .012], 6), surf(col, "knit", k=2, rest=True), tone=random.random())
    return b, long_ + .28


def plait(col, tie, long_=2.0, r=.20):
    b = Bag()
    h = surf(col, "hair", rest=True)
    n = 80
    for k in range(3):                                      # three strands crossing over and under
        pts = []
        for i in range(n + 1):
            t = i / n
            a = t * long_ / .52 * math.tau / 1.5 + k * math.tau / 3
            fat = min(1, .55 + t * 3) * (1 - .30 * t)
            pts.append(Vector((math.sin(a) * r * .82 * fat, math.sin(2 * a) * r * .45 * fat, -t * long_ * .86)))
        b.add(tube(pts, [r * .66 * min(1, .55 + i / n * 3) * (1 - .30 * i / n) for i in range(n + 1)], 8, .85, up=Vector((0, 1, 0))), h, tone=.15 + .25 * k)
    z = -long_ * .86
    b.add(rbox((.30, .28, .15), .07, 2), surf(tie, "knit", k=2, rest=True), M((0, 0, z)))
    for s in (-1, 1):
        b.add(ball(.13, 10, .1, squash=(1.25, .45, .8)), surf(tie, "canvas", 2, rest=True), M((s * .16, -.13, z), (0, s * 22, 0)))
    for i in range(12):
        a = i / 12 * math.tau
        x, y = math.cos(a), math.sin(a)
        b.add(tube([(x * .09, y * .08, z - .04), (x * .16, y * .14, z - .20), (x * .07 * (1 + i % 3), y * .08, z - .40 - .05 * (i % 3))], [.055, .06, .006], 6), h, tone=random.random())
    return b, long_ + .1


class Person:
    LEG = 2.0

    def __init__(self, name, look, coat="wool", col="#8E8E96", trousers="#3A3F52", tkind="cord", skin="#F0BE98", hat="bobble", hatcol="#C22A2A", hatband="#F2F2F2", pom="#F6F2EA", hair="#4A2A18", hairdo="short",
                 mitt="#B5262A", mittcuff="#F2F2F2", boot="#4A2C1A", bootfur="#EFE3CC", scarf=None, scarfcols=(), fluff=None, buttons="#C8A04A", zipc="#F2D24A", skirt=True, big=0.0, extras=(), plaits=None, seed=1, apron=None, wide=1.0):
        self.name, self.look, self.wide = name, look, wide
        self.chains, self.static, self.big = [], [], big
        q = 10
        self.root = pivot(name)
        self.hip = pivot("hip", (0, 0, self.LEG), self.root)
        self.tor = pivot("tor", (0, 0, 0), self.hip)
        kind = {"wool": "canvas", "canvas": "canvas", "puffer": "canvas"}[coat]
        cloth = surf(col, kind, k=.9 if coat != "puffer" else .6, rough=.42 if coat == "puffer" else None)
        thread = surf("#E9D7A8", "plain")
        dark = surf("#%02X%02X%02X" % tuple(int(255 * (x * .45) ** (1 / 2.2)) for x in lin(col)), kind)
        met = surf(buttons, "metal")
        hr = surf(hair, "hair")
        # ---------------- body
        b = Bag()
        if coat == "puffer":
            for i in range(4):                                       # fat quilted rings, pinched at the seams
                k = (1.0, 1.03, 1.02, .98)[i]
                def puff(v, i=i):
                    n = N3.noise(Vector((v.x * 2.6, v.y * 2.6, v.z * 2 + i * 3 + seed)))
                    pin = 1 - abs(v.z) / .29
                    d = Vector((v.x, v.y, 0)).normalized() * (.045 * n - .05 * (1 - pin) * max(0, N3.noise(Vector((v.x * 7, v.y * 7, i)))))
                    return v + d
                b.add(rbox((2.10 * k, 1.20 * k, .57), .21, (12, 7, 4)), cloth, M((0, 0, .24 + .505 * i)), puff, tone=.1 + .1 * (i % 2))
            b.add(rbox((1.9, 1.0, 1.9), .1, 3), dark, M((0, 0, 1.0)))
            b.add(rbox((.17, .07, 1.98), .03, (1, 1, 6)), dark, M((0, -.615, 1.0)))
            for i in range(30):
                for s in (-1, 1):
                    b.add(rbox((.045, .035, .038), .01, 1), surf(zipc, "metal"), M((s * .028, -.655, .08 + .063 * i + (.03 if s > 0 else 0))))
            b.add(rbox((.09, .05, .20), .03, 1), surf(zipc, "metal"), M((0, -.70, 1.80)))
            b.add(rbox((.10, .06, .24), .03, 1), surf(mitt, "leather"), M((0, -.715, 1.60)))
            for s in (-1, 1):                                          # slanting pockets with a bright edge
                b.add(rbox((.09, .07, .52), .03, (1, 1, 3)), surf(zipc, "canvas", 2), M((s * .66, -.655, .50), (0, s * 16, 0)))
            b.add(rbox((.34, .04, .24), .02, 1), surf("#F2EFE6", "canvas", 2), M((.58, -.655, 1.42)))          # a sewn-on badge
            b.add(ball(.085, 10, squash=(1, .3, 1)), surf(mitt, "paint"), M((.58, -.685, 1.42)))
        else:
            b.add(rbox((2.04, 1.06, 1.98), .13, (q, 6, q)), cloth, M((0, 0, 1.0)), folds(.04, 2.4, seed), tone=.1)
            b.add(rbox((2.11, 1.13, .46), .10, (8, 5, 3)), cloth, M((0, 0, 1.79)), folds(.02, 2.6, 7), tone=.7)
            for y in (-.578, .578):
                stitches(b, (-1.0, y, 1.60), (1.0, y, 1.60), 26, thread)
            b.add(rbox((.46, .07, 1.92), .03, (2, 1, 8)), cloth, M((.10, -.565, .98)), folds(.012, 3, 3), tone=.55)
            stitches(b, (.29, -.606, .06), (.29, -.606, 1.88), 24, thread)
            for z in (.32, .80, 1.28):                                  # big buttons with four holes
                for x in (0.10,):
                    b.add(cone(.115, .10, .07, 18), met, M((x, -.60, z), (90, 0, 0)))
                    for dx in (-.03, .03):
                        for dz in (-.03, .03):
                            b.add(ball(.014, 6), dark, M((x + dx, -.672, z + dz)))
            for s in (-1, 1):
                b.add(rbox((.54, .12, .56), .05, (3, 1, 3)), cloth, M((s * .66, -.545, .40)), folds(.02, 3, 5 + s), tone=.35)
                b.add(rbox((.60, .13, .20), .05, (3, 1, 1)), cloth, M((s * .66, -.565, .66), (4, 0, 0)), tone=.85)
                stitches(b, (s * .66 - .26, -.640, .585), (s * .66 + .26, -.640, .585), 7, thread)
                stitches(b, (s * .66 - .24, -.612, .16), (s * .66 + .24, -.612, .16), 7, thread)
            b.add(rbox((1.25, .06, .22), .03, (4, 1, 1)), cloth, M((0, .555, .62)), tone=.8)
            for x in (-.5, .5):
                b.add(ball(.075, 12, squash=(1, .5, 1)), met, M((x, .60, .62)))
        if apron:
            ap = surf(apron, "canvas")
            b.add(rbox((1.5, .08, 1.75), .03, (6, 1, 8)), ap, M((0, -.63, .82)), folds(.03, 2.4, 9), tone=.1)
            for s in (-1, 1):
                b.add(tube([(s * .62, -.62, 1.66), (s * .66, -.60, 1.95), (s * .60, -.40, 2.10)], .06, 6, .4), ap)
            b.add(rbox((.8, .07, .45), .03, (3, 1, 2)), ap, M((0, -.675, .55)), tone=.7)
            stitches(b, (-.36, -.72, .75), (.36, -.72, .75), 9, surf("#C22A2A", "plain"))
        # ---------------- neck
        if scarf:
            kn = surf(scarf, "knit")
            ring(b, 1.50, 1.30, .46, 2.00, .22, kn, .85, .10, 1), ring(b, 1.34, 1.18, .44, 2.20, .20, kn, .85, .10, 4)
            for a, c in enumerate([c for _, c in scarfcols][:2]):       # stripes woven into it
                pts = [p + Vector((0, 0, .10 * N3.noise(p * 1.7 + Vector((1, 0, 0))))) for p in rrect(1.50, 1.30, .46, 2.0)]
                for i in range(2 + a, len(pts) - 1, 7):
                    d = (pts[i + 1] - pts[i]).normalized()
                    b.add(tube([pts[i] - d * .06, pts[i] + d * .06], .238, 12, .85), surf(c, "knit"), tone=.2)
            b.add(rbox((.50, .34, .36), .13, 3), kn, M((-.42, -.80, 1.98), (10, 8, 12)), folds(.03, 4, 2), tone=.4)     # the knot
        elif coat == "puffer":
            ring(b, 1.50, 1.22, .44, 2.03, .23, cloth, .95, .04, 1), ring(b, 1.38, 1.14, .42, 2.24, .19, cloth, .95, .04, 3)
        else:
            for s in (-1, 1):                                           # a turned-down collar
                b.add(rbox((.86, .16, .40), .06, (4, 1, 3)), cloth, M((s * .46, -.60, 1.96), (24, 0, s * 9)), folds(.02, 3, s), tone=.8)
            ring(b, 1.36, 1.10, .42, 2.05, .19, cloth, .9, .04, 1)
        b.obj("coat", self.tor)
        if scarf:
            bg, L = scarf_end(scarf, scarfcols)
            self.chains.append(Chain(self, "T", (-.46, -.86, 1.86), bg, L, 6, .14, stiff=.0, drag=4.6, grav=42))
            bg, L = scarf_end(scarf, scarfcols, .46, 1.1)
            self.chains.append(Chain(self, "T", (-.30, -.96, 1.84), bg, L, 5, .20, drag=4.6, grav=42))
        # ---------------- the coat's skirt
        self.skirt = None
        if skirt:
            b = Bag()
            path = rrect(2.08 + big, 1.10 + big, .18, 0, 4)
            rows, seg = 9, len(path)
            vs, fs, w = [], [], []
            LN = .78 + big * .9
            for side in (1, .95):
                for j in range(rows + 1):
                    t = j / rows
                    for i, p in enumerate(path):
                        fl = 1 + (.10 + .06 * math.sin(i * 1.9 + seed)) * t
                        vs.append(Vector((p.x * fl * side, p.y * (1 + .30 * t) * side, .12 - (LN + .12) * t + .03 * N3.noise(p * 2 + Vector((0, 0, seed)))))), w.append(1.0 if j in (0, rows) else 0.0)
            off = (rows + 1) * seg
            for k in (0, 1):
                for j in range(rows):
                    for i in range(seg):
                        f = (k * off + j * seg + i, k * off + (j + 1) * seg + i, k * off + (j + 1) * seg + (i + 1) % seg, k * off + j * seg + (i + 1) % seg)
                        fs.append(f if k == 0 else f[::-1])
            for i in range(seg):
                a, c = rows * seg + i, rows * seg + (i + 1) % seg
                fs.append((a, a + off, c + off, c))
            b.add((vs, fs, w), cloth, tone=.15)
            hem = [vs[rows * seg + i] for i in range(seg)]
            hem.append(hem[0])
            b.add(tube([p + Vector((0, 0, .03)) for p in hem], .065, 8, 1.3, caps=False), dark if coat != "puffer" else cloth, tone=.6)
            up = [v.lerp(vs[(rows - 2) * seg + i], .55) * 1.012 for i, v in enumerate(hem[:-1])]
            for a, c in zip(up, up[1:] + up[:1]):
                stitches(b, a, c, max(1, int((a - c).length / .11)), thread)
            self.skirt = Soft(b.obj("skirt", self.tor), .10, -LN)
        # ---------------- arms
        self.arm = {}
        mt = surf(mitt, "knit" if coat != "puffer" else "canvas", 1.3)
        mc = surf(mittcuff, "knit", 1.3)
        for s, sx in (("L", 1), ("R", -1)):
            p = self.arm[s] = pivot("arm" + s, (sx * (1.52 + big * .3), 0, 1.74), self.tor)
            b = Bag()
            if coat == "puffer":
                for i in range(3):
                    b.add(rbox((1.04 - .03 * i, 1.06 - .03 * i, .56), .21, (6, 6, 4)), cloth, M((0, 0, -.02 - .48 * i)), lambda v, i=i: v + Vector((v.x, v.y, 0)).normalized() * .05 * N3.noise(Vector((v.x * 3, v.y * 3, i * 4 + sx + v.z * 2))), tone=.1 + .1 * (i % 2))
                b.add(rbox((.90, .92, 1.5), .1, 3), dark, M((0, 0, -.52)))
            else:
                b.add(rbox((.98 + big * .4, 1.0 + big * .4, 1.46 + big * .5), .13, (5, 5, q)), cloth, M((0, 0, -.52 - big * .2)), folds(.055, 2.9, 11 + sx), tone=.2)
                z = -1.16 - big * .45
                b.add(rbox((1.06 + big * .5, 1.08 + big * .5, .30), .10, (5, 5, 2)), cloth, M((0, 0, z)), folds(.03, 3, 5), tone=.85)      # a turned-back cuff
                for y in (-1, 1):
                    stitches(b, (-.42, y * (.555 + big * .25), z + .08), (.42, y * (.555 + big * .25), z + .08), 9, thread)
            zc = -1.34 - big * .55
            for i in range(9):                                          # a ribbed wrist
                a = i / 9 * math.tau
            b.add(rbox((.86, .86, .34), .12, (4, 4, 2)), mc, M((0, 0, zc)), tone=.2)
            b.add(rbox((.94, .94, .14), .06, (3, 3, 1)), mt, M((0, 0, zc - .14)), tone=.7)
            b.add(rbox((.86, .72, .86), .27, (5, 5, 5)), mt, M((0, -.02, zc - .60)), folds(.025, 3, 6 + sx), tone=.15)
            b.add(rbox((.30, .34, .56), .14, (2, 2, 3)), mt, M((-sx * .46, -.16, zc - .46), (12, sx * 28, 0)), tone=.4)
            stitches(b, (-.30, -.385, zc - .38), (.30, -.385, zc - .38), 6, mc, .016), stitches(b, (-.22, -.385, zc - .55), (.22, -.385, zc - .55), 5, mc, .016)
            b.obj("sleeve" + s, p)
            self.tip = zc - .65
        # ---------------- legs
        self.leg, self.foot = {}, {}
        cord, boo = surf(trousers, tkind), surf(boot, "leather", worn="#8A5A38")
        for s, sx in (("L", 1), ("R", -1)):
            p = self.leg[s] = pivot("leg" + s, (sx * .51, 0, 0), self.hip)
            b = Bag()
            b.add(rbox((.95, .98, 1.40), .12, (4, 4, q)), cord, M((0, 0, -.68)), folds(.04, 3, 21 + sx), tone=.2)
            if sx > 0:
                b.add(rbox((.60, .06, .52), .03, (3, 1, 3)), surf(mitt, "canvas"), M((.02, -.515, -.72), (0, 6, 0)), folds(.012, 4, 3), tone=.3)
                for a_, b_ in (((-.29, -.96), (.31, -1.0)), ((-.26, -.45), (.34, -.50)), ((-.29, -.96), (-.26, -.45)), ((.32, -1.0), (.34, -.50))):
                    stitches(b, (a_[0], -.548, a_[1]), (b_[0], -.548, b_[1]), 6, thread)
            b.obj("trouser" + s, p)
            f = self.foot[s] = pivot("foot" + s, (0, .05, -1.42), p)
            b = Bag()
            b.add(rbox((.99, 1.02, .40), .13, (3, 3, 2)), boo, M((0, -.03, -.02)), folds(.03, 3, 30 + sx), tone=.2)
            b.add(rbox((.99, 1.30, .36), .15, (3, 5, 2)), boo, M((0, -.15, -.32)), folds(.02, 3, 33 + sx), tone=.1)
            b.add(rbox((1.05, 1.38, .15), .05, (2, 3, 1)), surf("#2A1C14", "leather"), M((0, -.15, -.505)), tone=.5)
            b.add(rbox((1.02, .44, .22), .10, (3, 2, 1)), surf(boot, "leather", worn="#A87A4E", k=1.5), M((0, -.60, -.35)), tone=.2)
            for i in range(3):
                z, y = .04 - .13 * i, -.56 - .05 * i
                b.add(tube([(-.26, y, z), (0, y - .05, z - .07), (.26, y, z - .02)], .032, 6), thread, tone=.1), b.add(tube([(.26, y, z), (0, y - .06, z - .06), (-.26, y, z - .02)], .032, 6), thread, tone=.1)
            b.obj("boot" + s, f)
            furband(f, (1.06, 1.08, .20), (0, 0, .20), bootfur, 1500, .15, 8 + sx)
        # ---------------- head
        self.neck = pivot("neck", (0, 0, 2.06), self.tor)
        self.H = H = 1.42
        sk = self.skin = surf(skin, "skin", name=f"skin {name}")
        Bag().add(rbox((H, H * .94, H * .95), .24, (6, 6, 6)), sk, M((0, 0, .16 + H * .475)), tone=.0).obj("head", self.neck)
        self.img = facemat(sk, H)
        self.hatp = pivot("hatp", (0, 0, 1.22), self.neck)
        self.bare = not hat
        self._hair(hairdo, hr, hair, seed)
        self._hat(hat, hatcol, hatband, pom, col, seed)
        if plaits:
            for sx in (-1, 1):
                bg, L = plait(hair, plaits)
                self.chains.append(Chain(self, "N", (sx * .80, -.12, .52), bg, L, 7, .17, drag=2.6))
        for e in extras:
            getattr(self, "_" + e)()
        self.pose({})

    # ---------------- hair
    def _hair(self, do, hr, hair, seed):
        rng = random.Random(seed)
        b, zf = Bag(), 1.24
        L = lambda pts, r: lock(b, pts, r, hr)
        if do in ("short", "tidy", "swept"):
            side = 1 if do != "swept" else -1
            F = ((-.62, -.70, .22), (-.50, -.42, .34), (-.36, -.16, .26), (-.20, -.04, .38), (-.02, .20, .30), (.14, .36, .40), (.30, .50, .26), (.44, .66, .34), (.60, .72, .22))
            for x, tip, drop in F:
                x, tip = x * side, tip * side
                L([(x, -.52, zf + .12), (x * .98, -.78, zf + .10), ((x + tip) / 2, -.84, zf - drop * .4), (tip, -.735, zf - drop)], rng.uniform(.11, .16))
        if do == "ginger":                                          # a long parted fringe
            for s in (-1, 1):
                for i in range(6):
                    x = s * (.04 + .11 * i)
                    L([(x * .6, -.5, zf + .15), (x * 1.1, -.80, zf + .06), (x * 1.35 + s * .10, -.84, zf - .16 - .02 * i), (s * (.30 + .09 * i), -.75, zf - .30 - .07 * i)], rng.uniform(.10, .15))
        if do == "part":
            for i in range(9):
                t = i / 8
                L([(-.35 + .3 * t, -.5, zf + .2), (-.45 + .95 * t, -.80, zf + .08), (-.62 + 1.25 * t, -.84, zf - .08), (-.72 + 1.45 * t, -.74, zf - .18 - .22 * abs(t - .3))], rng.uniform(.10, .15))
        if do != "puffs":
            for r_, (z0, dr) in enumerate(((zf - .02, .5), (zf - .34, .5))):
                for i in range(7):
                    x = -.62 + .205 * i + (.1 if r_ else 0)
                    L([(x, .5, z0 + .1), (x, .74, z0 + .05), (x * 1.02, .86, z0 - dr * .5), (x + rng.uniform(-.1, .1), .74 + rng.uniform(0, .08), z0 - dr)], rng.uniform(.15, .19))
            for sx in (-1, 1):
                for i in range(5):
                    y = -.50 + .24 * i
                    dn = (.42 if i < 2 else .5) if do in ("short", "swept", "tidy") else .85
                    L([(sx * .55, y, zf + .1), (sx * .77, y, zf), (sx * .82, y + .03, zf - dn * .5), (sx * .72, y + rng.uniform(-.05, .06), zf - dn)], .14, )
        else:                                                       # tight curls: a cap of them, and two big puffs
            rb = lambda m: ([Vector(v.co) for v in m.vertices], [Vector(v.normal) for v in m.vertices])
            sc = surf("#120B08", "hair", rough=.8)
            Bag().add(rbox((1.50, 1.44, .56), .25, (6, 6, 3)), sc).obj("cap", self.neck, (0, .06, 1.30))
            grid = []
            for i in range(620):                                    # curls over the top, sides and back of her head
                q = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
                ax = max(range(3), key=lambda k: abs(q[k]))
                q = q / abs(q[ax])
                pt = Vector((q.x * .76, .05 + q.y * .73, 1.22 + q.z * .36))
                if q.y < -.95 and q.z < .15 or q.z < -.98 and q.y < .5:
                    continue
                grid.append((pt, Vector((q.x * .6, q.y * .6, q.z + .3)).normalized()))
            coils(self.neck, hair, grid, seed)
            for s in (-1, 1):
                g = pivot("puff", (s * .80, .12, 1.62), self.neck)
                Bag().add(ball(.44, 16), sc).obj("puffcore", g)
                fib = [Vector((math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z)) for i in range(330) for z in [1 - 2 * (i + .5) / 330]]
                coils(g, hair, [(d * .42, d) for d in fib], seed + 7 + s, .095, .34, .034)
                Bag().add(tube([(math.cos(a) * .33, math.sin(a) * .33, 0) for a in np.linspace(0, math.tau, 17)], .10, 8, caps=False), surf("#E8B040", "knit", 2)).obj("tie", g, (-s * .36, 0, -.32), (0, s * 48, 0))
                self.puff = getattr(self, "puff", []) + [(g, s)]
        if do == "bun":
            pass
        b.obj("hair", self.neck) if b.v else None
        if do == "part" and self.bare:
            q = Bag()
            q.add(rbox((1.50, 1.44, .50), .24, (6, 6, 3)), hr, M((0, -.26, -.24)), tone=.1)
            for i in range(16):                                     # combed back from the parting to the bun
                x = -.70 + 1.4 * i / 15
                lock(q, [(x, -1.02, -.12), (x * .98, -.75, .05), (x * .7, -.35, .10), (x * .25, .0, .12)], .12, hr)
            for i in range(26):
                a = i / 26 * math.tau
                lock(q, [(0, 0, -.1), (.42 * math.cos(a), .42 * math.sin(a), .1), (.40 * math.cos(a + .8), .40 * math.sin(a + .8), .42), (.05 * math.cos(a + 1.4), .05 * math.sin(a + 1.4), .56)], .13, hr)
            q.obj("bun", self.neck, (0, .30, 1.42))

    # ---------------- hats
    def _hat(self, hat, col, band, pom, coat, seed):
        b = Bag()
        if hat == "bobble":
            m = surf(col, "knit", .8)
            def ribs(v):                                            # real ribs, not only painted ones
                a = math.atan2(v.y, v.x)
                r = 1 + .022 * math.cos(a * 30)
                return Vector((v.x * r, v.y * r, v.z)) + folds(.05, 1.8, seed)(v) - v
            def cap(seg, prof):
                vs, fs = [], []
                for z, r in prof:
                    for i in range(seg):
                        a = i / seg * math.tau
                        c, s = math.cos(a), math.sin(a)
                        e = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2)              # a squarish round, like the head
                        vs.append(Vector((c * e * r, s * e * r * .97, z)))
                for j in range(len(prof) - 1):
                    for i in range(seg):
                        fs.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
                return vs, fs, [0] * len(vs)
            b.add(cap(120, [(.0, .80), (.25, .82), (.48, .80), (.66, .71), (.80, .54), (.88, .32), (.90, .0)]), m, None, ribs, tone=.1)
            b.add(cap(120, [(-.10, .80), (-.14, .86), (-.10, .905), (.02, .925), (.18, .925), (.28, .90), (.32, .85), (.30, .80)]), surf(band, "knit", .8), None, ribs, tone=.2)
            for i in range(30):                                     # a zigzag knitted round it
                a0, a1 = i / 30 * math.tau, (i + 1) / 30 * math.tau
                P = lambda a, z: Vector(((abs(math.cos(a)) ** 3.2 + abs(math.sin(a)) ** 3.2) ** (-1 / 3.2) * math.cos(a) * .835, (abs(math.cos(a)) ** 3.2 + abs(math.sin(a)) ** 3.2) ** (-1 / 3.2) * math.sin(a) * .81, z))
                b.add(tube([P(a0, .40 + .10 * (i % 2)), P(a1, .40 + .10 * ((i + 1) % 2))], .030, 6), surf(band, "knit", 2))
            b.obj("hat", self.hatp)
            self.pom = pivot("pom", (0, 0, .86), self.hatp)
            furball(self.pom, pom, .40, (0, 0, .24), 4200, .26, seed=seed)
        elif hat == "flaps":                                        # a felt cap with a wool-lined brim and long soft ears
            m = surf(col, "canvas", .9)
            b.add(rbox((1.62, 1.58, .74), .32, (8, 8, 4)), m, M((0, 0, .34)), folds(.035, 2.5, 40), tone=.15)
            for k in range(4):
                a = k * math.pi / 4
                pts = [(.80 * math.cos(a) * math.copysign(abs(math.cos(t)) ** .5, math.cos(t)), .78 * math.sin(a) * math.copysign(abs(math.cos(t)) ** .5, math.cos(t)), .34 + .385 * abs(math.sin(t)) ** .5) for t in np.linspace(0, math.pi, 15)]
                b.add(tube(pts, .026, 6, up=Vector((-math.sin(a), math.cos(a), 0))), m, tone=.9)
            b.obj("hat", self.hatp)
            furband(self.hatp, (1.60, .22, .46), (0, -.88, .22), band, 5200, .19, 50, .1, rot=(-7, 0, 0))
            furband(self.hatp, (1.66, 1.60, .18), (0, .04, .0), band, 3200, .15, 51)
            self.pom = pivot("pom", (0, 0, .68), self.hatp)
            furball(self.pom, pom, .30, (0, 0, .18), 3000, .20, seed=seed)
            for s in (-1, 1):
                k = Bag()
                fm = surf(col, "canvas", .9, rest=True)
                k.add(rbox((.12, .80, 1.10), .05, (1, 5, 8)), fm, M((s * .04, 0, -.52)), lambda v: Vector((v.x, v.y * (1 - .30 * max(0, -v.z - .15) / .8), v.z)), tone=.2)
                k.add(rbox((.14, .70, 1.0), .06, (1, 5, 8)), surf(band, "fleece", rest=True), M((-s * .05, 0, -.52)), lambda v: Vector((v.x, v.y * (1 - .30 * max(0, -v.z - .15) / .8), v.z)))
                stitches(k, (s * .105, -.30, -.1), (s * .105, -.22, -.95), 9, surf("#E9D7A8", "plain")), stitches(k, (s * .105, .30, -.1), (s * .105, .22, -.95), 9, surf("#E9D7A8", "plain"))
                k.add(tube([(0, 0, -1.05), (0, .02, -1.3), (0, 0, -1.55)], .035, 7), surf("#E9D7A8", "plain"))
                k.add(ball(.13, 12, .25, 3, 2.4), surf(pom, "fleece", rest=True), M((0, 0, -1.62)))
                self.chains.append(Chain(self, "H", (s * .86, .04, .02), k, 1.72, 6, .06, drag=2.6, grav=34))
        elif hat == "chef":
            m = surf(col, "canvas", .8)
            b.add(rbox((1.60, 1.56, .46), .14, (6, 6, 2)), m, M((0, 0, .22)), tone=.2)
            for i in range(9):
                a = i / 9 * math.tau
                b.add(ball(.56, 16, .10, i, 1.6), m, M((.52 * math.cos(a), .52 * math.sin(a), .78)), tone=.1 + .1 * (i % 2))
            b.add(ball(.80, 18, .10, 3, 1.5, squash=(1, 1, .8)), m, M((0, 0, .95)), tone=.1)
            b.obj("hat", self.hatp)

    # ---------------- things they carry
    def _camera(self):
        g = pivot("camera", (0.02, -.80, .92), self.tor)
        self.cam = g
        red, blk, met = surf("#C8281E", "leather", worn="#F08A60"), surf("#1E1C22", "leather"), surf("#C9CCD2", "metal")
        b = Bag()
        b.add(rbox((1.02, .38, .66), .09, (4, 2, 3)), red, tone=.1), b.add(rbox((1.04, .40, .16), .05, (4, 2, 1)), met, M((0, 0, .27)))
        b.add(rbox((.36, .34, .18), .05, 1), met, M((0, 0, .42)))
        for r, d, m in ((.27, .10, met), (.23, .20, blk), (.19, .26, met)):
            b.add(cone(r, r * .96, d, 28), m, M((-.04, -.17, -.05), (90, 0, 0)))
        b.add(ball(.165, 20, squash=(1, .35, 1)), surf("#1C3A6E", "ice"), M((-.04, -.42, -.05)))
        b.add(ball(.035, 8), glowmat("#FFFFFF", 1.2, "glint"), M((-.10, -.475, .02)))
        b.add(rbox((.20, .06, .13), .02, 1), glowmat("#FFF3D0", .8, "flash"), M((.34, -.20, .13))), b.add(cone(.07, .07, .08, 14), met, M((-.36, 0, .34)))
        b.add(rbox((.16, .05, .10), .02, 1), surf("#1C3A6E", "ice"), M((0, -.18, .43)))
        b.obj("camera", g, rot=(6, 0, 3))
        s = Bag()
        for x in (-1, 1):
            s.add(tube([(x * .50, -.78, 1.12), (x * .62, -.72, 1.55), (x * .66, -.50, 2.02), (x * .50, .1, 2.24)], .055, 6, .4), surf("#5A2E1C", "leather", worn="#B0764A"))
        s.obj("strap", self.tor)

    def _satchel(self):
        lea = surf("#8A4A24", "leather", worn="#D09A60")
        b = Bag()
        b.add(rbox((.34, .92, .78), .10, (2, 4, 3)), lea, M((1.32, .02, .02)), folds(.03, 2, 3), tone=.1)
        b.add(rbox((.40, .98, .44), .10, (2, 4, 2)), lea, M((1.34, .02, .26)), folds(.02, 2, 5), tone=.7)
        b.add(rbox((.08, .16, .22), .03, 1), surf("#C8A04A", "metal"), M((1.56, .02, .06)))
        stitches(b, (1.545, -.42, .10), (1.545, .46, .10), 9, surf("#F0DDB0", "plain"))
        b.add(tube([(1.30, -.30, .3), (.70, -.60, .75), (0, -.64, 1.30), (-.70, -.60, 1.86), (-.86, 0, 2.06), (-.60, .60, 1.8), (.3, .62, 1.0), (1.28, .34, .3)], .085, 6, .35, up=Vector((0, 1, 0))), lea, tone=.4)
        b.obj("satchel", self.tor)

    # ---------------- moving
    def face(self, e):
        n = f"{self.look}_{e}"
        if n not in FACEPICS:
            FACEPICS[n] = bpy.data.images.load(os.path.join(KIT, "faces", n + ".png"))
        self.img.image = FACEPICS[n]

    def mats(self, p):
        """World matrices of the chest, head and hat, without asking Blender."""
        r = math.radians
        k = p.get("k", 1.0)
        m = Matrix.Translation((p["x"], p["y"], p.get("h", 0))) @ Matrix.Rotation(r(p["yaw"]), 4, "Z") @ Matrix.Diagonal((k * self.wide, k * self.wide, k, 1)) @ Matrix.Translation((p["sway"], 0, self.LEG + p["z"])) @ Matrix.Rotation(r(p["hip"]), 4, "X")
        sq = p["squash"]
        T = m @ Euler((r(p["bend"]), r(p["lean"]), r(p["twist"]))).to_matrix().to_4x4() @ Matrix.Diagonal((1 + (1 - sq) * .5, 1 + (1 - sq) * .5, sq, 1))
        N = T @ Matrix.Translation((0, 0, 2.06)) @ Euler((r(p["nod"]), r(p["tilt"]), r(p["turn"]))).to_matrix().to_4x4()
        return {"T": T, "N": N, "H": N @ Matrix.Translation((0, 0, 1.22)) @ Matrix.Diagonal((1 + (1 - p["hat"]) * .35, 1 + (1 - p["hat"]) * .35, p["hat"], 1))}

    def pose(self, p):
        p = {**REST, **p}
        r = math.radians
        k = p.get("k", 1.0)
        self.root.location, self.root.rotation_euler, self.root.scale = (p["x"], p["y"], p.get("h", 0)), (0, 0, r(p["yaw"])), (k * self.wide, k * self.wide, k)
        sq = p["squash"]
        self.hip.location, self.hip.rotation_euler = (p["sway"], 0, self.LEG + p["z"]), (r(p["hip"]), 0, 0)
        self.tor.rotation_euler, self.tor.scale = (r(p["bend"]), r(p["lean"]), r(p["twist"])), (1 + (1 - sq) * .5, 1 + (1 - sq) * .5, sq)
        self.neck.rotation_euler = (r(p["nod"]), r(p["tilt"]), r(p["turn"]))
        self.hatp.scale = (1 + (1 - p["hat"]) * .35, 1 + (1 - p["hat"]) * .35, p["hat"])
        for s, sx in (("L", 1), ("R", -1)):
            self.arm[s].rotation_euler = (r(p[s + "a"]), r(-sx * p[s + "o"]), r(p[s + "t"] * sx))
            self.leg[s].rotation_euler, self.foot[s].rotation_euler = (r(p[s + "l"]), 0, 0), (r(p[s + "f"]), 0, 0)


def point(per, p, n, target, off=(0, 0)):
    """The two arm angles that make arm n of a person (posed p) point straight at a place in the world."""
    s = 1 if n == "L" else -1
    d = per.mats({**REST, **p})["T"].inverted() @ Vector(target) - Vector((s * (1.52 + per.big * .3), 0, 1.74))
    d.normalize()
    return {n + "a": math.degrees(math.asin(max(-1, min(1, d.y)))) + off[0], n + "o": -s * math.degrees(math.atan2(-d.x, -d.z)) + off[1]}


def carry(per, n, at=(0, -.35, -.75)):
    """An empty in the palm of glove n: parent a thing to it."""
    return pivot("held", (at[0], at[1], per.tip + .65 + at[2]), per.arm[n])


class Person2(Person):
    """Person, plus three more hair styles: "crop" (short and messy), "quiff" (swept up and back), "bunches"."""
    def _hair(self, do, hr, hair, seed):
        if do not in ("crop", "quiff", "bunches"):
            return super()._hair(do, hr, hair, seed)
        rng, b = random.Random(seed), Bag()
        L = lambda pts, r, f=.6: lock(b, pts, r, hr, f)
        u = rng.uniform
        b.add(rbox((1.50, 1.30, .56), .22, (6, 6, 3)), hr, M((0, .12, 1.36)), tone=.3)
        b.add(rbox((1.50, .34, 1.05), .16, (6, 2, 4)), hr, M((0, .62, 1.02)), tone=.3)
        for sx in (-1, 1):                                          # the sides, short, ending in points above the jaw
            b.add(rbox((.16, 1.0, .50), .07, (1, 4, 2)), hr, M((sx * .73, .16, 1.30)), tone=.4)
            for i in range(8):
                y = -.52 + .16 * i
                dn = (.30 + .05 * i if do != "bunches" else .42) * u(.85, 1.2)
                L([(sx * .60, y, 1.60), (sx * .84, y, 1.48), (sx * .86, y + .03, 1.24), (sx * (.75 + u(0, .07)), y + u(-.10, .12), 1.24 - dn)], u(.11, .15))
        for i in range(9):                                          # the nape
            x = -.66 + .165 * i
            L([(x, .50, 1.55), (x, .92, 1.35), (x * 1.02, .92, 1.0), (x + u(-.08, .08), .80 + u(0, .12), .50 + u(0, .15))], u(.14, .18))
        if do == "crop":
            w = Vector((.12, .22, 0))                               # everything grows out from one spot near the back
            for ring, n, z, ln in ((.16, 7, 1.68, .34), (.42, 12, 1.64, .44), (.66, 17, 1.56, .48)):
                for i in range(n):
                    a = i / n * math.tau + ring * 3 + u(-.12, .12)
                    d = Vector((math.cos(a), math.sin(a), 0))
                    p = w * (1 - ring) + Vector((d.x * ring * 1.02, d.y * ring * .98, z))
                    l = ln * u(.8, 1.3)
                    up = u(.20, .42) * (1.25 - ring * .6)
                    L([p - d * .18 - Vector((0, 0, .06)), p + Vector((0, 0, up * .7)), p + d * l * .6 + Vector((0, 0, up)), p + d * l + Vector((u(-.08, .08), 0, up * .35 - ring * .10))], u(.13, .20))
            for x, tip, dz, r in ((-.60, -.76, .30, .13), (-.44, -.62, .36, .16), (-.26, -.38, .30, .15), (-.10, -.02, .40, .17), (.10, .26, .33, .15), (.28, .46, .40, .17), (.46, .64, .30, .15), (.60, .80, .34, .13), (-.02, -.16, .24, .12), (.36, .30, .25, .12)):
                L([(x * .8, -.40, 1.66), (x, -.88, 1.70), (x * .9 + tip * .2, -.90, 1.50), (tip, -.78, 1.58 - dz)], r)
        elif do == "quiff":
            for j, (y0, n, hgt, bk) in enumerate(((-.62, 9, .50, .55), (-.40, 9, .50, .75), (-.10, 9, .36, .75), (.25, 9, .20, .55))):
                for i in range(n):
                    x = -.64 + 1.28 * i / (n - 1) + u(-.03, .03)
                    k = 1 - .45 * abs(x) / .7
                    L([(x, y0, 1.42), (x * 1.02 + .05, y0 - .34 * (j == 0) - .05, 1.62 + hgt * .7 * k), (x * .95 + .14, y0 + bk * .45, 1.80 + hgt * k), (x * .9 + .20, y0 + bk + u(0, .16), 1.62 + hgt * .55 * k)], u(.14, .19))
            L([(-.30, -.60, 1.55), (-.36, -.98, 1.62), (-.50, -.92, 1.40), (-.40, -.78, 1.16)], .10)      # one loose lock
        else:
            for s in (-1, 1):
                for i in range(8):                                  # a fringe parted off to one side
                    x = -.18 + s * (.03 + .085 * i)
                    L([(-.18 + s * .02, -.35, 1.68), (x, -.86, 1.66), (x + s * .10, -.90, 1.46), (x + s * (.10 + .02 * i), -.77, 1.34 - .022 * i * (1.2 if s > 0 else 1.9))], u(.11, .15))
                for i in range(10):                                 # combed over the top to each side
                    y = -.45 + .125 * i
                    L([(-.18, y, 1.66), (s * .35 - .1, y, 1.76), (s * .72, y, 1.62), (s * .80, y * .6 + .05, 1.34)], u(.11, .14))
                g = pivot("bunch", (s * .84, .10, 1.36), self.neck)
                q = Bag()
                for i in range(22):
                    a = i * 2.39996
                    e = Vector((s * (.50 + .30 * u(0, 1)), .42 * math.cos(a) * u(.5, 1), .34 * math.sin(a) - .22))
                    lock(q, [(s * .02, .10 * math.cos(a), .10 * math.sin(a)), (s * .34, .34 * math.cos(a), .32 * math.sin(a) + .16), e * 1.05 + Vector((0, 0, .06)), e + Vector((s * u(.0, .16), u(-.1, .1), -.30 - u(0, .2)))], u(.11, .16), hr)
                q.obj("bunch", g)
                rb = Bag()
                rb.add(tube([(0, math.cos(a) * .17, math.sin(a) * .17) for a in np.linspace(0, math.tau, 15)], .075, 8, caps=False), surf("#F2C230", "knit", 2), M((s * .06, 0, 0)))
                for k in (-1, 1):
                    rb.add(ball(.18, 12, .1, squash=(.45, 1.25, .8)), surf("#F2C230", "canvas", 2), M((s * .06, k * .20 - .06, .20), (k * 28, 0, 0)))
                rb.obj("ribbon", g)
                self.puff = getattr(self, "puff", []) + [(g, s)]
        b.obj("hair", self.neck)

    def _goggles(self):
        """Snow goggles pushed up on the hair."""
        b, st = Bag(), surf("#D8482A", "canvas", 2)
        b.add(tube([(math.cos(a) * .92, math.sin(a) * .88 + .02, 1.56 + .05 * math.sin(a)) for a in np.linspace(0, math.tau, 37)], .085, 8, 1.7, caps=False, up=Vector((0, 0, 1))), st)
        b.add(rbox((1.34, .30, .50), .17, (6, 2, 3)), surf("#23262E", "leather"), M((0, -.98, 1.62), (-16, 0, 0)))
        b.add(rbox((1.20, .20, .36), .13, (6, 2, 3)), surf("#FF9A2E", "ice", rough=.06), M((0, -1.07, 1.60), (-16, 0, 0)))
        b.add(rbox((.30, .03, .07), .015, 1), glowmat("#FFFFFF", 1.4, "glint"), M((-.32, -1.185, 1.68), (-16, -14, 0)))
        b.obj("goggles", self.neck)

    def _muffs(self):
        b = Bag()
        b.add(tube([(math.cos(a) * .90, .05, 1.0 + math.sin(a) * .84) for a in np.linspace(0, math.pi, 21)], .07, 8, 1.4), surf("#F2C230", "paint"))
        b.obj("muffband", self.neck)
        for s in (-1, 1):
            furball(self.neck, "#F6F2EA", .34, (s * .90, -.02, .92), 1800, .14, (.6, 1, 1), 3 + s)

    def _satchel2(self):
        self._satchel()
