"""Our own little orchestra. Every note is made from scratch: hz or a name like "F#4", how long, how hard (0 to 1)."""
import numpy as np
from scipy import signal as S

from core import FS, RNG, band, fade, modes, noise, seconds


def hz(note):
    if not isinstance(note, str):
        return float(note)
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[note[0]] + note.count("#") - note[1:].count("b")
    return 440 * 2 ** ((step - 9) / 12 + int(note[-1]) - 4)


def _string(f, dur, bright, fall, pick=0.18):
    """A plucked string (Karplus and Strong's way): a burst of noise running round and round, getting duller."""
    n, period = int(dur * FS), FS / f
    k = int(period - 0.5)
    frac = period - 0.5 - k  # fine tuning
    ap = (1 - frac) / (1 + frac)
    burst = band(RNG.standard_normal(k + 8), hi=min(FS / 2.3, 600 + bright * 9000), order=1)[8:]
    d = max(1, int(k * pick))
    burst = burst - np.roll(burst, d) * 0.9  # plucked near the end, not the middle
    x = np.zeros(n)
    x[:min(k, n)] = burst[:n]
    loss = 10 ** (-3 * period / FS / fall)
    # y[n] = x[n] + loss * allpass(average(y[n - k]))
    b = np.convolve([ap, 1], [0.5, 0.5]) * loss
    den = np.zeros(k + 3)
    den[0], den[1] = 1, ap
    den[k:k + 3] -= b
    return S.lfilter([1, ap], den, x)


def _body(x, peaks, dry=0.6):
    """The wooden box it's played on."""
    out = x * dry
    for f, q, g in peaks:
        b, a = S.iirpeak(f, q, FS)
        out = out + g * S.lfilter(b, a, x)
    return out


def pizz(note, dur=0.6, hard=0.6):
    """Strings plucked with a finger."""
    f = hz(note)
    x = _string(f, dur, 0.15 + 0.35 * hard, 0.42 if f > 200 else 0.6, 0.3) + 0.6 * _string(f * 1.004, dur, 0.1 + 0.3 * hard, 0.36, 0.4)
    x = _body(x, ((280, 3, 0.9), (460, 4, 0.7), (950, 3, 0.35)), 0.45)
    return fade(band(x, hi=3200, order=1), 0.002, 0.08) * hard * 0.9


def guitar(note, dur=2.2, hard=0.5):
    """Nylon strings, finger picked."""
    f = hz(note)
    x = _body(_string(f, dur, 0.12 + 0.3 * hard, 2.4, 0.22), ((105, 2.5, 0.8), (210, 3, 0.6), (400, 3, 0.3)), 0.7)
    return fade(band(x, hi=4200, order=1), 0.002, 0.25) * hard


def piano(note, dur=2.8, hard=0.45):
    """A soft piano with felt on the hammers."""
    f, t = hz(note), seconds(dur)
    out = np.zeros(len(t))
    for k in range(1, 13):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 7000:
            break
        a = np.exp(-(k - 1) * (0.75 - 0.35 * hard)) * (1 if k != 7 else 0.3)
        fall = (0.9 + 0.55 * k) * (f / 262) ** 0.45
        for cents in (-0.9, 0.7):
            out += a / 2 * np.sin(2 * np.pi * fk * 2 ** (cents / 1200) * t + RNG.uniform(0, 0.5)) * (0.75 * np.exp(-t * fall) + 0.25 * np.exp(-t * fall * 0.25))
    thump = band(RNG.standard_normal(len(t)), 60, 420) * np.exp(-t * 55) * 0.35
    rise = 1 - np.exp(-t / 0.006)
    return fade((out * rise + thump) * hard, 0.001, 0.3)


def celesta(note, dur=1.6, hard=0.5):
    """Small bells with keys."""
    f = hz(note)
    x = modes(dur, (f, 2 * f, 4.0 * f, 6.8 * f), (2.6, 5.5, 11, 26), (1, 0.16, 0.22 * hard + 0.05, 0.06 * hard))
    return fade(x + modes(dur, (2900, 4300), (160, 220), (0.05, 0.03)), 0.0015, 0.15) * hard * 0.7


