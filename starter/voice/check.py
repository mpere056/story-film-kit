"""Check voice takes: transcribe each with faster-whisper (base.en, local) and measure it.
Run with ASR_PY (config.sh):  python check.py OUT.json WAV=TEXT [WAV=TEXT ...]
or                      ... check.py OUT.json @list.tsv   (lines of WAV<tab>TEXT)
For each wav: heard text, word accuracy against TEXT, median pitch (Hz), length (s), words a minute,
and word times [[word, start, end], ...]."""
import json, re, sys
import librosa, numpy as np
from faster_whisper import WhisperModel

out, args = sys.argv[1], sys.argv[2:]
pairs = []
for a in args:
    if a.startswith("@"):
        for ln in open(a[1:], encoding="utf-8"):
            if "\t" in ln:
                w, t = ln.rstrip("\n").split("\t", 1); pairs.append((w, t))
    else:
        w, t = a.split("=", 1); pairs.append((w, t))

norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("-", " ")).split()
NUM = {"50": "fifty", "20": "twenty", "700": "seven hundred", "2": "two", "200": "two hundred", "400": "four hundred", "60": "sixty", "7": "seven", "5": "five", "3": "three"}


SAY_NUM = {"10,000": "ten thousand", "0.1": "zero point one", ".1": "point one", "10": "ten"}


def acc(want, got):
    for a, b in SAY_NUM.items():
        got = re.sub(r"(?<![\d.,])" + re.escape(a) + r"(?![\d,])", b, got)
    g = " ".join(NUM.get(x, x) for x in norm(got)).split()
    w = norm(want)
    # word-level edit distance
    d = np.arange(len(g) + 1)
    for i, a in enumerate(w, 1):
        prev, d[0] = d.copy(), i
        for j, b in enumerate(g, 1):
            d[j] = min(prev[j] + 1, d[j - 1] + 1, prev[j - 1] + (a != b))
    return max(0.0, 1 - d[len(g)] / max(1, len(w)))


m = WhisperModel("base.en", device="cpu", compute_type="int8")
res = {}
for wav, text in pairs:
    y, sr = librosa.load(wav, sr=16000)
    segs, _ = m.transcribe(y, language="en", word_timestamps=True, beam_size=5)
    words = [[x.word.strip(), round(x.start, 3), round(x.end, 3)] for s in segs for x in s.words]
    heard = " ".join(w[0] for w in words)
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=600, sr=sr)
    f0 = f0[vf] if vf.any() else np.array([0.0])
    span = (words[-1][2] - words[0][1]) if words else len(y) / sr
    res[wav] = {"text": text, "heard": heard, "acc": round(acc(text, heard), 3), "f0": round(float(np.median(f0)), 1),
                "len": round(len(y) / sr, 2), "wpm": round(len(norm(text)) / max(0.3, span) * 60), "words": words}
    print(f"{acc(text, heard):.2f} f0={np.median(f0):5.0f} {len(y)/sr:5.2f}s  {wav.split('/')[-1]}  | {heard}", flush=True)
json.dump(res, open(out, "w"), indent=1)
