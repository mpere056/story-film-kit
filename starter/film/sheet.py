"""python sheet.py FOLDER OUT.jpg [columns] [width]: numbered pictures with shot names."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from when import SHOT
f = sorted(glob.glob(sys.argv[1] + "/*.jpg")); c = int(sys.argv[3]) if len(sys.argv) > 3 else 8; w = int(sys.argv[4]) if len(sys.argv) > 4 else 216; h = w * 16 // 9
o = Image.new("RGB", (w * c, h * -(-len(f) // c)))
for i, p in enumerate(f):
    m = Image.open(p).resize((w, h)); n = int(p[-8:-4]); t = (n + .5) / 30
    ImageDraw.Draw(m).text((5, 3), f"{n} {next((k for k, (a, b) in SHOT.items() if a <= t < b), '')}", fill="yellow", stroke_width=1, stroke_fill="black"); o.paste(m, (i % c * w, i // c * h))
o.save(sys.argv[2])
