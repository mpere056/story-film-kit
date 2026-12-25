"""Our own sound effects: snow, wood, bricks, cloth, tea, clocks, doors, wind. All made from scratch, for every video.

`python foley.py OUT_FOLDER` writes one of each, to listen to.
"""
import sys

import numpy as np
from scipy import signal as S

from core import FS, RNG, band, curve, fade, grains, modes, noise, place, room, seconds, sweep, warm, wide, write


def _add(out, x, at):
    i = int(at * FS)
    x = x[:max(0, len(out) - i)]
    out[i:i + len(x)] += x


# ------------------------------------------------------------------ wood, brick, metal, china
def wood(size=1.0, dur=0.35, dull=1.0):
    """Something wooden gets hit. size 1 = a plank; 3 = a wall; 0.4 = a clothes peg."""
    f = 330 / size ** 0.8 * RNG.uniform(0.93, 1.07)
    k = size ** 0.5
    x = modes(dur, (f, 1.62 * f, 2.76 * f, 4.1 * f, 5.4 * f), np.array((17, 26, 38, 60, 85)) / k * dull, (1, 0.6, 0.45, 0.25, 0.15))
    t = seconds(dur)
    return fade(x + band(noise(dur), 250, 3600 / k) * np.exp(-t * 95 / k) * 0.8 + band(noise(dur), hi=180) * np.exp(-t * 30 / k) * 2.2, 0.001, 0.04)


def brick(size=1.0, dur=0.25):
    f = 620 / size * RNG.uniform(0.85, 1.2)
    t = seconds(dur)
    return fade(modes(dur, (f, 2.1 * f, 3.4 * f, 5.1 * f), (38, 55, 80, 120), (0.8, 0.7, 0.5, 0.3)) + band(noise(dur), 700, 5200) * np.exp(-t * 75) * 0.8, 0.0008, 0.03)


def china(f=2350, dur=0.5, hard=1.0):
    """Cups, teapots."""
    return fade(modes(dur, (f, 1.47 * f, 2.09 * f, 2.74 * f, 3.6 * f), (13, 18, 25, 34, 50), (1, 0.6 * hard, 0.5 * hard, 0.3 * hard, 0.2)), 0.0008, 0.05)


def metal(f=1900, dur=0.12, fall=60):
    return fade(modes(dur, (f, 1.58 * f, 2.41 * f, 3.9 * f), (fall, fall * 1.3, fall * 1.7, fall * 2.2), (1, 0.7, 0.5, 0.3)), 0.0005, 0.02)


def clatter(dur=1.4, count=16, dull=1.6, bricks=0.3):
    """Planks, tiles and bricks raining down on snow: lots at first, then the last few stragglers."""
    out = np.zeros((int((dur + 0.4) * FS), 2))
    for at in sorted(RNG.random(count) ** 1.7 * dur):
        hit = brick(RNG.uniform(0.8, 1.6)) if RNG.random() < bricks else wood(RNG.uniform(0.5, 2.2), dull=dull)
        x = place(hit * RNG.uniform(0.25, 1) * (1 - 0.5 * at / dur), RNG.uniform(-0.8, 0.8))
        i = int(at * FS)
        out[i:i + len(x)] += x[:len(out) - i]
    return out


# ------------------------------------------------------------------ snow
def step(hard=1.0, dur=0.28):
    """A boot in snow: it gives, then it squeaks and packs."""
    x = grains(dur, 420, 900, 4200, (0.002, 0.008), ((0, 0.2), (0.12, 1), (0.35, 0.5), (0.55, 0.8), (1, 0))) * 1.5
    t = seconds(dur)
    thump = band(noise(dur), 70, 260) * np.exp(-((t - 0.04) / 0.03) ** 2) * 1.6
    return fade(x[:len(t)] + thump, 0.004, 0.05) * hard


def pat(dur=0.14):
    """A mitten on packed snow."""
    t = seconds(dur)
    return fade(band(noise(dur), 120, 900) * np.exp(-t * 48) + grains(dur, 300, 1500, 5000)[:len(t)] * 0.3, 0.002, 0.04)


def powder(dur=1.2):
    """Fine snow hissing down."""
    x = grains(dur, 1500, 2600, 9500, (0.0006, 0.002), ((0, 1), (0.25, 0.8), (1, 0.03)))
    return fade(x + band(noise(dur), 3000, 9000) * curve(int(dur * FS), (0, 0.25), (0.2, 0.14), (1, 0)), 0.01, 0.2)


