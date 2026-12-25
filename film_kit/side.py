"""side by side: python side.py OUT.jpg HEIGHT a.jpg b.jpg ..."""
import sys
from PIL import Image
h = int(sys.argv[2])
a = [Image.open(p) for p in sys.argv[3:]]
a = [i.resize((round(i.width * h / i.height), h)) for i in a]
o = Image.new("RGB", (sum(i.width for i in a), h))
x = 0
for i in a:
    o.paste(i, (x, 0))
    x += i.width
o.save(sys.argv[1])
