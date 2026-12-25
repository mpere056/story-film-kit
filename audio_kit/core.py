"""Our own sound workshop: the basics. Everything is made with numpy and scipy, so it's ours and costs nothing.

Sounds are float arrays at 44100 a second: (n,) for one channel, (n, 2) for left and right.
"""
import subprocess
import wave

import numpy as np
from scipy import signal as S

FS = 44100
RNG = np.random.default_rng(1612)


def seconds(n):
    return np.arange(int(n * FS)) / FS


def noise(dur):
    return RNG.standard_normal(int(dur * FS))


def band(x, lo=None, hi=None, order=2):
    if lo and hi:
        sos = S.butter(order, (lo, hi), "bandpass", fs=FS, output="sos")
    else:
        sos = S.butter(order, lo or hi, "highpass" if lo else "lowpass", fs=FS, output="sos")
    return S.sosfilt(sos, x, axis=0)


def fade(x, a=0.003, b=0.02):
    """Soft ends, so nothing clicks."""
    x = np.array(x, float)
    i, j = min(len(x), max(1, int(a * FS))), min(len(x), max(1, int(b * FS)))
    up, down = np.sin(np.linspace(0, np.pi / 2, i)) ** 2, np.cos(np.linspace(0, np.pi / 2, j)) ** 2
    if x.ndim > 1:
        up, down = up[:, None], down[:, None]
    x[:i] *= up
    x[-j:] *= down
    return x


def curve(n, *points):
    """A line through (where 0 to 1, how much) points."""
    return np.interp(np.linspace(0, 1, n), *zip(*points))


def modes(dur, hz, fall, amp):
    """A struck thing: each note it rings with, how fast that note dies (per second) and how loud it is."""
    t = seconds(dur)
    return sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t * d) for f, d, a, p in zip(hz, fall, amp, RNG.uniform(0, 0.6, len(hz))) if f < FS / 2.2)


def sweep(x, hz, wide=0.5):
    """Noise through a filter that moves. hz = the middle of the filter, as (where, hz) points. wide is in octaves."""
    f, t, z = S.stft(x, FS, nperseg=1024, noverlap=768)
    mid = np.interp(t / max(t[-1], 1e-6), *zip(*hz))
    g = np.exp(-0.5 * (np.log2(np.maximum(f, 20)[:, None] / mid[None]) / wide) ** 2)
    return S.istft(z * g, FS, nperseg=1024, noverlap=768)[1][:len(x)]


def grains(dur, rate, lo=1500, hi=7000, long=(0.001, 0.006), amount=None):
    """Lots of tiny crackles: snow crunching, twigs, powder. rate = how many a second; amount = (where, how many) points."""
    n = int(dur * FS)
    out, count = np.zeros(n + FS // 10), RNG.poisson(rate * dur)
    where = RNG.random(count * 3)
    if amount:
        where = where[RNG.random(len(where)) < np.interp(where, *zip(*amount)) / max(a for _, a in amount)]
    for w in where[:count]:
        m = int(RNG.uniform(*long) * FS)
        i = int(w * n)
        out[i:i + m] += RNG.standard_normal(m) * np.exp(-np.linspace(0, 5, m)) * RNG.lognormal(0, 0.7)
    return band(out, lo, hi)[:n]


def warm(x, drive=1.5):
    """A little squash, like tape."""
    top = abs(x).max() + 1e-9
    return np.tanh(x / top * drive) / np.tanh(drive) * top


def place(x, pan=0.0):
    """One channel into two. pan: -1 is left, 1 is right."""
    a = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2)


def wide(fn, *a, **k):
    """Made twice, once for each ear, so it's all round you."""
    l, r = fn(*a, **k), fn(*a, **k)
    n = min(len(l), len(r))
    return np.stack([l[:n], r[:n]], 1)


_ROOMS = {}


