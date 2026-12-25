"""Shapes and surfaces. Blender 5.2, Eevee. Importing this empties the open scene.

Bag: collects geometry, material by material, and makes ONE object of it. rbox(): a block with soft edges and enough points to bend, dent and fold.
surf(): a surface with four things beyond its colour: a second tone, a grain, worn edges, its own shine (guides/LOOK_AND_MOTION.md).
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector, noise as N3

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def link(o, parent=None):
    SC.collection.objects.link(o)
    o.parent = parent
    return o


def pivot(name, at=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None), parent)
    o.location = at
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def M(loc=(0, 0, 0), rot=(0, 0, 0), k=1.0):
    s = Matrix.Diagonal((*((k,) * 3 if isinstance(k, (int, float)) else k), 1))
    return Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ s


# ------------------------------------------------------------------ shapes: each returns (points, faces, wear) with wear 1 on edges, 0 inside
def _lines(h, r, n):
    """Grid lines across one side: several in each soft corner, n between them."""
    c = [-h + r * (1 - math.cos(a * math.pi / 8)) for a in range(4)]
    mid = [-h + r + (2 * h - 2 * r) * i / n for i in range(n + 1)]
    return c + mid + [-x for x in reversed(c)]


def rbox(size, r=.06, n=2):
    h = [s / 2 for s in size]
    r = min(r, *(x * .98 for x in h))
    n = (n,) * 3 if isinstance(n, int) else n
    L = [_lines(h[i], r, n[i]) for i in range(3)]
    vs, fs, idx = [], [], {}

    def vert(p):
        k = tuple(round(x, 5) for x in p)
        if k not in idx:
            idx[k] = len(vs)
            inn = Vector([max(-(h[i] - r), min(h[i] - r, p[i])) for i in range(3)])
            d = Vector(p) - inn
            vs.append(inn + d.normalized() * r if d.length > 1e-9 else Vector(p))
        return idx[k]
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for sg in (-1, 1):
            g = []
            for a in L[u]:
                row = []
                for b in L[v]:
                    p = [0, 0, 0]
                    p[ax], p[u], p[v] = sg * h[ax], a, b
                    row.append(vert(p))
                g.append(row)
            for i in range(len(g) - 1):
                for j in range(len(g[0]) - 1):
                    q = (g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])
                    fs.append(q if sg > 0 else q[::-1])
    wear = []
    for p in vs:
        d = sorted(h[i] - abs(p[i]) for i in range(3))
        wear.append(max(0.0, 1 - d[1] / (r * 1.3)))
    return vs, fs, wear


def ball(r=1.0, seg=16, rough=0.0, seed=0, freq=1.5, squash=(1, 1, 1)):
    vs, fs, rings = [], [], seg // 2
    for j in range(rings + 1):
        a = math.pi * j / rings
        for i in range(seg if 0 < j < rings else 1):
            b = 2 * math.pi * i / seg
            v = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
            k = r * (1 + rough * (N3.noise(v * freq + Vector((seed * 7.3, seed, 0))) + .5 * N3.noise(v * freq * 2.3 + Vector((0, seed * 3.1, 9)))))
            vs.append(Vector((v.x * k * squash[0], v.y * k * squash[1], v.z * k * squash[2])))
    at = lambda j, i: 0 if j == 0 else (len(vs) - 1 if j == rings else 1 + (j - 1) * seg + i % seg)
    for j in range(rings):
        for i in range(seg):
            f = [at(j, i), at(j + 1, i), at(j + 1, i + 1), at(j, i + 1)]
            f = [x for n_, x in enumerate(f) if x not in f[:n_]]
            fs.append(tuple(f))
    return vs, fs, [0.0] * len(vs)


def tube(pts, radii, seg=8, flat=1.0, caps=True, up=Vector((0, 0, 1))):
    """A tube along points; flat < 1 squashes it across `up`."""
    pts = [Vector(p) for p in pts]
    radii = [radii] * len(pts) if isinstance(radii, (int, float)) else radii
    vs, fs, w = [], [], []
    side = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.cross(up)
            side = side.normalized() if side.length > .05 else d.orthogonal().normalized()
        side = (side - d * side.dot(d)).normalized()
        b = d.cross(side)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append(p + side * math.cos(a) * radii[i] + b * math.sin(a) * radii[i] * flat)
            w.append(i / (len(pts) - 1))
    for i in range(len(pts) - 1):
        for k in range(seg):
            fs.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    if caps:
        fs.append(tuple(reversed(range(seg)))), fs.append(tuple((len(pts) - 1) * seg + k for k in range(seg)))
    return vs, fs, w


def cone(r1, r2, h, seg=20, rim=0):
    """Along z from 0 to h, with softened rims."""
    e = min(r1, r2, h) * .12 if r2 > .01 else 0
    prof = [(0, 0), (r1 - e, 0), (r1, e), (r2, h - e), (max(r2 - e, 0), h), (0, h)]
    vs, fs = [], []
    for r, z in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            vs.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    for j in range(len(prof) - 1):
        for i in range(seg):
            fs.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
    return vs, fs, [1.0 if j in (1, 2, 3, 4) and e else 0.0 for j in range(len(prof)) for _ in range(seg)]


class Bag:
    def __init__(self):
        self.v, self.f, self.w, self.t, self.m, self.mats, self.sm = [], [], [], [], [], [], []

    def add(self, shape, mat, mx=None, bend=None, tone=None, smooth=True):
        vs, fs, w = shape
        o = len(self.v)
        if bend:
            vs = [Vector(bend(Vector(v))) for v in vs]
        self.v += [(mx @ Vector(v)) if mx else Vector(v) for v in vs]
        self.f += [tuple(i + o for i in f) for f in fs]
        self.w += list(w)
        self.t += [random.random() if tone is None else tone] * len(vs)
        if mat not in self.mats:
            self.mats.append(mat)
        self.m += [self.mats.index(mat)] * len(fs)
        self.sm += [smooth] * len(fs)
        return self

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", self.sm)
        for n, d in (("wear", self.w), ("tone", self.t)):
            me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", d)
        if getattr(self, "rest", False):
            me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array([tuple(v) for v in self.v], np.float32).ravel())
        me.update()
        return me

    def obj(self, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
        o = link(bpy.data.objects.new(name, self.mesh(name)), parent)
        o.location, o.rotation_euler = loc, [math.radians(a) for a in rot]
        return o


# ------------------------------------------------------------------ surfaces
HAZE = {"col": lin("#F2C6A0"), "from": 60.0, "to": 420.0, "max": .75}


class G:
    """Short words for making shader nodes."""

    def __init__(self, m):
        self.nt = m.node_tree
        self.N = self.nt.nodes.new
        self.L = self.nt.links.new

    def put(self, sock, v):
        if hasattr(v, "node"):
            self.L(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=None, clamp=False):
        n = self.N("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        self.put(n.inputs[0], a), self.put(n.inputs[1], b)
        if c is not None:
            self.put(n.inputs[2], c)
        return n.outputs[0]

    def noise(self, vec, scale, detail=4, rough=.55, dist=0.0):
        n = self.N("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value, n.inputs["Distortion"].default_value = scale, detail, rough, dist
        return n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[0]

    def voro(self, vec, scale, feature="F1"):
        n = self.N("ShaderNodeTexVoronoi")
        n.feature = feature
        self.put(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value = scale
        return n.outputs["Distance"], n.outputs.get("Color")

    def wave(self, vec, scale, axis="X", dist=0.0, prof="SIN", dscale=1.0):
        n = self.N("ShaderNodeTexWave")
        n.bands_direction, n.wave_profile = axis, prof
        self.put(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value, n.inputs["Distortion"].default_value, n.inputs["Detail"].default_value, n.inputs["Detail Scale"].default_value = scale, dist, 1, dscale
        return n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[1]

    def map(self, v, a, b, c=0.0, d=1.0):
        n = self.N("ShaderNodeMapRange")
        self.put(n.inputs[0], v)
        for i, x in enumerate((a, b, c, d), 1):
            n.inputs[i].default_value = x
        return n.outputs[0]

    def mix(self, f, a, b, mode="MIX"):
        n = self.N("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", mode
        self.put(n.inputs[0], f)
        for s, v in ((n.inputs[6], a), (n.inputs[7], b)):
            self.put(s, v if hasattr(v, "node") else (*v[:3], 1))
        return n.outputs[2]

    def scale(self, vec, s):
        n = self.N("ShaderNodeVectorMath")
        n.operation = "MULTIPLY"
        self.put(n.inputs[0], vec)
        n.inputs[1].default_value = s
        return n.outputs[0]

    def attr(self, name):
        n = self.N("ShaderNodeAttribute")
        n.attribute_name = name
        return n.outputs["Fac"]


SURF = {}


def shade(c, k, sat=1.0):
    g = .3 * c[0] + .59 * c[1] + .11 * c[2]
    return tuple(max(0, min(1, (g + (x - g) * sat) * k)) for x in c)


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def finish(m, g=None):
    """Haze: far things fade into the colour of the air."""
    g = g or G(m)
    out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs[0].links[0].from_socket
    cd, em, mx = g.N("ShaderNodeCameraData"), g.N("ShaderNodeEmission"), g.N("ShaderNodeMixShader")
    em.inputs[0].default_value = (*HAZE["col"], 1)
    g.L(g.map(cd.outputs["View Distance"], HAZE["from"], HAZE["to"], 0, HAZE["max"]), mx.inputs[0])
    g.L(src, mx.inputs[1]), g.L(em.outputs[0], mx.inputs[2]), g.L(mx.outputs[0], out.inputs[0])


def surf(col, kind="plain", rough=None, k=1.0, dark=None, worn=None, glow=0.0, metal=0.0, name=None, rest=False):
    """kind: canvas, knit, cord, leather, wood, plaster, stone, metal, fleece, hair, skin, snow, ice, paint, glass. k makes the grain finer (>1) or coarser (<1)."""
    key = (col, kind, rough, k, dark, worn, glow, metal, name, rest)
    if key in SURF:
        return SURF[key]
    m = SURF[key] = bpy.data.materials.new(name or f"{kind} {col}")
    m.use_nodes = True
    g, b = G(m), principled(m)
    co = g.N("ShaderNodeTexCoord").outputs["Object"]
    if rest:                                                                                                # bending things keep their pattern where it was made
        a_ = g.N("ShaderNodeAttribute")
        a_.attribute_name = "rest"
        co = a_.outputs["Vector"]
    c = lin(col)
    wear, tone = g.attr("wear"), g.attr("tone")
    I = b.inputs
    big = g.map(g.noise(co, 1.7 * k, 5), .33, .67)
    R = {"canvas": .85, "knit": .95, "cord": .85, "leather": .48, "wood": .72, "plaster": .9, "stone": .85, "metal": .32, "fleece": 1.0, "hair": .36, "skin": .55, "snow": .6, "ice": .08, "paint": .4, "plain": .6}.get(kind, .6) if rough is None else rough
    d = lin(dark) if dark else shade(c, .58, 1.15)
    l = shade(c, 1.22, .95)
    colr = g.mix(big, d, l)
    colr = g.mix(g.math("MULTIPLY", tone, .35), colr, shade(c, .62))                                        # each piece its own shade
    h, strength, dist = None, .4, .02
    if kind == "canvas":
        t1, t2 = g.wave(co, 26 * k, "X", .4), g.wave(co, 26 * k, "Z", .4)
        weave = g.math("MAXIMUM", t1, t2)
        fold = g.noise(g.scale(co, (1.0, 1.0, .38)), 2.6 * k, 3, .5, .8)
        h = g.math("ADD", g.math("MULTIPLY", weave, .05), g.math("MULTIPLY", fold, 1.5))
        strength, dist = .55, .11
        colr = g.mix(g.math("MULTIPLY", g.map(fold, .35, .5, 1, 0), .4), colr, shade(c, .42))
        I["Sheen Weight"].default_value = .25
    elif kind == "knit":
        rib = g.wave(co, 5.2 * k, "X", .25)
        st = g.wave(co, 10 * k, "Z", .6)
        h = g.math("ADD", g.math("MULTIPLY", rib, 1.0), g.math("MULTIPLY", st, .3))
        strength, dist = .8, .05
        colr = g.mix(g.map(rib, .0, .5, .65, 0), colr, shade(c, .4))
        I["Sheen Weight"].default_value = .5
    elif kind == "cord":
        rib = g.wave(co, 9 * k, "X", .15)
        h, strength, dist = g.math("ADD", rib, g.math("MULTIPLY", g.noise(co, 2.2, 3), 1.2)), .7, .035
        colr = g.mix(g.map(rib, .0, .4, .6, 0), colr, shade(c, .45))
        I["Sheen Weight"].default_value = .4
    elif kind == "leather":
        v, _ = g.voro(co, 26 * k)
        h = g.math("ADD", g.math("MULTIPLY", v, .5), g.math("MULTIPLY", g.noise(co, 3.4 * k, 4), 1.0))
        strength, dist = .5, .045
        colr = g.mix(g.math("MULTIPLY", wear, .55), colr, lin(worn) if worn else shade(c, 1.9, .75))
    elif kind == "wood":
        s = g.scale(co, (1, 1, .12)) if k > 0 else g.scale(co, (.12, 1, 1))
        kk = abs(k)
        w = g.noise(s, 9 * kk, 6, .62, .5)
        ring = g.wave(s, 3.2 * kk, "X" if k > 0 else "Z", 5, dscale=1.4)
        h = g.math("ADD", w, g.math("MULTIPLY", ring, .5))
        strength, dist = .55, .05
        colr = g.mix(g.map(w, .4, .62), shade(c, .45, 1.1), colr)
        colr = g.mix(g.math("MULTIPLY", wear, .5), colr, lin(worn) if worn else shade(c, 1.7, .8))
    elif kind in ("plaster", "stone"):
        n1 = g.noise(co, 5 * k, 7, .65)
        h, strength, dist = n1, .6, .08 if kind == "stone" else .04
        colr = g.mix(g.map(g.noise(co, 14 * k, 5), .4, .7, 0, .5), colr, shade(c, .5))
        colr = g.mix(g.math("MULTIPLY", wear, .5), colr, shade(c, 1.6, .7))
    elif kind == "metal":
        I["Metallic"].default_value = metal or 1.0
        h, strength, dist = g.noise(co, 9 * k, 5), .25, .03
        g.put(I["Roughness"], g.map(big, 0, 1, R, R + .25))
        colr = g.mix(g.math("MULTIPLY", wear, .7), colr, shade(c, 1.8, .8))
    elif kind == "fleece":
        v, _ = g.voro(co, 9 * k)
        h = g.math("ADD", g.math("SUBTRACT", 1.0, v), g.math("MULTIPLY", g.noise(co, 30 * k, 3), .5))
        strength, dist = .7, .05
        colr = g.mix(g.map(v, .25, .75, 0, .75), colr, shade(c, .55, 1.3))
        I["Sheen Weight"].default_value = .8
        I["Subsurface Weight"].default_value, I["Subsurface Scale"].default_value = .15, .06
    elif kind == "hair":                                                                                    # wear runs root to tip along each lock
        st = g.noise(g.scale(co, (1, 1, .25)), 22 * k, 3)
        colr = g.mix(g.map(st, .4, .62), shade(c, .5), shade(c, 1.35))
        colr = g.mix(g.map(wear, .35, 1.0, 0, .8), colr, shade(c, 2.3, .9))
        h, strength, dist = st, .35, .02
        I["Coat Weight"].default_value = .25
    elif kind == "skin":
        colr = g.mix(g.map(big, 0, 1, 0, .22), shade(c, 1.04), shade(c, .86, 1.25))
        I["Subsurface Weight"].default_value, I["Subsurface Radius"].default_value, I["Subsurface Scale"].default_value = .22, (1, .35, .2), .12
    elif kind == "snow":
        lump = g.noise(co, 1.6 * k, 6, .6)
        fine = g.noise(co, 15 * k, 4, .7)
        h = g.math("ADD", g.math("MULTIPLY", lump, 1.0), g.math("MULTIPLY", fine, .16))
        strength, dist = .75, .22 / k
        colr = g.mix(g.map(lump, .35, .62), shade(c, .72, 1.6), c)
        I["Subsurface Weight"].default_value, I["Subsurface Radius"].default_value, I["Subsurface Scale"].default_value = .3, (.5, .7, 1.0), .12
        sp, sc = g.voro(co, 34 * k)                                                                         # sparkle: a few grains catch the light
        sep = g.N("ShaderNodeSeparateColor")
        g.L(sc, sep.inputs[0])
        cd = g.N("ShaderNodeCameraData").outputs["View Distance"]
        on = g.math("MULTIPLY", g.math("MULTIPLY", g.math("GREATER_THAN", sep.outputs[0], .965), g.map(sp, .12, .28, 1, 0)), g.map(cd, 6, 26, 1, 0))
        I["Emission Color"].default_value = (*lin("#FFF1D8"), 1)
        g.put(I["Emission Strength"], g.math("MULTIPLY", on, 2.2))
    elif kind == "ice":
        I["Coat Weight"].default_value = .6
        I["Subsurface Weight"].default_value, I["Subsurface Scale"].default_value = .5, .2
        h, strength, dist = g.noise(co, 3 * k, 3), .3, .05
    elif kind == "paint":
        n1 = g.noise(co, 11 * k, 6, .7)
        colr = g.mix(g.math("MULTIPLY", g.map(g.math("ADD", n1, g.math("MULTIPLY", wear, .32)), .66, .74), .9), colr, lin(worn or "#8A6A4A"))    # chipped to the wood
        h, strength, dist = n1, .25, .03
    g.L(colr, I["Base Color"])
    if kind != "metal":
        I["Roughness"].default_value = R
    if h is not None:
        bp = g.N("ShaderNodeBump")
        g.L(h, bp.inputs["Height"])
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = strength, dist
        g.L(bp.outputs["Normal"], I["Normal"])
    if glow:
        I["Emission Color"].default_value = (*c, 1)
        I["Emission Strength"].default_value = glow
    finish(m, g)
    return m


def glowmat(col, power, name="glow"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = principled(m)
    b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*lin(col), 1)
    b.inputs["Emission Strength"].default_value = power
    return m


def folds(amount=.03, freq=2.2, seed=0, lo=None, hi=None):
    """Real cloth folds: pushes points in and out, more near the ends lo and hi (heights) if they are given."""
    def f(v):
        n = N3.noise(Vector((v.x * freq, v.y * freq, v.z * freq * .55)) + Vector((seed, seed * 2.7, 0)))
        r = 1 - abs(N3.noise(Vector((v.x * freq * .7, v.y * freq * .7, v.z * freq * 1.9)) + Vector((0, seed * 1.9, 5)))) * 2
        a = amount * (n + .7 * max(0, r - .5))
        d = Vector((v.x, v.y, 0))
        return v + (d.normalized() * a if d.length > 1e-6 else Vector())
    return f
