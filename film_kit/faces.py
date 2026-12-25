"""Everybody's faces, painted big and shrunk: WHO has each person's eyes, brows, lashes and freckles, EXPR the expressions. python faces.py  -> faces/WHO_EXPR.png"""
import os

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W = 2048
LINE, IRIS, IRIS2, BROW = (38, 24, 22), (150, 98, 34), (222, 164, 72), (92, 48, 22)


def bez(p, n=260):
    out = []
    for i in range(n + 1):
        t, q = i / n, [tuple(map(float, x)) for x in p]
        while len(q) > 1:
            q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out


def stroke(d, pts, w0, w1, w2, col):
    n = len(pts) - 1
    for i, (x, y) in enumerate(pts):
        t = i / n
        r = ((w0 * (1 - t) ** 2 + 2 * w1 * t * (1 - t) + w2 * t * t)) / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def face(who, expr):
    Q = {**WHO["_"], **WHO[who]}
    e = {**dict(gaze=(0, 0), open_=1.0, brow=0.0, tilt=0.0, mouth="small", squint=0.0), **EXPR[expr]}
    gaze, open_, brow, tilt, mouth, squint = (e[k] for k in ("gaze", "open_", "brow", "tilt", "mouth", "squint"))
    BROW, IRIS, IRIS2, bk, lash, ek = Q["brow"], Q["iris"], Q["iris2"], Q["browk"], Q["lash"], Q["eye"]
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        cx, cy, w, h = W * (.5 + s * .205), W * .47, W * .098 * ek, W * .122 * ek * open_
        X = lambda u: cx + s * u * w            # u: -1 nose side, 1 outer side
        if open_ > .15:
            top = bez([(X(-1.0), cy + h * .28), (X(-.75), cy - h * (1.25 - squint * .5)), (X(.6), cy - h * (1.45 - squint * .6)), (X(1.12), cy - h * .02)])
            bot = bez([(X(1.12), cy - h * .02), (X(.75), cy + h * (1.22 - squint)), (X(-.6), cy + h * (1.25 - squint)), (X(-1.0), cy + h * .28)])
            mask = Image.new("L", (W, W), 0)
            ImageDraw.Draw(mask).polygon(top + bot, fill=255)
            eye = Image.new("RGBA", (W, W), (252, 250, 246, 255))
            e = ImageDraw.Draw(eye)
            e.polygon(top + [(X(1.12), cy - h * .02 + h * .3)] + [(x, y + h * .34) for x, y in reversed(top)], fill=(206, 200, 212, 255))    # the lid's shade
            ix, iy, r = cx + gaze[0] * w, cy + gaze[1] * h + h * .02, W * .071 * ek
            e.ellipse((ix - r, iy - r * 1.12, ix + r, iy + r * 1.12), fill=LINE)
            r2 = r * .86
            e.ellipse((ix - r2, iy - r2 * 1.12, ix + r2, iy + r2 * 1.12), fill=IRIS)
            e.pieslice((ix - r2, iy - r2 * 1.12, ix + r2, iy + r2 * 1.12), 20, 160, fill=IRIS2)
            r3 = r * .46
            e.ellipse((ix - r3, iy - r3 * 1.15, ix + r3, iy + r3 * 1.15), fill=(24, 14, 14))
            r4 = r * .30
            e.ellipse((ix - r * .42 - r4, iy - r * .5 - r4, ix - r * .42 + r4, iy - r * .5 + r4), fill="white")
            r5 = r * .15
            e.ellipse((ix + r * .4 - r5, iy + r * .45 - r5, ix + r * .4 + r5, iy + r * .45 + r5), fill=(255, 244, 220))
            im.paste(eye, (0, 0), mask)
            stroke(d, top, W * .014, W * .042, W * .020, LINE)
            stroke(d, bot, W * .010, W * .006, W * .006, (92, 60, 52))
        else:
            stroke(d, bez([(X(-1.0), cy + h * .2), (X(-.3), cy + W * .035), (X(.5), cy + W * .035), (X(1.1), cy)]), W * .014, W * .034, W * .014, LINE)
        if lash and open_ > .15:                 # three lashes at the outer corner
            for u, dx, dy in ((1.06, .30, -.10), (.92, .34, -.34), (.70, .26, -.52)):
                x0, y0 = X(u), cy - h * (.02 + (1.06 - u) * 1.9)
                stroke(d, bez([(x0, y0), (x0 + s * dx * w * .5, y0 + dy * h * .3), (x0 + s * dx * w * 1.1, y0 + dy * h * 1.0)]), W * .026, W * .016, W * .004, LINE)
        elif lash:
            for u in (.35, .75, 1.1):
                stroke(d, bez([(X(u), cy + W * .020), (X(u + .08), cy + W * .04), (X(u + .22), cy + W * .052)]), W * .018, W * .012, W * .004, LINE)
        by = W * (.285 - brow)
        stroke(d, bez([(X(-1.05), by + tilt * W * .6), (X(-.2), by - W * .012), (X(.5), by - W * .022), (X(1.25), by - tilt * W * .3 + W * .018)]), W * .040 * bk, W * .058 * bk, W * .022 * bk, BROW)
    if Q["blush"]:
        bl = Image.new("RGBA", (W, W), (*Q["blush"], 0))
        z = ImageDraw.Draw(bl)
        for x in (.215, .785):
            z.ellipse(((x - .07) * W, .60 * W, (x + .07) * W, .69 * W), fill=(*Q["blush"], 105))
        im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(26)))
        d = ImageDraw.Draw(im)
    if Q["old"]:                                                         # laughter lines
        for s in (-1, 1):
            for a, b, c in (((.355, .49), (.385, .50), (.405, .525)), ((.36, .53), (.385, .545), (.40, .57)), ((.10, .62), (.135, .68), (.125, .755))):
                stroke(d, bez([(W * (.5 + s * p_[0]), W * p_[1]) for p_ in (a, b, c)]), W * .004, W * .009, W * .004, Q["nose"])
    for x, y in () if not Q["freckles"] else ((.40, .615), (.435, .642), (.36, .64), (.60, .615), (.565, .642), (.64, .64)):
        r = W * .0075
        d.ellipse((x * W - r, y * W - r, x * W + r, y * W + r), fill=(*Q["freckles"], 220))
    stroke(d, bez([(W * .492, W * .60), (W * .507, W * .625), (W * .49, W * .632)]), W * .006, W * .010, W * .006, Q["nose"])
    m = {"small": [(.45, .765), (.49, .785), (.53, .78), (.555, .757)], "flat": [(.45, .775), (.5, .77), (.55, .775)], "smirk": [(.44, .775), (.50, .80), (.56, .775), (.59, .735)], "frown": [(.44, .80), (.47, .755), (.53, .755), (.56, .80)], "warm": [(.43, .755), (.47, .80), (.53, .80), (.57, .755)]}
    if mouth in m:
        stroke(d, bez([(x * W, y * W) for x, y in m[mouth]]), W * .010, W * .020, W * .010, LINE)
    else:
        box = {"oh": (.462, .725, .538, .835), "grin": (.41, .72, .59, .83), "grit": (.425, .745, .575, .815), "wow": (.44, .71, .56, .86), "haha": (.385, .695, .615, .86)}[mouth]
        x0, y0, x1, y1 = [v * W for v in box]
        mk = Image.new("L", (W, W), 0)
        q = ImageDraw.Draw(mk)
        if mouth in ("grin", "haha"):
            q.polygon(bez([(x0, y0), ((x0 + x1) / 2, y0 + W * .025), (x1, y0)]) + bez([(x1, y0), (x1 - W * .015, y1 + W * .035), (x0 + W * .015, y1 + W * .035), (x0, y0)]), fill=255)
        elif mouth == "grit":
            q.rounded_rectangle((x0, y0, x1, y1), W * .028, fill=255)
        else:
            q.ellipse((x0, y0, x1, y1), fill=255)
        big = mk.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.MaxFilter(11))
        im.paste(Image.new("RGBA", (W, W), (*LINE, 255)), (0, 0), big)
        ins = Image.new("RGBA", (W, W), (110, 34, 36, 255))
        z = ImageDraw.Draw(ins)
        if mouth in ("grin", "haha", "wow", "oh"):
            z.ellipse((x0 + W * .02, y1 - W * .035, x1 - W * .02, y1 + W * .07), fill=(226, 116, 110))
        if mouth in ("grin", "haha"):
            z.rectangle((x0, y0 - 9, x1, y0 + W * .030), fill=(252, 250, 244))
        if mouth == "grit":
            z.rectangle((x0, y0, x1, y1), fill=(252, 250, 244))
            z.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=(170, 150, 150), width=9)
            for i in range(1, 6):
                x = x0 + (x1 - x0) * i / 6
                z.line((x, y0, x, y1), fill=(190, 172, 170), width=7)
        im.paste(ins, (0, 0), mk)
    if Q["tash"]:                                                        # a proper baker's moustache
        for s in (-1, 1):
            for k in range(5):
                stroke(d, bez([(W * .5, W * (.665 + .006 * k)), (W * (.5 + s * .07), W * (.655 + .012 * k)), (W * (.5 + s * .15), W * (.72 + .004 * k)), (W * (.5 + s * (.215 - .012 * k)), W * (.665 + .012 * k))]), W * .034, W * .040, W * .008, Q["brow"] if k % 2 else tuple(min(255, int(c * 1.35)) for c in Q["brow"]))
    os.makedirs(os.path.join(HERE, "faces"), exist_ok=True)
    im.resize((768, 768), Image.LANCZOS).save(os.path.join(HERE, "faces", f"{who}_{expr}.png"))


