# bash voice/run.sh            free stand-in voices for every line in lines.json: speaks 4 takes, listens to them, keeps the best -> voice/lines/*.wav, voice/words.json
# bash voice/run.sh a2 a4      only these lines
# If you want paid voices, record them ONCE, at the very end, when the film is agreed (START_HERE.md, step 8)
# The first run downloads the free voice models (a few GB). After that:  HF_HUB_OFFLINE=1 bash voice/run.sh  keeps it off the internet
cd "$(dirname "$0")"; mkdir -p raw
d=$PWD; while [ ! -f "$d/config.sh" ]; do d=$(dirname "$d"); done; . "$d/config.sh"
"$VOICE_PY" speak.py ${K:-4} "$@" > speak.log 2>&1 || { tail -5 speak.log; exit 1; }
python - <<'Q'
import json, pathlib
L = json.loads(pathlib.Path("../lines.json").read_text(encoding="utf-8"))
pathlib.Path("raw/list.tsv").write_text("".join(f"{p.as_posix()}\t{L[p.stem.rsplit('_', 1)[0]]['text']}\n" for p in sorted(pathlib.Path("raw").glob("*.wav")) if p.stem.rsplit("_", 1)[0] in L), encoding="utf-8")
Q
"$ASR_PY" check.py raw/check.json @raw/list.tsv > check.log 2>&1 || { tail -5 check.log; exit 1; }
"$ASR_PY" pick.py lines "$@"
