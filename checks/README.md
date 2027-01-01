# Checks

They find mistakes; they can't tell you a film is good. The rules behind them are in [START_HERE](../START_HERE.md).

| When | Run, from the top of the repository | It checks |
|---|---|---|
| The words | `python checks/story_check.py script.md` | Length, long sentences, when the big moments come, and the story in 12 parts. A second |
| Before rendering | `python checks/plan_check.py films/my_film/plan.csv` | The shot plan: who does what to whom, new things, light, camera, the ending. A second |
| When the film is done | `python checks/film_check.py films/my_film/FILM.mp4` | Everything below, plus loudness, hiss, fast flashing, black or stuck pictures, and numbered sheets of the whole film. One to two minutes |
| On its own | `python checks/clear_check.py FILM.mp4` | Words a minute, words by 10 seconds, stillness, shot length |
| On its own | `python checks/look_check.py FILM.mp4` | Detail, colour, darkness and movement beside eight rich-looking films |
| On its own | `python checks/flashes.py FILM.mp4` | Fast changes from light to dark, which can make some viewers ill. Works on a folder of pictures too |
| On its own | `python checks/opening.py FILM.mp4 [ONE_YOU_ADMIRE.mp4]` | Do the first six seconds hit? Loudness, bass, thumps |

**While you build,** from your film's own folder (`films/my_film`):

| Run | It shows |
|---|---|
| `python ../../checks/rows.py 6 10` | Six pictures of every shot in rows, in `t/`. Look at them before you join anything |
| `python ../../checks/jumps.py` | Single pictures that leap out of their shot |
| `python ../../checks/damaged.py film/frames/full` | Pictures cut short, for example by a full disk |
| `python ../../checks/listen.py` | How loud the music and the effects are in each shot, and dead holes |
| `python ../../checks/covered.py` | Words with a loud effect on top of them |
| `python ../../checks/hear.py` | What a listener catches in the finished mix, beside the script |

- **FIX** means go back. **LOOK** means have a reason.
- `film_check.py` ends with a list only eyes and ears can do. Do it.
- Films under 40 seconds are measured more gently by `plan_check.py`.
- `clear_check.py`, `film_check.py` and `hear.py` listen with speech-to-text. They need `ASR_PY` in `local.sh`, or a Python with `faster-whisper`. The model downloads the first time. After that nothing leaves your computer.
- **`flashes.py` is a warning light, not the official test for flashing.** If your film flashes on purpose, have it tested properly.
- The limits came from eleven story shorts, and for the look from eight. For another kind of video, treat them as a comparison, not a pass mark.
