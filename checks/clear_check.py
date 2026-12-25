"""Is this cut talking and moving like the hits? A pass/fail check in under a minute. It cannot tell you whether the story makes sense.

python checks/clear_check.py FILM.mp4 [FILM2.mp4 ...]
python checks/clear_check.py FILM.mp4 --words 88      one film, with its spoken words counted from the script (the listener can skip a line after a silence)
python checks/clear_check.py FILM.mp4 --end 53.9      one film, only up to 53.9 s (a TikTok end card is not part of the story; three hits fail or nearly fail with it left in)

What it measures, and the limits (from eleven successful story shorts, analyses/: Squishy, Donut, Boxer, Sword, Wings, Egg, Hero, One Percent, Elevators, Half a Sword, Two Holes):
  words a minute    words heard / length of the film. Ten of the eleven: 129 to 254. Limit: 125.
                    One big wordless action scene (10 s or longer, fast pictures) is left out of the sum, once. Hero has a 34 s fight: 112 a minute with it, 151 without (this script says 142, because it hears a few words in the noise).
  words by 10 s     how much has been said when a stranger decides to stay. The hits: 27 to 46.
  frozen            pictures 1/4 s apart that are nearly the same (captions left out). Every hit: 4% or less. Limit: 10%.
  shot length       only reported. The hits run from 1.0 s (Wings) to 8.3 s (Boxer), so faster cutting is not the goal.
The rest of the rules (is the thing on screen when it is named, whole faces, one subject) need eyes: use the list in START_HERE.md.
Needs: python with cv2 and numpy, ffmpeg, and a Python with faster-whisper (ASR_PY; config.sh and local.sh set it, or export it yourself). Everything stays on this computer.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

LOCAL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "local.sh")
ASR = os.environ.get("ASR_PY") or next((l.split("=", 1)[1].strip().strip('"') for l in (open(LOCAL) if os.path.exists(LOCAL) else ()) if l.startswith("ASR_PY=")), sys.executable)
WORDS_A_MINUTE, FROZEN = 125, 10
ACTION_S, ACTION_MOVE = 10, 15          # a silent stretch this long, with pictures changing this much, is an action scene and not a missing explanation
HEAR = r"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=4)
print(json.dumps([[w.word.strip(), w.start, w.end] for s in m.transcribe(x, beam_size=3, word_timestamps=True)[0] for w in s.words]))
"""


def words(film):
    r = subprocess.run([ASR, "-c", HEAR, film], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise SystemExit(f"could not listen to {film}:\n{r.stderr[-600:]}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def pictures(film, end=0):
    """(length, % nearly frozen, middle change over 1/4 s, shot lengths, every 1/4 s change)"""
    import cv2
    import numpy as np
    c = cv2.VideoCapture(film)
    fps = c.get(cv2.CAP_PROP_FPS)
    if not fps:
        raise SystemExit(f"could not open {film}")
    step, quarter, cuts, prev, i, last = max(1, round(fps / 4)), [], [], None, 0, -9
    while True:
        ok, f = c.read()
        if not ok or (end and i / fps >= end):
            break
        if i % step == 0:
            quarter.append(cv2.cvtColor(cv2.resize(f, (90, 160)), cv2.COLOR_BGR2GRAY)[:112].astype(float))   # the top 70%: no captions
        g = cv2.resize(f, (48, 84))
        h = cv2.calcHist([cv2.cvtColor(g, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 6, 6], [0, 180, 0, 256, 0, 256])
        h, y = cv2.normalize(h, None, 1, 0, cv2.NORM_L1), cv2.cvtColor(g, cv2.COLOR_BGR2GRAY).astype(float)
        if prev is not None and i - last > 6 and cv2.compareHist(prev[0], h, cv2.HISTCMP_BHATTACHARYYA) > .33 and abs(y - prev[1]).mean() > 14:
            cuts.append(i / fps)
            last = i
        prev, i = (h, y), i + 1
    every = np.array([abs(a - b).mean() for a, b in zip(quarter, quarter[1:])])
    move = every[every < 30]                                                                                    # leave out the cuts themselves
    return i / fps, float((move < 2).mean() * 100), float(np.median(move)), np.diff([0] + cuts + [i / fps]), (every, step / fps)


def action(ws, length, every, step):
    """(start, end) of the longest silent stretch, if it is a big action scene; else None"""
    import numpy as np
    a, b = max(zip([0] + [w[2] for w in ws], [w[1] for w in ws] + [length]), key=lambda g: g[1] - g[0])
    inside = every[int(a / step):int(b / step)]
    return (a, b) if b - a >= ACTION_S and len(inside) and float(np.median(inside)) >= ACTION_MOVE else None


def check(film, count=0, end=0):
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.submit(words, film), ex.submit(pictures, film, end)
        ws, (length, frozen, middle, shots, every) = a.result(), b.result()
    ws = [w for w in ws if w[1] < length]
    fight = action(ws, length, *every)
    said = count or len(ws)
    rate, early = said / (length - (fight[1] - fight[0] if fight else 0)) * 60, sum(w[1] < 10 for w in ws)
    bad = [m for m, no in ((f"too few words (want {WORDS_A_MINUTE}+ a minute)", rate < WORDS_A_MINUTE), (f"too much of it is frozen (want {FROZEN}% or less)", frozen > FROZEN)) if no]
    name = film.replace("\\", "/").split("/")[-1][:34]
    return bad, (f"{'PASS' if not bad else 'FAIL'}  {name:34s} {length:5.0f} s | {said:3d} words, {rate:3.0f} a minute, {early:2d} by 10 s | frozen {frozen:3.0f}%, middle change {middle:4.1f} | "
                 f"{len(shots)} shots, mean {shots.mean():.1f} s" + (f"\n      left out of the word rate: wordless action {fight[0]:.0f} to {fight[1]:.0f} s. Does the story make sense without it?" if fight else "") + (f"\n      " + "; ".join(bad) if bad else ""))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    films, given = sys.argv[1:], {"--words": 0, "--end": 0}
    for name in given:
        if name in films:
            k = films.index(name)
            given[name], films = float(films[k + 1]), films[:k] + films[k + 2:]
            if len(films) != 1:
                raise SystemExit(f"{name} goes with one film")
    with ThreadPoolExecutor(3) as pool:
        out = list(pool.map(lambda f: check(f, int(given["--words"]), given["--end"]), films))
    print("\n".join(line for _, line in out))
    sys.exit(any(bad for bad, _ in out))
