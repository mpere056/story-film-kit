"""Choose the best take, from check.py's results.
  pick.py lines  -> lines/<line>.wav (trimmed, levelled) + words.json {line: [[word, start, end], ...]} + picked.json
Run with ASR_PY (config.sh). The checks themselves come from check.py (faster-whisper base.en, local)."""
import json, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
mode = sys.argv[1]
# typical speaking pitch (Hz) for each voice; a take far outside is the wrong age or sex
PITCH = {}                                                  # for example {"boy": (180, 300), "girl": (240, 420)}. A voice that isn't listed is judged on its words only


def fit(f0, who):
    lo, hi = PITCH.get(who, (0, 9999))
    return 0 if lo <= f0 <= hi else min(abs(f0 - lo), abs(f0 - hi)) / lo


lines = {k: v for k, v in json.loads((HERE.parent / "lines.json").read_text()).items() if k != "cast"}
res = json.loads((HERE / "raw" / "check.json").read_text())
OUT = HERE / "lines"; OUT.mkdir(exist_ok=True)
TARGET = {1: 200, 0: 175, -1: 140}                       # words a minute wanted, by the line's rate
FORCE = {}
words, picked = {}, {}
for name, L in lines.items():
    if sys.argv[2:] and name not in sys.argv[2:]:         # pick.py lines NAME ..: only these, the rest stay as they are
        continue
    takes = [(w, r) for w, r in res.items() if pathlib.Path(w).stem.rsplit("_", 1)[0] == name]
    if not takes:
        print("MISSING", name); continue
    who = L["who"]
    def score(t):
        r = t[1]
        return r["acc"] * 3 - fit(r["f0"], who) - abs(r["wpm"] - TARGET[L["rate"]]) / 200
    wav, r = max(takes, key=score)
    if name in FORCE:                                      # a take chosen by ear/eye over the score
        wav, r = next(t for t in takes if pathlib.Path(t[0]).stem == FORCE[name])
    a, sr = sf.read(wav, dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    w = r["words"]
    t0 = max(0.0, (w[0][1] if w else 0) - 0.06)
    env = np.convolve(np.abs(a), np.ones(int(sr * 0.01)) / (sr * 0.01), "same")
    on = np.where(env > 0.01)[0]
    s = max(0, min(int(t0 * sr), on[0] - int(0.03 * sr) if len(on) else 0))
    e = min(len(a), (on[-1] if len(on) else len(a)) + int(0.12 * sr))
    a = a[s:e]
    a[:int(0.005 * sr)] *= np.linspace(0, 1, int(0.005 * sr)); a[-int(0.03 * sr):] *= np.linspace(1, 0, int(0.03 * sr))
    a = a * (0.9 / max(1e-6, np.abs(a).max()))
    # pace: speed a slow take up (pitch kept, ffmpeg atempo) towards the wanted words a minute, at most x1.3
    want = {1: 200, 0: 180, -1: 150}[L["rate"]]
    tempo = min(1.3, max(1.0, want / max(60, r["wpm"])))
    sf.write(OUT / f"{name}.wav", a, sr, subtype="PCM_16")
    if tempo > 1.01:
        tmp = OUT / f"{name}_t.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / f"{name}.wav"), "-af", f"atempo={tempo:.4f}",
                        "-c:a", "pcm_s16le", str(tmp)], check=True)
        tmp.replace(OUT / f"{name}.wav")
    off = s / sr
    toks = [t.strip(".,?!") for t in L["text"].split()]
    if len(w) == len(toks):
        out = [[tok, round(x[1] - off, 3), round(x[2] - off, 3)] for tok, x in zip(toks, w)]
    else:                                                 # spread the text's words over the heard span
        a0, a1 = (w[0][1] - off, w[-1][2] - off) if w else (0, len(a) / sr)
        n = [len(t) + 2 for t in toks]; t = a0; out = []
        for tok, k in zip(toks, n):
            d = (a1 - a0) * k / sum(n); out.append([tok, round(t, 3), round(t + d, 3)]); t += d
    out = [[x[0], round(x[1] / tempo, 3), round(x[2] / tempo, 3)] for x in out]
    words[name] = out
    picked[name] = {"tempo": round(tempo, 3), "take": pathlib.Path(wav).name, "acc": r["acc"], "f0": r["f0"], "wpm": r["wpm"], "heard": r["heard"]}
    flag = "  <-- CHECK" if r["acc"] < 0.9 else ""
    print(f"{name:12} {pathlib.Path(wav).name:16} acc={r['acc']:.2f} wpm={r['wpm']:3} f0={r['f0']:.0f} {len(a)/sr/tempo:4.2f}s x{tempo:.2f}{flag}")
old = lambda f: json.loads((HERE / f).read_text()) if sys.argv[2:] and (HERE / f).exists() else {}
words, picked = {**old("words.json"), **words}, {**old("picked.json"), **picked}
(HERE / "words.json").write_text(json.dumps(words, indent=1))
(HERE / "picked.json").write_text(json.dumps(picked, indent=1))
