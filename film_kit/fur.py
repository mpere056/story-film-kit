"""Real fur: tens of thousands of strands (Blender hair curves), bunched into locks, darker at the root. Blobs: round bodies melted together from balls.
fur(mesh_object, parent, ...) covers a mesh. mask(point, normal) -> 0..1 leaves places bare. comb(point, normal) -> direction the hair lies."""
from base import *


def blob(name, balls, voxel=.12, smooth=6, parent=None, mat=None, cut=None):
    """balls: (x, y, z, r) or (x, y, z, rx, ry, rz). Melts them into one smooth skin."""
    b = Bag()
    for s in balls:
        r = s[3:] if len(s) == 6 else (s[3],) * 3
        b.add(ball(1, 24), mat or surf("#888888"), M(s[:3], k=r), tone=.1)
    o = b.obj(name, parent)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", voxel, True
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = .5, smooth
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    if mat and not me.materials:
        me.materials.append(mat)
    for n in ("wear", "tone"):
        if n not in me.attributes:
            me.attributes.new(n, "FLOAT", "POINT")
    return o


def furmat(root, tip, name="fur", rough=.5, tipat=.75, warm=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    g, b = G(m), principled(m)
    hi = g.N("ShaderNodeHairInfo")
    at = g.N("ShaderNodeAttribute")
    at.attribute_name = "lockid"
    along = g.map(hi.outputs["Intercept"], .0, tipat)
    c = g.mix(along, lin(root), lin(tip))
    c = g.mix(g.math("MULTIPLY", at.outputs["Fac"], .30), c, lin(warm or root))
    g.L(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = .25
    b.inputs["Sheen Weight"].default_value = .3
    finish(m, g)
    return m


def sample(me, n, rng):
    """n points spread evenly over a mesh, with smooth normals."""
    me.calc_loop_triangles()
    nv, nt = len(me.vertices), len(me.loop_triangles)
    co, no, tr = np.empty(nv * 3, np.float32), np.empty(nv * 3, np.float32), np.empty(nt * 3, np.int32)
    me.vertices.foreach_get("co", co), me.vertices.foreach_get("normal", no), me.loop_triangles.foreach_get("vertices", tr)
    co, no, tr = co.reshape(-1, 3), no.reshape(-1, 3), tr.reshape(-1, 3)
    a, b, c = co[tr[:, 0]], co[tr[:, 1]], co[tr[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    k = rng.choice(nt, n, p=ar / ar.sum())
    u, v = rng.random(n), rng.random(n)
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    w = np.stack([1 - u - v, u, v], 1)
    P = (w[:, :1] * a[k] + w[:, 1:2] * b[k] + w[:, 2:] * c[k])
    N = (w[:, :1] * no[tr[k, 0]] + w[:, 1:2] * no[tr[k, 1]] + w[:, 2:] * no[tr[k, 2]])
    return P, N / np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]


unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]


def fur(o, parent, mat, n=20000, long_=.5, locks=700, lift=.45, bunch=.75, thick=.012, droop=.35, comb=None, mask=None, seg=6, seed=1, length=None, curl=.10, name="fur"):
    """n strands gathered into `locks` tufts. lift: 0 lies flat, 1 stands up. droop: how far gravity (-Z) bends it."""
    rng = np.random.default_rng(seed)
    P, N = sample(o.data, n, rng)
    if mask is not None:
        q = mask(P, N)
        k = rng.random(len(P)) < q
        P, N = P[k], N[k]
    n = len(P)
    LP, LN = P[rng.choice(n, min(locks, n), replace=False)], None
    from mathutils import kdtree
    kd = kdtree.KDTree(len(LP))
    for i, p in enumerate(LP):
        kd.insert(p, i)
    kd.balance()
    near = np.array([kd.find(p)[1] for p in P])
    cmb = comb(P, N) if comb else np.tile(np.array([0, 0, -1.0]), (n, 1))
    cmb = cmb - N * (cmb * N).sum(1)[:, None]
    lr = rng.normal(size=(len(LP), 3)) * .35
    D = unit(unit(cmb + lr[near]) * (1 - lift) + N * lift + rng.normal(size=(n, 3)) * .06)
    # each lock leads to its own tip
    cnt = np.maximum(np.bincount(near, minlength=len(LP)), 1)[:, None]
    mean = lambda x: np.stack([np.bincount(near, x[:, i], len(LP)) for i in range(3)], 1) / cnt
    cp, cd = mean(P), unit(mean(D))
    ll = long_ * rng.uniform(.75, 1.25, len(LP))
    if length is not None:
        ll = ll * length(cp)
    L = ll[near] * rng.uniform(.72, 1.05, n)
    side = unit(np.cross(cd, rng.normal(size=cd.shape)))
    t = np.linspace(0, 1, seg)
    out = np.empty((n, seg, 3), np.float32)
    for j, u in enumerate(t):
        own = P + D * (L * u)[:, None]
        lead = cp[near] + cd[near] * (L * u)[:, None]
        k = bunch * u ** .8
        c = own * (1 - k) + lead * k
        c += side[near] * (curl * L * u * u)[:, None]
        c[:, 2] -= droop * L * u * u
        out[:, j] = c
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([seg] * n)
    hc.position_data.foreach_set("vector", out.ravel())
    r = np.tile(thick * np.array([1.0, 1.0, .9, .7, .45, .12])[np.linspace(0, 5, seg).round().astype(int)], n) if seg != 6 else np.tile(thick * np.array([1, 1, .92, .75, .5, .12]), n)
    ra = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
    ra.data.foreach_set("value", r.astype(np.float32))
    hc.attributes.new("lockid", "FLOAT", "CURVE").data.foreach_set("value", rng.random(len(LP))[near].astype(np.float32))
    hc.materials.append(mat)
    ob = link(bpy.data.objects.new(name, hc), parent)
    ob.location, ob.rotation_euler, ob.scale = o.location, o.rotation_euler, o.scale
    return ob
