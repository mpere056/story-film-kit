"""Pictures, colour, words on screen and sound together: python cut.py film/frames/full sound/mix.wav OUT.mp4 [LOOK]
LOOK is the last polish, from film_kit/finish.py: day gold night fire room. One for the whole film, or "day,d:night,p4:room" = day, but night for every shot whose name starts with d, and room for p4. Leave it out for a rough.
Also writes OUT_phone.mp4, small enough to send to a phone (under 30 MB). A missing picture holds the one before, so a rough of every third picture works."""
import pathlib, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
import cv2
from PIL import Image
P = pathlib.Path(__file__).resolve().parent
S = next(p for p in P.parents if (p / "film_kit").is_dir())
sys.path[:0] = [str(P), str(P / "film")]
sys.path.append(str(S / "film_kit"))
import words as L
from captions import AT, build
from finish import LOOKS, polish
from when import END, FPS, FRAMES, SHOT
D, wav, out = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
W, H, caps = 1080, 1920, build()
looks = sys.argv[4].split(",") if len(sys.argv) > 4 else [None]
GRADE = "eq=saturation=1.18:contrast=1.05,colorbalance=rs=-0.03:bs=0.05:rh=0.02:bh=-0.02" + ("" if looks[0] else ",vignette=PI/8")      # the polish has dark corners of its own. Two of them make brown ones
special = sorted((x.split(":") for x in looks[1:]), key=lambda x: -len(x[0]))
of = {n: next((v for k, v in special if n.startswith(k)), looks[0]) for n in SHOT}
if set(of.values()) - {None, *LOOKS}:
    sys.exit(f"no such look: {set(of.values()) - {None, *LOOKS}}. There are {', '.join(LOOKS)}")
shot = [next((n for n, (a, b) in SHOT.items() if a - 1e-4 <= i / FPS < b - 1e-4), list(SHOT)[-1]) for i in range(FRAMES)]
have = [(D / f"{i:04d}.jpg").exists() for i in range(FRAMES)]
if True not in have:
    sys.exit(f"no pictures in {D}")
use, last = [], have.index(True)
for i, h in enumerate(have):
    last = i if h else last
    use.append(last)


def one(i):
    im = cv2.imread(str(D / f"{use[i]:04d}.jpg"))
    if im is None:
        raise RuntimeError(f"picture {use[i]} is damaged: python ../../checks/damaged.py {D} fix, then film/go.sh full again")
    im = polish(im, **LOOKS[of[shot[i]]]) if of[shot[i]] else im
    return (im if im.shape[:2] == (H, W) else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)).tobytes()


src = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def feed():
    try:
        with ThreadPoolExecutor(5) as ex:
            for k in range(0, FRAMES, 20):                               # a few at a time, or they fill the memory
                for b in ex.map(one, range(k, min(FRAMES, k + 20))):
                    src.stdin.write(b)
    finally:
        src.stdin.close()


threading.Thread(target=feed, daemon=True).start()
enc, n = L.encoder(out, W, H, FPS, wav), 0
while len(q := src.stdout.read(W * H * 3)) == W * H * 3:
    im = Image.frombytes("RGB", (W, H), q)
    L.caption(im, (n + .5) / FPS, caps, AT.get(shot[min(n, FRAMES - 1)], .84))
    enc.stdin.write(im.tobytes())
    n += 1
enc.stdin.close(), enc.wait()
if n != FRAMES:
    sys.exit(f"only {n} of {FRAMES} pictures went in")
rate = int(min(12000, 28.5 * 8 * 1000 * 1.048 / END - 260))                # kbit/s that keep it under 30 MB
phone = out[:-4] + "_phone.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", f"{rate}k", "-bufsize", f"{rate * 2}k", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", phone], check=True)     # the sound is copied: encoding it again pushes the peaks up
print(f"{out}: {n} of {FRAMES} pictures, {have.count(False)} missing. {phone}: {pathlib.Path(phone).stat().st_size / 1e6:.1f} MB")
