"""python checks/damaged.py FOLDER [fix]   finds full-size pictures that are cut short or empty (a full disk does that). fix = remove them, so go.sh full makes them again."""
import pathlib, sys
bad = []
for p in sorted(pathlib.Path(sys.argv[1]).glob("*.jpg")):
    b = p.read_bytes()
    if len(b) < 5000 or b[:2] != b"\xff\xd8" or b[-2:] != b"\xff\xd9":
        bad.append(p)
print(len(bad), "damaged:", [p.name for p in bad][:30])
if "fix" in sys.argv[2:]:
    [p.unlink() for p in bad]
