"""Draws the words on a picture, and opens the video encoder. Used by cut.py.
The lettering: FONT=/path/to/a/bold/font.ttf, or fonts/caption.ttf at the top of the repository, or a bold font this computer already has."""
import math, os, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = next(p for p in pathlib.Path(__file__).resolve().parents if (p / "film_kit").is_dir())
_F, INK, COL = {}, (16, 22, 44), dict(white=(255, 255, 255), gold=(255, 208, 64))


def _file():
    for f in (os.environ.get("FONT", ""), ROOT / "fonts" / "caption.ttf", "C:/Windows/Fonts/ariblk.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if f and os.path.exists(f):
            return str(f)
    raise SystemExit("No bold font found: put one at fonts/caption.ttf")


def font(n):
    return _F.setdefault(n, ImageFont.truetype(_file(), n))


def caption(im, t, caps, high):
    """caps: (text, colour, from, to). high = how far down the picture."""
    w, h = im.size
    for text, col, a, b in caps:
        if a - 0.02 <= t < b:
            size = round(w * 0.104)
            while font(size).getlength(text) > w * 0.76:
                size -= 2
            u = (t - a + 0.04) / 0.1
            size = max(10, int(size * (0.6 + 0.4 * min(1, u) + 0.07 * math.sin(math.pi * min(1, max(0, (u - 0.6) / 1.2))))))
            d = ImageDraw.Draw(im, "RGBA")
            at = (w / 2, h * high)
            d.text((at[0], at[1] + size * 0.07), text, font=font(size), fill=(8, 12, 28, 110), anchor="mm", stroke_width=max(2, size // 8), stroke_fill=(8, 12, 28, 110))
            d.text(at, text, font=font(size), fill=COL[col], anchor="mm", stroke_width=max(2, size // 9), stroke_fill=INK)
            return


def encoder(out, w, h, fps, sound=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
    cmd += ["-i", str(sound), "-c:a", "aac", "-b:a", "256k"] if sound else []
    return subprocess.Popen(cmd + ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE)