def flump(dur=0.6, deep=1.0):
    """Somebody lands in deep snow."""
    t = seconds(dur)
    f = 62 + 70 * np.exp(-t * 26)
    low = np.sin(2 * np.pi * np.cumsum(f) / FS) * np.exp(-t * 11) * deep
    puff = band(noise(dur), 160, 1300) * np.exp(-t * 17) * 1.4
    return fade(low + puff + grains(dur, 300, 700, 3800, (0.003, 0.012), ((0, 1), (0.4, 0.3), (1, 0)))[:len(t)] * 0.7, 0.004, 0.12)


def roll(dur, near=((0, 0.1), (1, 1)), size=1.0):
    """Something big and round rolling. size 1 = as big as a house: deep, with a slow turn in it. near = how close, as (where, 0 to 1)."""
    n = int(dur * FS)
    t = seconds(dur)

    def one():
        g = curve(n, *near)
        turn = 1 + 0.35 * np.sin(2 * np.pi * np.cumsum(2.1 + 1.8 * g) / FS / size ** 0.5)
        low = band(band(noise(dur), hi=95 / size ** 0.7), lo=28) * 9
        mid = band(noise(dur), 110 / size ** 0.5, 480 / size ** 0.3) * 1.9
        # packed snow under a great weight: separate crunches that come round with the turn, never a steady hiss
        crunch = grains(dur, 110, 420, 2400, (0.004, 0.022), [(a, b + 0.02) for a, b in near])[:n] * 2.6 * np.clip(turn - 0.45, 0, 1) ** 1.5
        x = warm((low * (0.35 + 0.65 * g) + mid * g ** 1.3) * turn * g + crunch * g, 1.3)
        return band(x, hi=3200, order=3)
    return fade(wide(one), min(0.15, dur / 4), 0.03)


def kaboom(dur=2.2, house=True, size=1.0):
    """Something huge hits a wooden house: one deep WHUMP, wood giving way, then bits pattering down."""
    t = seconds(dur)
    f = 41 + 88 * np.exp(-t * 15)
    sub = np.sin(2 * np.pi * np.cumsum(f) / FS) * np.exp(-t * 5.2) * 1.25
    out = place(warm(sub, 2.2))
    crack = wide(lambda: band(noise(dur), 90, 750) * np.exp(-t * 11) * 1.6 + band(noise(dur), 700, 5200) * np.exp(-t * 26) * 0.7)
    out = out + crack
    out += wide(grains, dur, 330, 350, 3600, (0.004, 0.020), ((0, 1), (0.12, 0.7), (0.4, 0.2), (1, 0)))[:len(t)] * 1.3  # lumps of snow landing
    out[:, 0] += powder(dur)[:len(t)] * 0.07
    out[:, 1] += powder(dur)[:len(t)] * 0.07
    if house:
        for k, at in enumerate((0.0, 0.035, 0.08, 0.15, 0.23)):  # the walls go
            x = place(wood(RNG.uniform(1.6, 3.4), dull=1.1) * (1.4 - 0.15 * k), RNG.uniform(-0.7, 0.7))
            i = int(at * FS)
            out[i:i + len(x)] += x
        x = clatter(min(1.3, dur - 0.5), 17) * 1.2
        i = int(0.28 * FS)
        out[i:i + len(x)] += x[:len(out) - i]
    out = room(fade(out, 0.002, 0.3) * size, "outside", 0.28)
    dark = band(out, hi=1500, order=1)  # bright for the hit, then the snow swallows it: a long bright tail sounds like a radio
    return band(dark + (out - dark) * np.exp(-np.arange(len(out)) / FS * 5)[:, None], hi=7000, order=1)


def slide_off(dur=0.8):
    """Snow slides off a branch and lands."""
    x = grains(dur, 1300, 1800, 8000, amount=((0, 0.1), (0.35, 1), (0.6, 0.4), (1, 0)))
    _add(x, flump(0.35, 0.5) * 0.6, 0.38)
    return fade(x, 0.02, 0.1)


def needles(dur=0.45):
    """A little fir tree gets pushed aside."""
    return fade(grains(dur, 1700, 2600, 9500, (0.0008, 0.003), ((0, 0.1), (0.3, 1), (0.6, 0.5), (1, 0.05))), 0.01, 0.1)


# ------------------------------------------------------------------ air
def whoosh(dur=0.5, top=1700, soft=True):
    n = int(dur * FS)
    x = sweep(noise(dur), ((0, top * 0.3), (0.55, top), (1, top * 0.35)), 0.7)
    return fade(x * np.sin(np.pi * np.linspace(0, 1, n)[:len(x)]) ** (1.6 if soft else 1), 0.01, 0.05)