WHO = {"_": dict(brow=(92, 48, 22), iris=(150, 98, 34), iris2=(222, 164, 72), browk=1.0, lash=False, eye=1.0, freckles=None, blush=None, nose=(176, 104, 78), tash=False, old=False),
       "boy": dict(brow=(66, 40, 26), iris=(56, 110, 90), iris2=(130, 196, 150), browk=1.30, eye=1.06, freckles=(196, 116, 74)),
       "girl": dict(brow=(40, 26, 22), iris=(110, 66, 30), iris2=(206, 140, 66), browk=.80, lash=True, eye=1.08, nose=(120, 72, 48)),
       "grownup": dict(brow=(84, 68, 58), iris=(80, 96, 120), iris2=(140, 166, 190), browk=1.20, eye=.86)}
EXPR = {
    "calm": dict(), "blink": dict(open_=.0), "smile": dict(mouth="smirk", brow=.012), "flat": dict(mouth="flat", tilt=-.01), "deadpan": dict(mouth="flat", open_=.72, brow=-.012, squint=.1), "deadside": dict(mouth="flat", open_=.8, gaze=(-.46, 0)), "deadside2": dict(mouth="flat", open_=.8, gaze=(.46, 0)),
    "sly": dict(gaze=(-.42, .02), mouth="smirk", tilt=.05, brow=-.012, squint=.35), "sly2": dict(gaze=(.42, .02), mouth="smirk", tilt=.05, brow=-.012, squint=.35), "proud": dict(mouth="smirk", open_=.74, brow=.03, tilt=-.015), "talk": dict(mouth="oh", brow=.012), "talk2": dict(mouth="grin", brow=.015), "wow": dict(open_=1.16, brow=.045, mouth="wow"),
    "oh": dict(open_=1.12, brow=.035, mouth="oh"), "down": dict(gaze=(0, .42), open_=.86, mouth="small"), "downo": dict(gaze=(0, .42), open_=.95, mouth="oh", brow=.02), "up": dict(gaze=(0, -.42), open_=1.12, brow=.045, mouth="oh"), "upgrin": dict(gaze=(0, -.40), open_=1.08, brow=.045, mouth="grin"),
    "grin": dict(mouth="grin", brow=.03), "grinblink": dict(mouth="grin", brow=.02, open_=0), "laugh": dict(mouth="haha", brow=.035, open_=0), "laugho": dict(mouth="haha", brow=.03, open_=.7, tilt=.02), "whisper": dict(mouth="oh", gaze=(-.38, 0), brow=.02), "side": dict(gaze=(-.46, .0)), "side2": dict(gaze=(.46, .0)), "grit": dict(mouth="grit", tilt=.085, brow=-.03, squint=.6, open_=.85),
    "sad": dict(mouth="frown", tilt=-.07, brow=.01, open_=.9), "sadown": dict(mouth="frown", tilt=-.07, gaze=(0, .42), open_=.82), "worry": dict(mouth="oh", tilt=-.075, brow=.03, open_=1.14), "hope": dict(mouth="warm", tilt=-.05, brow=.03, open_=1.08), "kind": dict(mouth="warm", tilt=-.03, brow=.01, open_=.82), "firm": dict(mouth="flat", tilt=.055, brow=-.02, squint=.25), "sing": dict(mouth="wow", open_=0, brow=.05, tilt=-.04)}
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    J = [(w, e) for w in WHO if w != "_" for e in EXPR]
    with ProcessPoolExecutor(6) as p:
        list(p.map(face, *zip(*J)))
    SK = {"girl": (168, 112, 74)}
    s = Image.new("RGB", (len(EXPR) * 130, (len(WHO) - 1) * 130), (238, 190, 156))
    for j, w in enumerate([w for w in WHO if w != "_"]):
        s.paste(SK.get(w, (240, 196, 164)), (0, j * 130, s.width, j * 130 + 130))
        for i, e in enumerate(EXPR):
            a = Image.open(os.path.join(HERE, "faces", f"{w}_{e}.png")).resize((128, 128))
            s.paste(a, (i * 130, j * 130), a)
    s.save(os.path.join(HERE, "faces", "_sheet.jpg"))
