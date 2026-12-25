"""Free stand-in voices, on this computer (Chatterbox). Speaks every line of ../lines.json in the voice named by its "who". Use run.sh, not this.
Writes raw/<line>_<take>.wav."""
import json, os, pathlib, sys
import torch, torchaudio
from chatterbox.tts import ChatterboxTTS

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE / "raw"
RAW.mkdir(exist_ok=True)
TAKES = int(sys.argv[1]) if len(sys.argv) > 1 else 3
only = set(sys.argv[2:])
lines = {k: v for k, v in json.loads((HERE.parent / "lines.json").read_text()).items() if k != "cast"}
VOICES = next(p for p in HERE.parents if (p / "film_kit").is_dir()) / "voices"     # WHO.wav: about 10 clean seconds of a voice you have permission to use
# rate (from the script's cues): +1 fast/excited, 0 lively, -1 slow -> (exaggeration, cfg_weight, temperature)
STYLE = {1: (0.75, 0.35, 0.8), 0: (0.55, 0.45, 0.8), -1: (0.4, 0.55, 0.7)}
PER_WHO = {}                                          # who: a little more (+0.1) or less (-0.05) expression than the rate gives

model = ChatterboxTTS.from_pretrained(device="cuda")
HALF = os.environ.get("HALF", "1") == "1"            # half precision for the word model: about half the graphics memory
if HALF:
    model.t3.to(dtype=torch.float16)
    torch.cuda.empty_cache()


OWN = model.conds                                     # the voice the program comes with, used when there is no sample


def say(text, ref, ex, cfg, temp):
    if ref is None:
        model.conds = OWN
        model.conds.t3.emotion_adv = ex * torch.ones(1, 1, 1, device=model.device)
        if HALF:
            model.conds.t3 = model.conds.t3.to(dtype=torch.float16)
        return model.generate(text, exaggeration=float(model.conds.t3.emotion_adv[0, 0, 0]), cfg_weight=cfg, temperature=temp)
    model.prepare_conditionals(ref, exaggeration=ex) if not HALF else _half(ref, ex)
    return model.generate(text, exaggeration=float(model.conds.t3.emotion_adv[0, 0, 0]), cfg_weight=cfg, temperature=temp)


def _half(ref, ex):
    model.t3.to(dtype=torch.float16)
    model.prepare_conditionals(ref, exaggeration=ex)
    model.conds.t3 = model.conds.t3.to(dtype=torch.float16)


for name, L in lines.items():
    if only and name not in only:
        continue
    ref = VOICES / f"{L['who']}.wav"
    ref = str(ref) if ref.exists() else None
    ex, cfg, temp = STYLE[L["rate"]]
    ex = max(0.25, min(1.0, ex + PER_WHO.get(L["who"], 0)))
    ex, cfg = float(os.environ.get("EX", ex)), float(os.environ.get("CFG", cfg))   # one-off overrides for a retry
    k0 = int(os.environ.get("K0", 0))                                                   # retry takes are numbered after the first ones
    for k in range(k0, k0 + TAKES):
        torch.manual_seed(7 + 101 * k)
        wav = say(L["text"], ref, ex, cfg, temp)
        torchaudio.save(str(RAW / f"{name}_{k}.wav"), wav.cpu(), model.sr)
    print(name, L["who"], f"ex={ex:.2f} cfg={cfg}", flush=True)

