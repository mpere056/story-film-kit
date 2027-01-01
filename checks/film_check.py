"""Everything a program can check about a finished film, in one go. One to two minutes.

python checks/film_check.py FILM.mp4 [--end 53.9]        (--end: where the story stops, if there is an end card)

Runs clear_check (words, stillness) and look_check (richness, movement), measures loudness, steady hiss and fast flashing, looks for black or stuck pictures,
and writes FILM_check/ next to the film: every half second on numbered sheets, and what was heard with times.
Then it prints the list only eyes and ears can do. Passing this does not mean the film is good.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
HISS_OK, HISS_BAD = -34, -30            # steady hiss against the talking, dB. At -36 nobody noticed any; at -28 people heard static


def tool(name, *a):
    r = subprocess.run([sys.executable, os.path.join(HERE, name), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout + ("" if r.stdout.strip() else r.stderr[-400:])).strip()


def loudness(film):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", film, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    tail = r[r.rindex("Summary:"):]
    get = lambda k: float(next(l for l in tail.splitlines() if l.strip().startswith(k)).split(":")[1].split()[0])
    return get("I:"), get("Peak:")


def hiss(film, end=0):
    """How loud the steady 2.5 to 12 kHz floor is against the talking: the quietest tenth of the film, in dB."""
    from scipy.signal import butter, sosfilt
    fs = 32000
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", film, "-ac", "1", "-ar", str(fs), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
    x = x[:int(end * fs)] if end else x
    n = fs // 20
    db = lambda y: 10 * np.log10((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12)
    full, high = db(x), db(sosfilt(butter(4, (2500, 12000), "bandpass", fs=fs, output="sos"), x))
    return float(np.percentile(high, 10) - np.percentile(full, 75))


def flashing(film):
    """The most changes from light to dark, over a quarter of the picture, in any one second, and when."""
    from flashes import swings
    T = swings(film)
    return max([(int(((T >= t) & (T < t + 1)).sum()), t) for t in T], default=(0, 0.0))


def pictures(film, out, end=0):
    """Sheets of every half second, and any black or stuck stretch."""
    import cv2
    c = cv2.VideoCapture(film)
    fps, i, prev, tiles, still, stuck, black = c.get(cv2.CAP_PROP_FPS), 0, None, [], 0, [], []
    half = max(1, round(fps / 2))
    while True:
        ok, f = c.read()
        if not ok or (end and i / fps >= end):
            break
        g = cv2.resize(f, (54, 96))[:67].astype(float)
        if g.mean() < 6:
            black.append(i / fps)
        still = still + 1 if prev is not None and abs(g - prev).mean() < .02 else 0
        if still == round(fps * .2):
            stuck.append(i / fps)
        prev = g
        if i % half == 0:
            t = cv2.resize(f, (180, 320))
            cv2.putText(t, f"{i / fps:.1f}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 0), 3), cv2.putText(t, f"{i / fps:.1f}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1)
            tiles.append(t)
        i += 1
    for k in range(0, len(tiles), 50):
        page = tiles[k:k + 50] + [np.zeros((320, 180, 3), np.uint8)] * (-len(tiles[k:k + 50]) % 10)
        cv2.imwrite(os.path.join(out, f"sheet_{k // 50 + 1}.jpg"), np.vstack([np.hstack(page[r:r + 10]) for r in range(0, len(page), 10)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return black, stuck, -(-len(tiles) // 50)


EYES = """Now the part no program can do:
  [ ] Watch it once on a phone with sound, without stopping. Where did you want to look away?
  [ ] Listen once with your eyes shut. Does the story still make sense?
  [ ] Look through the sheets: does each thing show when it's named? Are heads whole? Is the person the line is about in the middle?
  [ ] Look picture by picture at every hand-over, at props left over from another shot, and at hair, scarves and sleeves sinking into coats.
  [ ] Is every funny touch straight after its cause?
  [ ] For each line: who does the verb? Is that person doing it, in the picture?
  [ ] What would somebody take home from it? One line.
  [ ] Look at any close-up of a page, sign or drawing at full size. Is it art?
  [ ] Put it beside the last version. If it's harder to follow, stop."""

if __name__ == "__main__":
    a = sys.argv[1:]
    end = float(a[a.index("--end") + 1]) if "--end" in a else 0
    film = next((x for x in a if x.lower().endswith((".mp4", ".mov"))), None)
    if not film:
        sys.exit(__doc__)
    out = os.path.splitext(film)[0] + "_check"
    os.makedirs(out, exist_ok=True)
    from clear_check import words
    with ThreadPoolExecutor(6) as ex:
        J = dict(clear=ex.submit(tool, "clear_check.py", film, *(["--end", str(end)] if end else [])), look=ex.submit(tool, "look_check.py", film), loud=ex.submit(loudness, film), hiss=ex.submit(hiss, film, end), pics=ex.submit(pictures, film, out, end), heard=ex.submit(words, film), flash=ex.submit(flashing, film))
        J = {k: v.result() for k, v in J.items()}
    (lufs, peak), h, (black, stuck, pages) = J["loud"], J["hiss"], J["pics"]
    with open(os.path.join(out, "heard.txt"), "w", encoding="utf-8") as f:
        f.write(" ".join(("\n%5.1f  " % s if i % 8 == 0 else "") + w for i, (w, s, e) in enumerate(J["heard"])))
    mark = lambda good, ok=False: "ok  " if good else "LOOK" if ok else "FIX "
    print(J["clear"] + "\n" + J["look"].split("\n", 1)[-1])
    print(f"  {mark(-15.5 <= lufs <= -12.5, True)} loudness {lufs:.1f} LUFS (want about -14)    {mark(peak <= -1, peak <= 0)} loudest peak {peak:.1f} dB (want -1 or lower; a phone copy goes over if its sound was encoded twice)")
    print(f"  {mark(h <= HISS_OK, h <= HISS_BAD)} steady hiss {h:.0f} dB against the talking (want {HISS_OK} or lower; people hear static above {HISS_BAD})")
    n, at = J["flash"]
    print(f"  {mark(n <= 4, n <= 6)} flashing: at most {n} changes from light to dark in one second, at {at:.1f} s (want 4 or fewer, never over 6: it can make some viewers ill)")
    print(f"  {mark(not black, True)} black pictures: {', '.join(f'{t:.1f}' for t in black[::10][:6]) or 'none'}    {mark(not stuck, True)} stuck pictures: {', '.join(f'{t:.1f} s' for t in stuck[:8]) or 'none'}")
    print(f"  {pages} sheets and heard.txt are in {out}\n\n{EYES}")
