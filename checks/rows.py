"""Every shot as a row of pictures, from the full-size (or rough) pictures. From a film's folder: python ../../checks/rows.py [across 6] [shots on a sheet 10] [folder] [only these shots r1,r2]
Writes t/rows_01.jpg ... Look at every one: arms through coats, somebody standing in front, hands that miss, feet off the ground."""
import os, pathlib, sys
import cv2, numpy as np
sys.path.insert(0, "film")
from when import SHOT
A = sys.argv[1:] + [None] * 4
n, per, D = int(A[0] or 6), int(A[1] or 10), pathlib.Path(A[2] or "film/frames/full")
only = A[3].split(",") if A[3] else None
W, H = 150, 267
rows = []
os.makedirs("t", exist_ok=True)
for s, (a, b) in SHOT.items():
    f = [i for i in range(int(np.ceil(a * 30 - .01)), int(b * 30)) if (D / f"{i:04d}.jpg").exists()]
    if len(f) < 2 or (only and s not in only):
        continue
    r = []
    for k in np.linspace(0, len(f) - 1, n).round().astype(int):
        im = cv2.resize(cv2.imread(str(D / f"{f[k]:04d}.jpg")), (W, H), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{s} {f[k]}", (4, 14), 0, .42, (0, 0, 0), 3), cv2.putText(im, f"{s} {f[k]}", (4, 14), 0, .42, (0, 255, 255), 1)
        r.append(im)
    rows.append(np.hstack(r))
two = [np.hstack([rows[i], np.zeros((H, 10, 3), np.uint8), rows[i + 1] if i + 1 < len(rows) else np.zeros_like(rows[i])]) for i in range(0, len(rows), 2)]
for j in range(0, len(two), per // 2):
    p = f"t/rows_{j // (per // 2) + 1:02d}.jpg"
    cv2.imwrite(p, np.vstack(two[j:j + per // 2]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(p)
