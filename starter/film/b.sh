# bash b.sh SCRIPT ARGS... : run a script in Blender, print only what matters (T=60 for more lines)
d=$PWD; while [ ! -f "$d/config.sh" ]; do d=$(dirname "$d"); done; . "$d/config.sh"
"$BLENDER" -b --factory-startup --python "$1" -- "${@:2}" 2>&1 | grep -vE "^(Blender|Read|Fra:|Saved|Time|$)|quit" | tail -${T:-14}
