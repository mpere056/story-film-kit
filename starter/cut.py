"""Pictures, colour, words on screen and sound together: python cut.py film/frames/full sound/mix.wav OUT.mp4
Also writes OUT_phone.mp4, small enough to send to a phone (under 30 MB). A missing picture holds the one before, so a rough of every third picture works."""
import pathlib, subprocess, sys
from PIL import Image
P = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(P), str(P / "film")]
import words as L
from captions import build
from when import END, FRAMES
D, wav, out = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
W, H, caps = 1080, 1920, build()
GRADE = "eq=saturation=1.18:contrast=1.05,colorbalance=rs=-0.03:bs=0.05:rh=0.02:bh=-0.02,vignette=PI/8"
last, miss, lst = None, 0, P / "sound" / "list.txt"
first = min(D.glob("*.jpg"))
with open(lst, "w") as f:
    for n in range(FRAMES):
        p = D / f"{n:04d}.jpg"
        last, miss = (p, miss) if p.exists() else (last or first, miss + 1)
        f.write(f"file '{last.as_posix()}'\nduration 0.0333333\n")
src = subprocess.Popen(["ffmpeg", "-v", "error", "-r", "30", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"scale={W}:{H}:flags=lanczos,{GRADE}", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc, n = L.encoder(out, W, H, 30, wav), 0
while len(q := src.stdout.read(W * H * 3)) == W * H * 3:
    im = Image.frombytes("RGB", (W, H), q)
    L.caption(im, (n + .5) / 30, caps, .84)
    enc.stdin.write(im.tobytes())
    n += 1
enc.stdin.close(), enc.wait()
rate = int(min(12000, 28.5 * 8 * 1000 * 1.048 / END - 260))                # kbit/s that keep it under 30 MB
phone = out[:-4] + "_phone.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", f"{rate}k", "-bufsize", f"{rate * 2}k", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", phone], check=True)     # the sound is copied: encoding it again pushes the peaks up
print(f"{out}: {n} of {FRAMES} pictures, {miss} missing. {phone}: {pathlib.Path(phone).stat().st_size / 1e6:.1f} MB")
