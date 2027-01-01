# The starter: a tiny film to build on

> **Each part has been tested, but not yet all together as one finished film.** The sample's voices haven't been made, so do step 3 before step 4.

Six seconds, two people, one balloon full of flour, four shots. It covers every step, from the words to a finished video. **Make your copy, get it running, then replace its words and shots with yours.** The rules for each step are in [START_HERE](../START_HERE.md). This page is only the commands.

From the top of the repository, once:

```
python film_kit/faces.py                 paints the faces
bash starter/new.sh my_film              makes films/my_film
cd films/my_film
```

All commands below run from your new folder. **Writing the scene is the hard part: keep [WRITING_A_SCENE.md](WRITING_A_SCENE.md) open.**

| Step | Do this | You get |
|---|---|---|
| 1. Words | `python ../../checks/story_check.py script.md`, then write `lines.json`: who says it, the words, the quiet before it, the words on screen | |
| 2. Shot plan | fill in `plan.csv`, then `python ../../checks/plan_check.py plan.csv` | what to fix before any rendering |
| 3. Free voices | `bash voice/run.sh` (up to a minute a line) | `voice/lines/`, `voice/words.json` |
| 4. The clock | edit the marked part of `film/when.py`, then `python film/when.py plan` and `python captions.py` | every shot's start, end and words. `plan.csv` gets the real ones, so run the plan check again |
| 5. The scene | write `film/scene.py`, then `bash film/go.sh check` and `bash film/go.sh small` | overlaps and camera heights; `film/small.jpg`. **Look at it** |
| 6. Sound | `python music.py sound/music.wav`, then `python sound.py sound/mix.wav sound/music.wav`, then `python music_check.py` | `sound/mix.wav`, and whether the music fits round the voice |
| 7. Moving rough | `bash film/go.sh rough`, then `python cut.py film/frames/rough sound/mix.wav rough.mp4` | something to show people |
| 8. Full size, once it's agreed | `bash film/go.sh full`, look at `python ../../checks/rows.py 6 10`, then `python cut.py film/frames/full sound/mix.wav NAME.mp4 day` | the film, and a smaller phone copy. `day` is the last polish: [looks](../film_kit/README.md#the-last-polish) |
| 9. Check | `python ../../checks/film_check.py NAME.mp4` | what to fix, and a list to look and listen for |

`cut.py` counts missing pictures. In a rough, two out of three are missing and that's right. In the full film it must say 0.

## What's in here to copy

| Problem | Already solved in |
|---|---|
| Something passes from hand to hand without jumping | `handover()` in `film/stage.py`, used in shot p1 |
| A hand lands exactly on a thing or a person | `reach_()`, shots p1 and p3 |
| Talking mouths on the right words | `talkf("a2")`, shot p2. With a feeling: `moodf("a2", "cheese")`, after running `bigfaces.py` |
| Lamps that bleach pale ground | `not_on(["ground"], LSETS["night"][2:4])` in `film/stage.py` |
| Words that cover a sign or a face in one shot | `AT` in `captions.py` |
| A burst with a flash, lumps and powder | `bang.at()`, shot p3 |
| A funny touch straight after its cause | `LUMP` in `film/when.py`, shot p3 |
| Hair sinking into a coat when somebody leans | `hair_in_front()` in `film/stage.py` |
| Several times of day | `lightset("sunset", *SUNSET)`, and the others at the top of `film/stage.py` |
| Two people overlapping | `film/check_scene.py`. Touching hands are fine |
| A throw, a two-handed hold | `throw()`, `flight()`, `hold_both()` in `film/stage.py` |
| One small change without rendering the film again | `film/shift.py` |

## Good to know

- **The sample tests the machinery, not taste.** `film_check.py` will grumble about it, because it's six seconds with one light.
- **Voices:** without a sample, everybody speaks in the program's own voice. For different voices, put a clean ten-second recording that you may use in `voices/NAME.wav` at the top of the repository, and write that name in `who`.
- **More than one scene file:** `SCENE=yard.py bash film/go.sh small`. Give each file only its own shots.
- **Never render into a folder that holds an older version.** The third word of `go.sh full` names a new one.