def glock(note, dur=2.0, hard=0.4):
    f = hz(note)
    return fade(modes(dur, (f, 2.756 * f, 5.404 * f), (1.9, 6, 14), (1, 0.28, 0.10)), 0.001, 0.2) * hard * 0.6


def marimba(note, dur=0.8, hard=0.5):
    f = hz(note)
    x = modes(dur, (f, 3.93 * f, 9.2 * f), (6.5 * (f / 262) ** 0.4, 28, 70), (1, 0.22 * hard + 0.05, 0.06))
    t = seconds(dur)
    return fade(x + band(RNG.standard_normal(len(t)), 300, 1800) * np.exp(-t * 160) * 0.12, 0.001, 0.1) * hard


def _bowed(f, t, wobble, depth, phase):
    """A bowed or blown note's rising slope, with vibrato that comes in late."""
    vib = depth * np.sin(2 * np.pi * wobble * t + phase) * np.clip((t - 0.25) / 0.5, 0, 1)
    ph = np.cumsum(f * (1 + vib)) / FS + phase
    out = np.zeros(len(t))
    for k in range(1, int(min(40, 9000 / f)) + 1):
        out += np.sin(2 * np.pi * k * ph) / k
    return out


def strings(notes, dur, hard=0.4, rise=0.5, fall=0.7, bright=2600, shiver=0.0):
    """A small string section holding a chord, wide. shiver makes it tremble (tremolo)."""
    t = seconds(dur)
    out = np.zeros((len(t), 2))
    for note in notes:
        f = hz(note)
        for k in range(5):
            p = -0.8 + 0.4 * k
            x = _bowed(f * 2 ** (RNG.normal(0, 5) / 1200), t, RNG.uniform(4.6, 5.9), 0.0032, RNG.random())
            a = (p + 1) * np.pi / 4
            out += np.stack([x * np.cos(a), x * np.sin(a)], 1)
    out = band(out, hi=bright, order=2)
    out = out + 0.5 * band(out, 250, 700, 1) + 0.03 * band(np.random.default_rng(3).standard_normal(out.shape), 1500, 5000, 1) * abs(out).max()
    if shiver:
        out *= (1 - shiver * 0.5 + shiver * 0.5 * np.sin(2 * np.pi * 11.5 * t))[:, None]
    e = np.clip(t / rise, 0, 1) ** 1.3 * np.clip((dur - t) / fall, 0, 1) ** 1.2
    return out * e[:, None] * hard * 0.045


def bassoon(note, dur=0.5, hard=0.5):
    """The funny low one."""
    f, t = hz(note), seconds(dur)
    x = _bowed(f, t, 5.0, 0.003, 0.2)
    x = sum(g * band(x, lo, hi, 1) for lo, hi, g in ((60, 250, 0.5), (380, 640, 1.2), (1000, 1400, 0.35)))
    e = np.clip(t / 0.03, 0, 1) * np.clip((dur - t) / 0.07, 0, 1) * (0.75 + 0.25 * np.exp(-t * 9))
    return (x + 0.02 * band(RNG.standard_normal(len(t)), 800, 2500)) * e * hard * 0.6


def sleigh(dur=0.35, hard=0.3):
    """A shake of little bells."""
    t = seconds(dur)
    out = band(noise(dur), lo=6500)[:len(t)] * np.exp(-t * 26) * 0.25
    for _ in range(14):
        f = RNG.uniform(4200, 9500)
        s = int(RNG.uniform(0, 0.03) * FS)
        m = modes(dur, (f,), (RNG.uniform(16, 34),), (RNG.uniform(0.03, 0.1),))
        out[s:] += m[:len(t) - s]
    return fade(out, 0.002, 0.05) * hard


def tap(hard=0.3):
    """A finger on a wooden box."""
    t = seconds(0.12)
    return fade(modes(0.12, (210, 480, 900), (45, 70, 110), (1, 0.5, 0.2)) + band(noise(0.12), 400, 2500)[:len(t)] * np.exp(-t * 130) * 0.4, 0.001, 0.03) * hard
