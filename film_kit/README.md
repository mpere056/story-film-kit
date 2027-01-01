# Film kit: people, places and movement for Blender

Everything is made by code in Blender 5.2 (Eevee). Nothing is downloaded. **Starting a film? Use [the starter](../starter/README.md)** and keep [Writing a scene](../starter/WRITING_A_SCENE.md) open. The level to aim for: [Look and motion](../guides/LOOK_AND_MOTION.md).

| File | What it is |
|---|---|
| `base.py` | shapes (`rbox`, `ball`, `tube`, `Bag`, `pivot`) and `surf()` materials: canvas, knit, cord, leather, wood, stone, metal, snow, hair, skin, ice |
| `body.py` | hair locks, stitches, the resting pose, and how a painted face goes on a head |
| `people.py` | `Person` and `Person2` (body, clothes, hands, hair, hat), `Chain` (scarves and plaits that swing late), `point()`, `carry()` |
| `cast.py` | three example people: `boy()`, `girl()`, `grownup()`. **Copy one and change it** |
| `faces.py` | paints every face: `python film_kit/faces.py`. Run it once before your first render, and again after a change to `WHO` |
| `bigfaces.py` | 23 bigger expressions that can be told apart on a phone, and ten moods that keep their eyes while the mouth talks. Run it once, then use `"b-cheese"` like any other face |
| `finish.py` | the last polish on finished pictures |
| `fur.py` | real fur: Blender hair gathered into locks |
| `places.py` | `park()`, and the parts to build another place: houses, trees, pines, lamps, stalls, fences, flags, ground. `WINTER[0] = True` before building adds snow |
| `hits.py` | `Bang`: a star for three pictures, a flash, a ring of powder, lumps in several sizes |
| `motion.py` | timed poses, breathing, swinging parts, movement blur, camera, sky, powder, flying lumps, `Film` and `run` |
| `look.py`, `side.py` | one still of a person; pictures side by side |
| `b.sh` | runs a script in Blender and prints only what matters |

## A person of your own

1. Add a line to `WHO` in `faces.py` (brows, eye colour, freckles, nose) and run it.
2. Copy `boy()` or `girl()` in `cast.py`, with the new face's name second. `Person2` has more hair: crop, quiff, bunches.
3. `bash film_kit/b.sh film_kit/look.py` shows how to take a still (its first lines say what to type).

**A boy must read as a boy at phone size:** short messy hair on top, bare ears and jaw, thick low brows, a wide square jacket.

## The last polish

Blender's picture is flat beside a hit's. `finish.py` lets light spill softly round bright things, makes the colour richer, keeps the shape of pale ground and deepens the corners. `cut.py` in the starter does it while it joins the film:

```
python cut.py film/frames/full sound/mix.wav NAME.mp4 day                     one look
python cut.py film/frames/full sound/mix.wav NAME.mp4 day,d:night,p4:room     night for shots starting with d, room for p4
```

`day`, `gold`, `night`, `fire` and `room`. Each has a `_rich` version with twice the glow. Try two or three on stills first: `python film_kit/finish.py IN OUT LOOK`. It can't rescue a pale scene. Colour the lights and the place first.

## Learned on the way

- **Leave about 3.8 between two people side by side,** each turned a little to the other, or their shoulders pass through each other. `check_scene.py` in the starter finds it.
- **A thing that changes hands is one object** the whole way (`handover()` in the starter). Two copies swapped at a cut look like teleporting.
- **Something pressed on glass stays where it touches** while the body moves behind it. If it slides about on its owner instead, it looks fake.
- **If shaking starts when something lands, the thing gets the blame.** Show the real cause first, and let nothing else keep time with it.
- **Hair and plaits sink into the coat** when somebody leans forward (`hair_in_front()` in the starter).
- **A page or sign seen close is painted,** not built from tubes and circles.
- **The picture is tall and narrow.** Put a third person behind and between, not beside.
- A raised arm crosses the face in a close shot. Use `La=0, Lo=150` for straight up and out.
- Breath goes below the nose. A puff in front of the eyes hides the acting.
- Scarves whip over faces on a fast move. Start less low, or raise the chain's `drag` and `grav`.
- Fur on a hat trim looks like straw. Woolly knobs read as fleece. Fur also eats graphics memory: one Blender at a time.
- Keep each shot's thrown lumps in that shot (`lumps_only_in_their_shot`), or they lie about in the next one.
- Render a small sheet of 15 to 20 pictures first. It shows nearly every framing mistake.
