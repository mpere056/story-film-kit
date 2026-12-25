# Audio kit

Music and sound effects made from nothing with numpy and scipy. There are no samples, so there is nothing to license. What to do with them: [the sound guide](../guides/SOUND.md).

| File | What it is |
|---|---|
| `core.py` | noise, filters, fades, rooms, `Track` (one layer of the film's sound), `duck` (music makes room for talking), `master` |
| `instruments.py` | plucked and bowed strings, guitar, felt piano, celesta, glockenspiel, marimba, bassoon, sleigh bells, a tapped box |
| `foley.py` | hits on wood, brick, china and metal; steps, cloth, doors, wind, water, whooshes, pops, clocks, crashes |
| `score.py` | plays a written tune: each part is a list of (beat, note, how many beats, how hard) |

```
python audio_kit/foley.py some_folder
```

writes one of each effect to listen to.

```python
import sys; sys.path.insert(0, "audio_kit")
import foley as F
from core import Track, write
fx = Track(4)                                # four seconds
fx.put(F.whoosh(.4), .5, -16)                # sound, when, how loud
fx.put(F.wood(2), .9, -10)
```

The starter's [sound.py](../starter/sound.py) and [music.py](../starter/music.py) are complete examples.

- **No wind, air or room tone under a whole film.** People hear it as static.
- `foley.wind` and `foley.indoors` are for short moments.
- These instruments sound small and handmade. For a big modern track, use something else and give the WAV to `sound.py`.
