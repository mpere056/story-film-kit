# Testing with AI viewers

These are AI viewers, not people. They are useful for one thing and not for another.

| You want to know | Use them? | How |
|---|---|---|
| Is this moment understood? Did my edit fix it? | **Yes** | Test A. The answer is right or wrong, so taste matters less |
| Where does a viewer get lost or bored? | As a pointer only | Test B. Look at the seconds they name, then judge the film yourself |
| Which film is best? Will it be a hit? | **No** | In our rounds they couldn't reliably tell known hits from other films. Test C checks that first |
| Will real people watch it? | **No** | Show five people a phone, or post it |

## What we learned the hard way

- **More agents is not more evidence.** Agents of one model behave like one person asked many times: once, all 14 left the same known hit before its end. Use few viewers per film, and more films.
- **Saving is free, so everyone saves.** Viewers now choose between the next episode and an unknown new video.
- **A very dull control proves nothing.** To show the test can recognise a hit, you need ordinary films of the same kind that didn't do well.
- **Only age, viewing habit and place vary,** never tastes. Change `AGES` in `solo.py` to your audience.
- **Never call them real people,** and never add their counts to real ones.

## A. Old cut against new cut

1. **Write the list before anyone watches:** the question, the right answer, and the second by which the answer has been on screen. Change one thing between the cuts. Ask openly ("What did...", never "Did you notice...").

```json
{"primary":"probe","films":[
 {"name":"Door old","path":"old.mp4","group":"selected","pair":"door","cut":"old","probe":"Why did he go back?","key":"He left his sister's coat.","probe_at":40},
 {"name":"Door new","path":"new.mp4","group":"selected","pair":"door","cut":"new","probe":"Why did he go back?","key":"He left his sister's coat.","probe_at":40}]}
```

2. **Pack the films, then make the panel.** Films need at least 26 seconds, and speech-to-text for `words` (`ASR_PY` in `local.sh`).

```
python -B viewer_tests/pack.py list.json films/test_cuts
python -B viewer_tests/solo.py prepare films/test_panel films/test_cuts/cache 4101 ending 12 words
```

Read the heard words in `films/test_cuts/media/private/manifest.json` first and correct clear mishearings, the same way in both cuts.

3. **Send the viewers** (below), then:

```
python -B viewer_tests/solo.py report films/test_panel
python -B viewer_tests/edit_test.py sheet films/test_panel
python -B viewer_tests/edit_test.py score films/test_panel A.csv B.csv
```

`sheet` writes the answers with the cuts hidden. Two fresh agents mark it separately (1 right, 0 wrong, ? can't tell), and `score` compares the cuts.

| Viewers per cut | If a quarter understood the old cut, the new one must reach |
|---:|---:|
| 6 | can't show it |
| 8 | 96% |
| 12 | 85% |
| 24 | 68% |
| 40 | 58% |

"No clear difference" from 12 viewers means not proven either way.

## B. Would they stay?

The same, with `voluntary` in place of `ending`. Viewers may leave at 12 seconds and about every 12 after. Leaving is final. Never pool this with test A, and don't compare films of very different lengths without looking at `windows.csv`.

## C. The hit check, before any ranking

Put at least 4 known hits (`reference`), 4 known ordinary films (`ordinary`) and a quiet film (`control`) in one voluntary list. `gate.py` asks whether hits beat ordinary films more often than shuffled labels would. The result is in `checks.json`.

- **not calibrated** or **failed**: no ranking, and no percentages quoted to anyone.
- **passed on these titles only**: repeat once on titles you never used while building the test. Even then it isn't a view forecast.

## Sending viewers

**Keep them unspoiled. This matters most.** A helper started from your own chat may see your messages and know which film you like.

1. Copy the tools and the panel to a folder with a neutral name, with nothing in it that says what the test is for.
2. Run `python -B solo.py stills PANEL` once.
3. Start one separate session that is told only the folder and the seat numbers. It starts one fresh, read-only agent per seat, with the same mix of models for every film.
4. The whole prompt is: `Read .../VIEWER.md and follow it through completion. Your seat is S0001.` Put the real paths in the copy of [VIEWER.md](VIEWER.md).
5. Collect with `python -B solo.py collect PANEL FOLDER_WITH_THE_AGENTS_RECORDS`, or let agents that may write use `turn`, which saves as it goes.

Never replace a viewer because of its answers. Don't read results until every seat is done.

## Before you believe a result

**Never let AI viewers choose the winner.** Two of them scored 65 openings from two channels without seeing the views. On one channel their "would keep watching" went against the real views (−0.40). Plain questions with an answer you can point to were far more useful. ([Analysis 19](../analyses/19_ONE_OFF_HITS.md))

1. `checks.json`: playback problems, and whether everybody simply agreed about everything.
2. The one outcome you chose beforehand. Anything else is marked EXPLORATORY: it can suggest the next test, not settle this one.
3. The range, not only the difference. "+30% (could be -5% to +60%)" is not a win.
4. Two or three of the actual answers against the actual film.
5. What got worse.

## Ask real people

A handful of real viewers beats a hundred agents on taste. Play one film on a phone with no introduction (with a parent's OK for children). Note when they look away. Ask "what happened?", then "the next one, or something else?"

Tests for these tools: `cd viewer_tests && python -B test_tools.py`