def room(x, kind="hall", wet=0.25):
    """The space round a sound: hall (music), cosy (a small wooden room), outside (one soft echo off the hill)."""
    if kind not in _ROOMS:
        long, dark, gap = {"hall": (1.9, 5200, 0.018), "cosy": (0.38, 3800, 0.006), "outside": (1.1, 1700, 0.07)}[kind]
        t = seconds(long)
        ir = np.random.default_rng(len(kind)).standard_normal((len(t), 2)) * np.exp(-6.9 * t / long)[:, None]
        ir = band(band(ir, hi=dark, order=1), lo=170, order=1)
        ir[:int(gap * FS)] = 0
        _ROOMS[kind] = ir / np.sqrt((ir ** 2).sum(0)).max()
    x = place(x) if x.ndim == 1 else x
    ir = _ROOMS[kind]
    tail = np.stack([S.fftconvolve(x[:, c], ir[:, c]) for c in (0, 1)], 1)
    out = np.zeros_like(tail)
    out[:len(x)] = x
    return out + wet * tail


_K = S.butter(2, 90, "highpass", fs=FS, output="sos")


def loud(x):
    """How loud its loudest tenth of a second sounds, in dB."""
    x = x.mean(1) if x.ndim > 1 else x
    y = S.sosfilt(_K, x)
    y = y + 0.6 * band(y, lo=1800, order=1)  # ears are keener up there
    m = int(0.1 * FS)
    p = np.convolve(np.pad(y, (0, m)) ** 2, np.ones(m) / m, "valid")
    return 10 * np.log10(p.max() + 1e-12)


def level(x, db):
    return x * 10 ** ((db - loud(x)) / 20)


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(FS), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def write(path, x):
    x = place(x) if x.ndim == 1 else x
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(FS)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


class Track:
    """One layer of the film's sound (effects, music, air). put() things on it, then mix the layers."""

    def __init__(self, dur):
        self.x = np.zeros((int(dur * FS), 2))

    def put(self, x, at, db=None, pan=0.0):
        """db = how loud it sounds (see loud). None leaves it alone."""
        x = place(x, pan) if x.ndim == 1 else x
        x = x if db is None else level(x, db)
        i, j = int(at * FS), 0
        if i < 0:
            i, j = 0, -i
        x = x[j:j + max(0, len(self.x) - i)]
        self.x[i:i + len(x)] += x

    def shape(self, *points):
        """Turn the layer up and down: (time, dB) points."""
        t = np.arange(len(self.x)) / FS
        self.x *= 10 ** (np.interp(t, *zip(*points)) / 20)[:, None]


def duck(x, voice, down=8, attack=0.06, release=0.35):
    """Music makes room while somebody talks, and swells back in the gaps. Less of it just where words live (1.5 to 4 kHz)."""
    m = FS // 100
    e = np.sqrt(np.maximum(0, np.convolve(voice[:len(voice) // m * m] ** 2, np.ones(m) / m, "same")[::m]))
    on = (e > e.max() * 0.03).astype(float)
    g, v = np.zeros(len(on)), 0.0
    for i, o in enumerate(on):
        v += (o - v) * (1 - np.exp(-0.01 / (attack if o > v else release)))
        g[i] = v
    g = np.interp(np.arange(len(x)), np.arange(len(g)) * m, g)[:, None]
    words = band(x, 1500, 4000, 1)
    return x * 10 ** (-down * g / 20) - words * 0.45 * g * 10 ** (-down / 20)


def master(src, out, lufs=-14.0, peak=-1.2):
    """Same quiet, same loud, the whole film at the level phones expect. Peaks are held by a gentle limiter, not squashed."""
    import json
    import re
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", f"loudnorm=I={lufs}:TP={peak}:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    now = float(json.loads(re.search(r"\{[^{}]*input_i[^{}]*\}", log, re.S)[0])["input_i"])
    for _ in range(3):  # the limiter takes a little away, so come back for it
        gain = lufs - now if _ == 0 else gain + (lufs - got)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
                        f"aresample=176400,volume={gain:.2f}dB,alimiter=limit={10 ** (peak / 20):.4f}:attack=4:release=90:level=false,aresample=44100", str(out)], check=True)
        log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        got = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    return gain, got, float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
