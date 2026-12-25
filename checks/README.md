# Checks

Four programs. They find mistakes; they can't tell you a film is good. The rules behind them are in [START_HERE](../START_HERE.md).

| When | Run, from the top of the repository | It checks |
|---|---|---|
| Before rendering | `python checks/plan_check.py films/my_film/plan.csv` | The shot plan: who does what to whom, new things, light, camera, the ending. A second |
| When the film is done | `python checks/film_check.py films/my_film/FILM.mp4` | Everything below, plus loudness, hiss, black or stuck pictures, and numbered sheets of the whole film. One to two minutes |
| On its own | `python checks/clear_check.py FILM.mp4` | Words a minute, words by 10 seconds, stillness, shot length |
| On its own | `python checks/look_check.py FILM.mp4` | Detail, colour, darkness and movement beside two rich-looking films |

- **FIX** means go back. **LOOK** means have a reason.
- `film_check.py` ends with a list only eyes and ears can do. Do it.
- Films under 40 seconds are measured more gently by `plan_check.py`.
- `clear_check.py` listens with speech-to-text. It needs `ASR_PY` in `local.sh`, or a Python with `faster-whisper`. The model downloads the first time. After that nothing leaves your computer.
- The limits came from eleven story shorts. For another kind of video, treat them as a comparison, not a pass mark.