def whistle(dur=0.7, lo=480, hi=1250):
    """A slide whistle: up, and down again. Somebody is flying."""
    t = seconds(dur)
    u = t / dur
    f = lo + (hi - lo) * np.sin(np.pi * np.clip(u * 1.02 + 0.12, 0, 1)) ** 1.1
    f = f * (1 + 0.012 * np.sin(2 * np.pi * 7.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / FS
    x = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph) + band(noise(dur), 900, 3500)[:len(t)] * 0.06
    return fade(x * (0.5 + 0.5 * np.sin(np.pi * u) ** 0.5), 0.03, 0.06)


def pop(dur=0.16, lo=260, hi=820):
    t = seconds(dur)
    f = lo + (hi - lo) * np.clip(t / 0.05, 0, 1) ** 0.8
    return fade(np.sin(2 * np.pi * np.cumsum(f) / FS) * np.exp(-t * 26), 0.002, 0.04)


def wind(dur, lo=180, hi=650, gust=0.35):
    """Winter air, gentle. Different in each ear."""
    def one():
        x = noise(dur)
        knots = int(dur / 1.7) + 3
        g = np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, knots), RNG.uniform(1 - gust, 1, knots))
        mids = [(p, RNG.uniform(lo * 1.3, hi * 0.8)) for p in np.linspace(0, 1, knots)]
        y = sweep(x, mids, 0.75)
        return (np.pad(y, (0, len(x) - len(y))) + 0.18 * band(x, 2500, 7000, 1) * g) * g
    return fade(wide(one), 0.2, 0.2)


def indoors(dur):
    """The hush of a small wooden room, with the wind left outside."""
    return fade(wide(lambda: band(noise(dur), 60, 260, 1) + 0.05 * band(noise(dur), 1000, 4000, 1)), 0.2, 0.2)


def bird(dur=0.5):
    out = np.zeros(int(dur * FS))
    for k, at in enumerate((0.0, 0.13, 0.24)):
        t = seconds(0.085)
        f = 3600 + 900 * np.sin(np.pi * t / 0.085) + 300 * k
        _add(out, fade(np.sin(2 * np.pi * np.cumsum(f) / FS), 0.01, 0.03) * (0.6 + 0.2 * k), at)
    return out


# ------------------------------------------------------------------ the little house
def wall(dur=0.5):
    return wood(3.0, dur) + np.pad(wood(1.2, 0.3), (0, int(dur * FS) - int(0.3 * FS))) * 0.4


def cloth(dur=0.34):
    """A curtain, tugged: the cloth, then the rings on the rail."""
    n = int(dur * FS)
    x = band(noise(dur), 900, 6500) * curve(n, (0, 0), (0.25, 1), (0.45, 0.35), (0.65, 0.7), (1, 0))
    for at in RNG.uniform(0.05, dur - 0.1, 5):
        _add(x, metal(RNG.uniform(2600, 4200), 0.05, 130) * 0.12, at)
    return fade(x, 0.01, 0.06)


def chair(dur=0.4):
    out = np.zeros(int(dur * FS))
    for at, a in ((0, 1), (0.055, 0.6), (0.10, 0.35)):
        _add(out, wood(0.75, 0.22) * a, at)
    return out


def teapot(dur=0.8):
    out = np.zeros(int(dur * FS))
    _add(out, wood(0.6, 0.25) * 0.6, 0)
    _add(out, china(1150, 0.5) * 0.6, 0.004)
    for k in range(4):  # the lid
        _add(out, china(2050 + 60 * k, 0.16) * 0.28 * 0.7 ** k, 0.06 + 0.055 * k)
    return out


def pour(dur=0.8, up=True, lo=520, hi=1150):
    """Tea going into a cup: hundreds of bubbles, higher as it fills."""
    n = int(dur * FS)
    out = band(noise(dur), 1200, 5200, 1) * 0.035
    for _ in range(int(dur * 95)):
        at = RNG.random()
        f = (lo + (hi - lo) * (at if up else 1 - at)) * RNG.lognormal(0, 0.28)
        t = seconds(0.05)
        _add(out, np.sin(2 * np.pi * f * t * (1 + 2.2 * t)) * np.exp(-t * RNG.uniform(60, 140)) * RNG.uniform(0.08, 0.5) * np.clip(t / 0.002, 0, 1), at * (dur - 0.05))
    return fade(out * curve(n, (0, 0), (0.1, 1), (0.85, 0.9), (1, 0)), 0.02, 0.08)


