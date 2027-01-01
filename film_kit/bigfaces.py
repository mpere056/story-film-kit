"""Big faces: expressions you can tell apart on a phone. The same people and paint as faces.py, but the mouth goes up to half the head, the eyes change shape one by one, and the brows travel.
    python film_kit/bigfaces.py boy girl        -> faces/WHO_b-NAME.png, and faces/_big_WHO.jpg to look at (large, and at phone size). With no names: everybody in WHO
In a scene: (time, "b-cheese"). Talking with a feeling: moodf("a2", "cheese") in stage.py, which uses "b-cheese.ah", ".ee", ".oh" and ".mm". The moods are in MOODS."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
from faces import HERE, LINE, WHO, W, bez, stroke

MIX = lambda a, b, k: tuple(int(x + (y - x) * k) for x, y in zip(a, b))
# an eye: h how open, w how wide, top 0..1 lid down, slant lid (plus: angry, inner end lower), low 0..1 cheek pushed up, pup size of the iris, gx gy where it looks (gx minus: our left)
EYE = dict(h=1.0, w=1.0, top=0.0, slant=0.0, low=0.0, pup=1.0, gx=0.0, gy=0.0, shut=None)
BROW = dict(up=0.0, ang=0.0, bow=1.0)                                       # up: height, ang: plus = angry (inner end down), bow: how curved
EXP = {
    "calm": dict(mouth="mm"),
    "unsure": dict(l=dict(top=.10), r=dict(top=.46), bl=dict(up=.085, ang=-.02, bow=1.5), br=dict(up=-.02, ang=.03, bow=.4), mouth="skew"),
    "really": dict(e=dict(top=.52), b=dict(up=-.030, ang=.0, bow=.1), br=dict(up=.045, bow=.5), mouth="line"),
    "suspect": dict(e=dict(top=.44, low=.34, slant=.12, pup=.92), b=dict(up=-.035, ang=.07, bow=.2), mouth="skew"),
    "cross": dict(e=dict(top=.26, slant=.34, pup=.86), b=dict(up=-.045, ang=.125, bow=.1), mouth="downturn"),
    "furious": dict(e=dict(h=1.10, top=.18, slant=.40, pup=.62), b=dict(up=-.035, ang=.155, bow=.0), mouth="gnash"),
    "fright": dict(e=dict(h=1.34, w=1.08, pup=.46), b=dict(up=.105, ang=-.075, bow=1.1), mouth="yell"),
    "gasp": dict(e=dict(h=1.28, w=1.06, pup=.60), b=dict(up=.100, ang=-.02, bow=1.5), mouth="gasp"),
    "yikes": dict(e=dict(h=1.16, pup=.56), b=dict(up=.060, ang=-.095, bow=.6), mouth="yikes"),
    "caught": dict(e=dict(h=1.22, pup=.52, gx=-.52), b=dict(up=.085, ang=-.07, bow=1.0), mouth="stuffed"),
    "innocent": dict(e=dict(h=1.10, pup=1.12, gy=-.30), b=dict(up=.090, ang=-.045, bow=1.6), mouth="whistle"),
    "cheese": dict(e=dict(h=1.10, pup=.66, low=.14), b=dict(up=.075, ang=-.075, bow=1.1), mouth="cheese"),
    "wobble": dict(e=dict(h=1.14, pup=.80, low=.10), b=dict(up=.050, ang=-.120, bow=.5), mouth="wobble"),
    "cry": dict(e=dict(shut="sad"), b=dict(up=.030, ang=-.140, bow=.4), mouth="wail"),
    "joy": dict(e=dict(shut="happy"), b=dict(up=.075, bow=1.6), mouth="laugh"),
    "delight": dict(e=dict(h=1.16, pup=1.20, low=.18), b=dict(up=.090, bow=1.6), mouth="laugh"),
    "smug": dict(e=dict(top=.46, low=.20), b=dict(up=.035, ang=.02, bow=.9), mouth="smug"),
    "sly": dict(e=dict(top=.40, low=.22, gx=.42, slant=.12), b=dict(up=-.015, ang=.075, bow=.4), bl=dict(up=.055, ang=.05, bow=1.0), mouth="smug"),
    "yuck": dict(l=dict(top=.44, low=.52), r=dict(top=.18, low=.44), bl=dict(up=-.045, ang=.08, bow=.2), br=dict(up=.03, ang=-.03), mouth="bleh"),
    "roar": dict(e=dict(h=1.10, top=.16, slant=.30, pup=.70), b=dict(up=-.030, ang=.145, bow=.0), mouth="yell"),
    "sad": dict(e=dict(top=.16, slant=-.30, pup=1.10, gy=.20), b=dict(up=.025, ang=-.125, bow=.5), mouth="downturn"),
    "blink": dict(e=dict(shut="flat"), mouth="mm"),
    "lookdown": dict(e=dict(top=.34, gy=.46, pup=.92), b=dict(up=.030, bow=.8), mouth="line"),
}
MOODS = {"calm": EXP["calm"], "really": EXP["really"], "suspect": EXP["suspect"], "cross": EXP["cross"], "cheese": EXP["cheese"], "yikes": EXP["yikes"], "wobble": EXP["wobble"], "smug": EXP["smug"], "delight": EXP["delight"], "fright": EXP["fright"], "sad": EXP["sad"]}
EXP.update({f"{m}.{s}": {**v, "mouth": s} for m, v in MOODS.items() for s in ("ah", "ee", "oh", "mm")})
# open mouths: top line, bottom line (corner to corner), teeth above, teeth below, tongue. x from the middle, y down from the mouth's place, in face widths
OPEN = {"ah": ([(-.125, -.030), (0, -.052), (.125, -.030)], [(.125, -.030), (.110, .140), (-.110, .140), (-.125, -.030)], .030, 0, 1),
        "ee": ([(-.170, -.036), (0, -.024), (.170, -.036)], [(.170, -.036), (.140, .078), (-.140, .078), (-.170, -.036)], .040, .0, 1),
        "oh": ([(-.078, .010), (-.080, -.092), (.080, -.092), (.078, .010)], [(.078, .010), (.080, .112), (-.080, .112), (-.078, .010)], 0, 0, 1),
        "gasp": ([(-.088, .020), (-.095, -.120), (.095, -.120), (.088, .020)], [(.088, .020), (.115, .170), (-.115, .170), (-.088, .020)], .0, 0, 1),
        "yell": ([(-.190, -.050), (-.10, -.105), (.10, -.105), (.190, -.050)], [(.190, -.050), (.270, .190), (-.270, .190), (-.190, -.050)], .046, 0, 1),
        "laugh": ([(-.225, -.070), (0, -.030), (.225, -.070)], [(.225, -.070), (.190, .200), (-.190, .200), (-.225, -.070)], .048, 0, 1),
        "wail": ([(-.170, .020), (-.10, -.110), (.10, -.110), (.170, .020)], [(.170, .020), (.230, .135), (.06, .080), (-.06, .080), (-.230, .135), (-.170, .020)], .030, 0, 1),
        "bleh": ([(-.130, -.012), (0, .004), (.130, -.030)], [(.130, -.030), (.110, .070), (-.110, .070), (-.130, -.012)], .0, 0, 2),
        "cheese": ([(-.235, -.074), (-.08, -.012), (.08, -.012), (.235, -.074)], [(.235, -.074), (.215, .115), (-.215, .115), (-.235, -.074)], 9, 0, 0),
        "yikes": ([(-.205, -.026), (0, -.046), (.205, -.026)], [(.205, -.026), (.235, .070), (.05, .050), (-.05, .050), (-.235, .070), (-.205, -.026)], 9, 0, 0),
        "gnash": ([(-.195, -.010), (-.10, -.075), (.10, -.075), (.195, -.010)], [(.195, -.010), (.235, .100), (.05, .060), (-.05, .060), (-.235, .100), (-.195, -.010)], 9, 0, 0)}
SHUT = {"mm": [(-.090, -.006), (-.03, .016), (.03, .016), (.090, -.006)], "line": [(-.130, .004), (0, .000), (.130, .004)], "skew": [(-.120, .030), (-.04, .022), (.05, -.010), (.135, -.030)],
        "downturn": [(-.140, .050), (-.07, -.045), (.07, -.045), (.140, .050)], "smug": [(-.120, .000), (-.02, .058), (.09, .036), (.165, -.062)], "wobble": []}


def eye(im, d, s, Q, e):
    k = Q["eye"]
    cx, cy, w, h = W * (.5 + s * .205), W * .455, W * .106 * k * e["w"], W * .134 * k * e["h"]
    if e["shut"]:
        up = {"happy": -1, "sad": 1, "flat": .35}[e["shut"]]
        stroke(d, bez([(cx - w * 1.08, cy + .22 * h * (up < 0)), (cx - w * .5, cy + up * h * .62), (cx + w * .5, cy + up * h * .62), (cx + w * 1.08, cy + .22 * h * (up < 0))]), W * .018, W * .044, W * .018, LINE)
        return
    E = bez([(cx - w, cy), (cx - w * 1.06, cy - h * 1.34), (cx + w * 1.06, cy - h * 1.34), (cx + w, cy)]) + bez([(cx + w, cy), (cx + w * 1.02, cy + h * 1.24), (cx - w * 1.02, cy + h * 1.24), (cx - w, cy)])
    ball = Image.new("L", (W, W), 0)
    ImageDraw.Draw(ball).polygon(E, fill=255)
    lidY = lambda x: cy - h + 2 * h * e["top"] + e["slant"] * h * (-(x - cx) / w * s) * .75      # inner end lower when slant is above zero
    lowY = lambda x: cy + h * .93 - 1.5 * h * e["low"] + ((x - cx) / w) ** 2 * h * .20
    skin = MIX((238, 176, 140), Q["nose"], .30)
    paint = Image.new("RGBA", (W, W), (253, 251, 247, 255))
    p = ImageDraw.Draw(paint)
    r = W * .066 * k * e["pup"]
    ix, iy = cx + e["gx"] * w * .92, cy + e["gy"] * h * .8 + h * .04
    if e["top"] > .3:
        iy = max(iy, lidY(cx) + r * .62)
    sh = [(x, max(lidY(x), cy - h) + h * .30) for x in range(int(cx - w * 1.1), int(cx + w * 1.1), 8)]
    p.polygon([(cx - w * 1.1, cy - h * 1.6), *sh, (cx + w * 1.1, cy - h * 1.6)], fill=(212, 206, 220, 255))
    for q, c in ((1.0, LINE), (.86, Q["iris"])):
        p.ellipse((ix - r * q, iy - r * 1.10 * q, ix + r * q, iy + r * 1.10 * q), fill=c)
    p.pieslice((ix - r * .86, iy - r * .95, ix + r * .86, iy + r * .95), 20, 160, fill=Q["iris2"])
    p.ellipse((ix - r * .48, iy - r * .54, ix + r * .48, iy + r * .54), fill=(20, 12, 12))
    g = max(r * .30, W * .012)
    p.ellipse((ix - r * .40 - g, iy - r * .48 - g, ix - r * .40 + g, iy - r * .48 + g), fill="white")
    X = [cx - w * 1.15 + i * w * 2.3 / 80 for i in range(81)]
    p.polygon([(X[0], cy - h * 1.6), *[(x, lidY(x)) for x in X], (X[-1], cy - h * 1.6)], fill=skin) if e["top"] > 0 or e["slant"] else None
    p.polygon([(X[0], cy + h * 1.6), *[(x, lowY(x)) for x in X], (X[-1], cy + h * 1.6)], fill=skin) if e["low"] else None
    im.paste(paint, (0, 0), ball)
    a = ball.load()
    n = len(E) // 2
    stroke(d, E[:n], W * .014, W * .030, W * .014, LINE), stroke(d, E[n:], W * .012, W * .012, W * .012, MIX(LINE, Q["nose"], .35))
    if e["top"] > 0 or e["slant"]:
        P = [(x, lidY(x)) for x in X if 0 < lidY(x) < W and a[int(x), int(max(0, lidY(x)))]]
        len(P) > 4 and stroke(d, P, W * .026, W * .036, W * .026, LINE)
    if e["low"]:
        P = [(x, lowY(x)) for x in X if a[int(x), int(min(W - 1, lowY(x)))]]
        len(P) > 4 and stroke(d, P, W * .012, W * .016, W * .012, MIX(LINE, Q["nose"], .3))
    if Q["lash"]:
        for u, dx, dy in ((1.0, .34, -.10), (.86, .34, -.34)):
            x0, y0 = cx + s * u * w, cy - h * (.05 + (1 - u) * 3)
            stroke(d, bez([(x0, y0), (x0 + s * dx * w * .5, y0 + dy * h * .3), (x0 + s * dx * w, y0 + dy * h)]), W * .024, W * .015, W * .004, LINE)


def face(who, name):
    Q, x = {**WHO["_"], **WHO[who]}, EXP[name]
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if Q["blush"] or name in ("cheese", "caught", "joy", "delight"):
        c = Q["blush"] or (236, 104, 92)
        bl = Image.new("RGBA", (W, W), (*c, 0))
        z = ImageDraw.Draw(bl)
        for q in (.185, .815):
            z.ellipse(((q - .075) * W, .60 * W, (q + .075) * W, .70 * W), fill=(*c, 110))
        im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(26)))
        d = ImageDraw.Draw(im)
    for s, one, br in ((-1, "l", "bl"), (1, "r", "br")):
        eye(im, d, s, Q, {**EYE, **x.get("e", {}), **x.get(one, {})})
        b = {**BROW, **x.get("b", {}), **x.get(br, {})}
        by, X = W * (.268 - b["up"]), lambda u: W * (.5 + s * .205) + s * u * W * .106
        inn, out = by + b["ang"] * W * .62, by - b["ang"] * W * .42
        stroke(d, bez([(X(-1.05), inn), (X(-.3), by * .4 + inn * .6 - W * .030 * b["bow"]), (X(.5), by * .4 + out * .6 - W * .034 * b["bow"]), (X(1.25), out + W * .014)]), W * .050 * Q["browk"], W * .064 * Q["browk"], W * .026 * Q["browk"], Q["brow"])
    for u, v in () if not Q["freckles"] else ((.40, .605), (.435, .630), (.365, .632), (.60, .605), (.565, .630), (.635, .632)):
        d.ellipse((u * W - W * .008, v * W - W * .008, u * W + W * .008, v * W + W * .008), fill=(*Q["freckles"], 225))
    stroke(d, bez([(W * .492, W * .590), (W * .509, W * .616), (W * .49, W * .624)]), W * .006, W * .011, W * .006, Q["nose"])
    m, cx, cy = x["mouth"], W * .5, W * .775
    if m in SHUT:
        pts = [(cx + (-.150 + .300 * i / 200) * W, cy + .026 * math.sin(i / 200 * math.tau * 2.5) * W) for i in range(201)] if m == "wobble" else bez([(cx + a * W, cy + b * W) for a, b in SHUT[m]])
        stroke(d, pts, W * .016, W * .030, W * .016, LINE)
    elif m == "whistle":
        d.ellipse((cx - W * .046, cy - W * .036, cx + W * .046, cy + W * .058), fill=LINE), d.ellipse((cx - W * .022, cy - W * .012, cx + W * .022, cy + W * .034), fill=(110, 34, 36))
    elif m == "stuffed":                                                     # both cheeks full, crumbs all round
        for s in (-1, 1):
            stroke(d, bez([(cx + s * W * .200, cy - W * .085), (cx + s * W * .310, cy - W * .045), (cx + s * W * .310, cy + W * .075), (cx + s * W * .190, cy + W * .120)]), W * .008, W * .026, W * .008, MIX(LINE, Q["nose"], .45))
        stroke(d, bez([(cx - W * .062, cy + W * .008), (cx - W * .02, cy - W * .034), (cx + W * .02, cy - W * .034), (cx + W * .062, cy + W * .008)]), W * .018, W * .030, W * .018, LINE)
    else:
        top, bot, up, _, tongue = OPEN[m]
        P = lambda L: bez([(cx + a * W, cy + b * W) for a, b in L])
        A, B = P(top), P(bot)
        mk = Image.new("L", (W, W), 0)
        ImageDraw.Draw(mk).polygon(A + B, fill=255)
        rim = mk.resize((W // 4, W // 4), Image.LANCZOS).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0).resize((W, W), Image.LANCZOS)
        im.paste(Image.new("RGBA", (W, W), (*LINE, 255)), (0, 0), rim)
        ins = Image.new("RGBA", (W, W), (104, 26, 34, 255))
        z = ImageDraw.Draw(ins)
        ys = [b for _, b in A + B]
        y0, y1 = min(ys), max(ys)
        if tongue:
            hw = max(a for a, _ in B) - cx
            z.ellipse((cx - hw * .70, y1 - (y1 - y0) * .40, cx + hw * .70, y1 + (y1 - y0) * .40), fill=(232, 112, 112))
        if up == 9:                                                          # all teeth
            z.rectangle((0, 0, W, W), fill=(253, 251, 245))
            mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(A, reversed(B))]
            stroke(z, mid, W * .007, W * .007, W * .007, (168, 150, 156))
            for i in range(-4, 5):
                z.line((cx + i * W * .052, y0, cx + i * W * .048, y1), fill=(190, 174, 178), width=9)
        elif up:
            z.polygon(A + [(a, b + up * W) for a, b in reversed(A)], fill=(253, 251, 245))
        im.paste(ins, (0, 0), mk)
        if tongue == 2:                                                      # and it hangs out
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((cx - W * .062, cy + W * .012, cx + W * .062, cy + W * .150), W * .060, fill=LINE), d.rounded_rectangle((cx - W * .050, cy + W * .010, cx + W * .050, cy + W * .137), W * .050, fill=(236, 112, 116))
            d.line((cx, cy + W * .03, cx, cy + W * .10), fill=(196, 78, 88), width=int(W * .009))
    im.resize((768, 768), Image.LANCZOS).save(os.path.join(HERE, "faces", f"{who}_b-{name}.png"))


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    ask = sys.argv[1:] or [w for w in WHO if w != "_"]
    with ProcessPoolExecutor(8) as p:
        list(p.map(face, *zip(*[(w, e) for w in ask for e in EXP])))
    for w in ask:
        N = [e for e in EXP if "." not in e] + ["really.ah", "suspect.ee", "cheese.oh", "yikes.ah", "wobble.oh"]
        s = Image.new("RGB", (7 * 230, 4 * 250 + 90), (240, 196, 164))
        for i, e in enumerate(N):
            a = Image.open(os.path.join(HERE, "faces", f"{w}_b-{e}.png"))
            s.paste(a.resize((228, 228)), (i % 7 * 230, i // 7 * 250), a.resize((228, 228))), s.paste(a.resize((56, 56)), (i * 57, 1015), a.resize((56, 56)))
            ImageDraw.Draw(s).text((i % 7 * 230 + 8, i // 7 * 250 + 232), e, fill=(40, 20, 20))
        s.save(os.path.join(HERE, "faces", f"_big_{w}.jpg"))
