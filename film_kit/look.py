"""One picture of somebody from the cast: bash film_kit/b.sh film_kit/look.py OUT.jpg who[,who] [yaw] [face] [zoom]        for example: boy.jpg boy 20 grin"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast
from cast import *
A = sys.argv[sys.argv.index("--") + 1:]
yaw = float(A[2]) if len(A) > 2 else 20
P = [getattr(cast, w)() for w in A[1].split(",")]
sky([(-1, "#C9D4F2"), (0, "#F6C79A"), (.25, "#8FB4E8"), (1, "#3A66B8")], "#7C9AE4", .6)
aim(lamp_("SUN", "#FFB870", 7), (8, -6, 7), (0, 0, 0))
aim(lamp_("AREA", "#FFE0B8", 300, size=4), (-4, -9, 7), (0, 0, 4)), aim(lamp_("AREA", "#8FC0FF", 700, size=3), (-5, 5, 8), (0, 0, 4))
Bag().add(rbox((60, 60, .2), .05), surf("#8FB070", "canvas")).obj("g", None, (0, 0, -.1))
w = 4.6
acts = {p: (alive([(0, dict(x=(i - (len(P) - 1) / 2) * w, yaw=yaw, La=-18, Ra=-12, Lo=14, Ro=10), "io")], i), [(0, A[3] if len(A) > 3 else "smile")]) for i, p in enumerate(P)}
z = float(A[4]) if len(A) > 4 else 1
f = Film([Shot(0, 1, acts, lambda t: ((1.0, -17, 4.4), (0, 0, 3.6 if z == 1 else 4.6), 0, (32 if len(P) == 1 else 30 + 12 * len(P)) / z, 17, 8))])
setup(60 if len(P) == 1 else 70, 32)
if len(P) > 1:
    SC.render.resolution_x, SC.render.resolution_y = 1080 + 420 * (len(P) - 2), 1100
f.frame(.5)
SC.render.filepath = os.path.abspath(A[0])
bpy.ops.render.render(write_still=True)
print("OK", sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"))
