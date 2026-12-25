# bash starter/new.sh NAME      (from the top of the repository) makes films/NAME, a new film folder. git ignores films/, so your films stay yours
S=$(cd "$(dirname "$0")" && pwd); D="$(dirname "$S")/films/$1"
[ -n "$1" ] || { sed -n 1p "$0"; exit 1; }
[ -e "$D" ] && { echo "$D is already there: pick another name"; exit 1; }
mkdir -p "$D/film" "$D/voice/lines" "$D/sound"
cp "$S"/*.py "$S"/lines.json "$S"/plan.csv "$D/"; cp "$S"/film/*.py "$S"/film/*.sh "$D/film/"
cp "$S"/voice/*.py "$S"/voice/run.sh "$D/voice/"
cp "$S"/voice/words.json "$D/voice/" 2>/dev/null && cp "$S"/voice/lines/*.wav "$D/voice/lines/" 2>/dev/null || V="bash voice/run.sh   (makes the voices)   then  "
echo "made $D"; echo "next: cd there, then  ${V}python film/when.py  and  bash film/go.sh small"
