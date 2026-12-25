"""Small parts every person is made of: collars, stitches, locks of hair, cloth that bends, the painted face, and REST, the list of pose words."""
from base import *

FACEPICS = {}


def rrect(w, d, r, z, n=6):
    """Points round a rectangle with round corners, for collars, belts and hems."""
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append(Vector((cx + r * math.cos(a), cy + r * math.sin(a), z)))
    return out


def ring(bag, w, d, r, z, fat, mat, flat=1.0, wob=0.0, seed=0, seg=10):
    pts = rrect(w, d, r, z)
    pts = pts + [pts[0]]
    pts = [p + Vector((0, 0, wob * N3.noise(p * 1.7 + Vector((seed, 0, 0))))) for p in pts]
    bag.add(tube(pts, [fat * (1 + .12 * N3.noise(p * 3 + Vector((0, seed, 0)))) for p in pts], seg, flat, caps=False), mat)


def stitches(bag, a, b, n, mat, r=.013, ln=.55):
    a, b = Vector(a), Vector(b)
    for i in range(n):
        p, q = a.lerp(b, (i + .5 - ln / 2) / n), a.lerp(b, (i + .5 + ln / 2) / n)
        bag.add(tube([p, p.lerp(q, .5), q], [r * .6, r, r * .6], 5), mat, tone=.1)


def lumps(bag, box, n, mat, r=(.07, .12), seed=0, at=(0, 0, 0), mx=None):
    """Curly fleece: many small round knobs spread over a block. Finer than the first try, which looked like popcorn."""
    rng = random.Random(seed)
    h = [b / 2 for b in box]
    area = [h[1] * h[2], h[1] * h[2], h[0] * h[2], h[0] * h[2], h[0] * h[1], h[0] * h[1]]
    fine = n >= 60
    for i in range(int(n * (2.4 if fine else 1))):
        s = rng.choices(range(6), area)[0]
        ax, sg = s // 2, 1 if s % 2 else -1
        p = [rng.uniform(-x, x) for x in h]
        p[ax] = sg * h[ax]
        q = Vector(p) + Vector(at)
        k = .66 if fine else 1
        bag.add(ball(rng.uniform(*r) * k, 10 if fine else 6, .22, i + seed, 2.2), mat, (mx or Matrix()) @ Matrix.Translation(q) @ M(rot=(rng.uniform(0, 360),) * 3), tone=rng.random() * .5)


def lock(bag, pts, r, mat, flat=.6):
    """One lock of hair: fat at the root, a sharp end, wear = 0 root to 1 tip."""
    p = [Vector(x) for x in pts]
    fine = []
    for i in range(9):
        t = i / 8
        q = p[:]
        while len(q) > 1:
            q = [a.lerp(b, t) for a, b in zip(q, q[1:])]
        fine.append(q[0])
    prof = [.55, .9, 1.0, .98, .9, .75, .55, .3, .02]
    bag.add(tube(fine, [r * k for k in prof], 7, flat), mat)


class Soft:
    """A mesh that bends. at(offset, legs) writes where its points are now; key(offset2) stores where they'll be, for the blur."""

    def __init__(self, o, top, low):
        self.o, me = o, o.data
        self.n = len(me.vertices)
        co = np.empty(self.n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        self.co = co.reshape(-1, 3)
        self.w = np.clip((top - self.co[:, 2]) / (top - low), 0, 1.15) ** 1.35
        o.shape_key_add(name="now"), o.shape_key_add(name="next")

    def shape(self, off, legL, legR):
        c, w = self.co.copy(), self.w
        c[:, 0] += w * off[0]
        c[:, 1] += w * off[1]
        c[:, 2] += w * off[2] - .10 * w * abs(off[1])
        for a, s in ((legL, 1), (legR, -1)):                    # a leg that swings out pushes the coat ahead of it
            side = np.clip(.5 + s * c[:, 0] * 1.1, 0, 1)
            fr = np.clip(.5 - np.sign(a) * c[:, 1] * 1.2, 0, 1)
            c[:, 1] -= side * fr * w * math.sin(math.radians(a)) * .85
            c[:, 2] += side * fr * w * abs(math.sin(math.radians(a))) * .22
        return c

    def set(self, which, c):
        self.o.data.shape_keys.key_blocks[which].data.foreach_set("co", c.astype(np.float32).ravel())


REST = dict(x=0, y=0, z=0, yaw=0, hip=0, sway=0, bend=0, twist=0, lean=0, nod=0, turn=0, tilt=0,
            La=0, Lo=6, Lt=0, Ra=0, Ro=6, Rt=0, Ll=0, Rl=0, Lf=0, Rf=0, curl=.55, squash=1.0, hat=1.0)


def facemat(m, H):
    """The face is painted into the skin, so light and shade fall on it like on the rest."""
    g, b = G(m), principled(m)
    co = g.N("ShaderNodeTexCoord").outputs["Object"]
    sep, com, im = g.N("ShaderNodeSeparateXYZ"), g.N("ShaderNodeCombineXYZ"), g.N("ShaderNodeTexImage")
    g.L(co, sep.inputs[0])
    g.L(g.math("ADD", g.math("DIVIDE", sep.outputs[0], H * 1.0), .5), com.inputs[0])
    g.L(g.math("DIVIDE", g.math("SUBTRACT", sep.outputs[2], .16 + H * .475 - H * .5 - .01), H), com.inputs[1])
    g.L(com.outputs[0], im.inputs["Vector"])
    im.extension = "CLIP"
    front = g.math("LESS_THAN", sep.outputs[1], -H * .28)
    a = g.math("MULTIPLY", im.outputs["Alpha"], front)
    old = b.inputs["Base Color"].links[0].from_socket
    g.L(g.mix(a, old, im.outputs["Color"]), b.inputs["Base Color"])
    g.put(b.inputs["Subsurface Weight"], g.math("MULTIPLY", g.math("SUBTRACT", 1.0, a), .22))
    g.put(b.inputs["Specular IOR Level"], g.math("SUBTRACT", .4, g.math("MULTIPLY", a, .36)))     # painted eyes must not glare
    return im
