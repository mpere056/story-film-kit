"""The words on screen, exactly as spoken: (text, colour, from, to). They come from "show" in lines.json. python captions.py lists them."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(P / "film"))
from when import CUT, LINES, SAY
AT = {}                                                                 # {"p2": .30}: in shot p2 the words stand higher up, because a sign or a face is where they usually go. Usual is .84 of the way down
plain = lambda s: "".join(c for c in s.lower() if c.isalnum())


def build():
    C = []
    for key, ws in SAY.items():
        i = 0
        for g in LINES[key]["show"].split("|"):
            text = g.replace("*", "")
            got = ws[i:i + len(text.split())]
            assert [plain(x) for x in text.split()] == [plain(x[0]) for x in got], f"{key}: 'show' says '{text}', the voice says {[x[0] for x in got]}"
            C.append([text, "gold" if "*" in g else "white", got[0][1] - .04, got[-1][2] + .30])
            i += len(got)
        assert i == len(ws), f"{key}: 'show' stops before {ws[i:]}"
    for p, q in zip(C, C[1:]):
        p[3] = min(p[3], q[2] - .01)
    for c in C:
        c[3] = min([c[3]] + [t for _, t in CUT if t > c[2] + .30])
    return C


if __name__ == "__main__":
    for c in build():
        print(f"{c[2]:6.2f} {c[3] - c[2]:5.2f} {c[1]:5} {c[0]}" + ("   SHORT" if c[3] - c[2] < .3 else ""))