def tick(tock=False):
    """A wooden wall clock."""
    f = 1350 if tock else 1750
    return fade(modes(0.09, (f, 2.3 * f, 0.31 * f), (95, 150, 50), (1, 0.5, 0.45)) + metal(3900, 0.09, 190) * 0.25, 0.0006, 0.02)


def watch_tick():
    return fade(metal(4300, 0.04, 210) + 0.5 * metal(6100, 0.04, 260), 0.0005, 0.01)


def click():
    """A lamp's little switch: down, and it's dark."""
    out = np.zeros(int(0.16 * FS))
    _add(out, metal(1500, 0.08, 95) * 0.7, 0)
    _add(out, metal(2300, 0.1, 75), 0.045)
    _add(out, wood(0.35, 0.1) * 0.6, 0.045)
    return out


def creak(dur=0.5, lo=38, hi=95, size=1.0):
    """Dry wood on a hinge: it sticks and slips, faster and faster."""
    n = int(dur * FS)
    u = np.linspace(0, 1, n)
    rate = lo + (hi - lo) * np.sin(np.pi * u * 0.8) ** 1.5
    ph = np.cumsum(rate * (1 + 0.06 * band(noise(dur), hi=30)[:n] / 0.02 * 0.05)) / FS
    x = np.zeros(n)
    x[1:] = (np.floor(ph[1:]) > np.floor(ph[:-1])) * RNG.uniform(0.6, 1, n - 1)
    y = sum(g * S.sosfilt(S.butter(1, (f * 0.93 / size, f * 1.07 / size), "bandpass", fs=FS, output="sos"), x) for f, g in ((520, 1), (980, 0.9), (1720, 0.6), (2900, 0.3)))
    return fade(y * np.sin(np.pi * u) ** 0.6, 0.02, 0.08) * 12


def knock(times=(0, 0.17, 0.34), soft=(1, 0.8, 0.9)):
    """Knuckles in a mitten on a small wooden door."""
    out = np.zeros(int((max(times) + 0.4) * FS))
    for at, a in zip(times, soft):
        t = seconds(0.3)
        x = modes(0.3, (172, 318, 560, 905), (26, 34, 50, 80), (1, 0.8, 0.5, 0.25)) + band(noise(0.3), 120, 900) * np.exp(-t * 90) * 0.7
        _add(out, fade(x, 0.0015, 0.05) * a, at)
    return out


def ice(dur=0.6):
    """Ice cubes in a cup."""
    out = np.zeros(int(dur * FS))
    for at, f, a in ((0, 2900, 1), (0.07, 3500, 0.7), (0.19, 2650, 0.5)):
        _add(out, china(f, 0.35, 1.3) * a, at)
        _add(out, metal(f * 1.9, 0.05, 130) * 0.25 * a, at)
    return out


def sip(dur=0.35):
    x = sweep(noise(dur), ((0, 900), (0.8, 2600), (1, 2900)), 0.35)
    n = len(x)
    return fade(x * curve(n, (0, 0.2), (0.75, 1), (0.8, 0)) * (0.7 + 0.3 * np.sin(2 * np.pi * 38 * np.arange(n) / FS)), 0.03, 0.02)


def boing(dur=0.5, f=180):
    """A tree gets bumped, and wobbles."""
    t = seconds(dur)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.16 * np.sin(2 * np.pi * 15 * t) * np.exp(-t * 5))) / FS) * np.exp(-t * 8)
    return fade(x + wood(1.5, dur) * 0.6, 0.002, 0.08)


EVERYTHING = dict(kaboom=kaboom, roll=lambda: roll(3), flump=flump, steps=lambda: np.concatenate([step() for _ in range(4)]), powder=powder, clatter=clatter, needles=needles, slide_off=slide_off,
                  whoosh=whoosh, whistle=whistle, pop=pop, wind=lambda: wind(5), indoors=lambda: indoors(4), bird=bird, wall=wall, cloth=cloth, chair=chair, teapot=teapot, pour=pour,
                  clock=lambda: np.concatenate([np.pad(tick(k % 2), (0, int(0.8 * FS))) for k in range(4)]), watch=lambda: np.concatenate([np.pad(watch_tick(), (0, int(0.16 * FS))) for _ in range(6)]),
                  click=click, creak=creak, knock=knock, ice=ice, sip=sip, boing=boing, brick=brick, pat=pat)

if __name__ == "__main__":
    import pathlib
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, make in EVERYTHING.items():
        x = make()
        write(out / f"{name}.wav", x / abs(x).max() * 0.7)
        print(name, round(len(x) / FS, 2))
