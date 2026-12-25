# Where your programs are. Don't edit this file: put your own lines in local.sh next to it (git ignores that one). For example:
#   BLENDER="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
#   VOICE_PY="$HOME/.venvs/chatterbox/bin/python"      a Python with chatterbox-tts and a CUDA build of torch
#   ASR_PY="$HOME/.venvs/asr/bin/python"               a Python with faster-whisper, librosa and soundfile
BLENDER=blender; VOICE_PY=python; ASR_PY=python
_r="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$_r/local.sh" ] && . "$_r/local.sh"
export BLENDER VOICE_PY ASR_PY
