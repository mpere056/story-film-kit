"""The hit: a white star for three pictures, light on everything near, a ring of powder, lumps in three sizes. Bang(...).at(t, where, size)."""
from motion import *


class Bang:
    def __init__(self, puffs, col="#FFF3D0", light="#FFD9A0"):
        self.puffs, self.L = puffs, []
        self.col, self.lcol = col, light

    def at(self, t0, p, size=1.0, ring=True, lumps=0, push=(0, 0, 0), seed=1, floor=0.0, up=(2, 9), star=True, lsize=.10):
        out = []
        g = None
        if star:
            g = pivot("star")
            g.rotation_mode = "QUATERNION"
            r = random.Random(seed)
            for k, (n, c, pw) in enumerate(((11, self.col, 7), (9, "#FFFFFF", 14))):
                vs, fs = [Vector((0, 0, .02 * k))], []
                for i in range(n * 2):
                    a = i / (2 * n) * math.tau + .3 * k
                    q = (r.uniform(.8, 1.35) if i % 2 == 0 else .36) * (1 if k == 0 else .55)
                    vs.append(Vector((math.cos(a) * q, math.sin(a) * q, .02 * k)))
                for i in range(2 * n):
                    fs.append((0, 1 + i, 1 + (i + 1) % (2 * n)))
                Bag().add((vs, fs, [0] * len(vs)), glowmat(c, pw, f"star{k}"), smooth=False).obj("starm", g).visible_shadow = False
        l = lamp_("POINT", self.lcol, 0, p, size=.4)
        self.L.append((g, l, t0, Vector(p), size))
        if ring:
            self.puffs.ring(t0, p, .3 * size, 7 * size, 16, (.20 * size, .85 * size), .65, 1.0, (.25, .50))
            for _ in range(int(9 + 5 * size)):
                d = Vector([self.puffs.r.gauss(0, 1) for _ in range(3)]).normalized()
                self.puffs.add(t0, self.puffs.r.uniform(.35, .75), Vector(p) + d * .3 * size, d * 6 * size, .30 * size, 1.05 * size, .7, 4.5)
        if lumps:
            out = [spray(f"lumps{seed}{len(self.L)}", lumps, p, .7 * size, (2, 9 * size ** .5), up, lsize, t0, seed, push, .03, floor)]
            out.append(spray(f"dustl{seed}{len(self.L)}", lumps * 2, p, .7 * size, (3, 13 * size ** .5), up, lsize * .35, t0, seed + 50, push, .05, floor))
        return [(d.o, d.at) for d in out]

    def pose(self, t, campos):
        for g, l, t0, p, k in self.L:
            if g:
                u = (t - t0) / .11
                on = 0 <= u < 1
                s = k * (.7 + 1.0 * ease["out"](u)) * (1 - max(0, u - .55) / .45) if on else 0
                g.scale, g.location = (s,) * 3, p if on else (0, 0, -80)
                g.rotation_quaternion = (Vector(campos) - p).to_track_quat("Z", "Y")

    def look(self, t):
        for g, l, t0, p, k in self.L:
            u = t - t0
            l.data.energy = 1500 * k * k * math.exp(-u * 16) if 0 <= u < .4 else 0
            if g:
                for o in family(g):
                    o.hide_render = not 0 <= u < .11
