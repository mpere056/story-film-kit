# Writing a scene: the sheet to keep open

Everything you need to change `film/scene.py` without reading the kit's code. [The sample scene](film/scene.py) has a hand-over, a poke and a burst to copy.

## Where things are

- Ground is height 0. People are 6.6 tall. **Everyone faces the camera, which is at -y.** A bigger y is further away.
- **x is left and right as we see it:** minus is our left, plus is our right.
- **"L" is the hand on OUR right** when somebody faces us, and "R" the one on our left.
- Two people side by side: x = -1.95 and 1.95, yaw 26 and -26. That's 3.9 apart, turned to each other.

**`park()`**: free floor x -7 to 7, y -10 to 6. Behind it a picket fence (y 8), two houses, trees, flags across at y = 5, lamps at x ±6.5. For another place, copy `park()` in [places.py](../film_kit/places.py).

## How far back does the camera go?

A key is `(time, camera, looked at, tilt, angle, ease)`. At angle 40 you see about **0.41 × distance** across and **0.73 × distance** up and down.

| You want | Distance |
|---|---|
| one face | 6 to 8 |
| head to waist | 10 to 12 |
| one whole person | 13 to 15 |
| two people side by side | 16 to 18 |
| two people, with room round them | 22 |
| three things in a row | 25 |

Camera height 2 to 3, looking at 4.5, looks up at them. Height 6 to 7, looking at 4.3, looks down.

## Moving a person

A pose is a few numbers. Say only what changes. `alive([(time, pose, ease), ...], seed)` moves between them and makes the person breathe.

| Key | Plus means | |
|---|---|---|
| `x`, `y`, `z` | place; `z` is a hop | |
| `yaw` | the whole body turns to our right | 180 = back to us |
| `bend` | chest leans forward | -10 to 16 |
| `lean`, `twist` | chest tips to our right; chest turns to our right | |
| `nod` | looks **down** | -20 to 20 |
| `turn`, `tilt` | head turns to our right; head tips to our right | |
| `La`, `Ra` | arm goes **back**. Minus goes forward: -90 straight ahead, -165 up behind the ear | |
| `Lo`, `Ro` | arm goes out to the side. 150 with `La` 0 is straight up | 6 is hanging |
| `Ll`, `Rl` | leg goes back. Minus is forward | |
| `curl` | 1 a fist, 0 an open hand | |
| `squash` | below 1 squashed, above 1 stretched | .94 for a landing |

**Ease** (how it arrives): `io` smooth, `out` fast then settling (a reaction), `in2` slow then fast (a hit), `back` overshoots.

| To do this | Use |
|---|---|
| put a hand exactly on something | `reach_(person, moves, "L", place, ramp((t0, 0), (t1, 1)))` |
| pass something over | `handover(...)`: shot p1 of the starter |
| throw | `alive(throw(base, t0), seed)`, then `flight(glove(...), target, t0, t1, height)` for the ball |
| hold something with both arms | `hold_both(person, moves, middle, r)`. Middle at height 2.75 or lower and 2.1 in front, or it hides the face |
| stand about; cheer | `idle(x, y, yaw, seed)`; `cheer(x, y, yaw, seed, when)` |

## Faces

`faces((0, "calm"), (HIT, "wow"), *talkf("a2"))`: a time and a face. `talkf` moves the mouth on every word of a line.

- The faces: calm, smile, grin, laugh, laugho, proud, wow, oh, flat, deadpan, firm, grit, sly, sly2, whisper, talk, talk2, sing, blink, grinblink, side, side2, deadside, deadside2, up, upgrin, down, downo, worry, sad, sadown, hope, kind
- The pictures are in `film_kit/faces/` after `python film_kit/faces.py`. A face that isn't there stops the script. For bigger ones that read on a phone, run `python film_kit/bigfaces.py` and write `"b-gasp"`; `moodf("a2", "cheese")` talks with a feeling.

## Who there is

`boy()`, `girl()` and `grownup()` in [cast.py](../film_kit/cast.py). They're examples: [make your own](../film_kit/README.md#a-person-of-your-own). The voice is separate: it's the `who` in `lines.json`.

## A thing of your own

`Bag().add(shape, material, M((x, y, z), (turns)))...obj("name", pivot)`. Shapes: `rbox` (a rounded box), `ball`, `tube`, `cone`. Materials: `surf("#9A6A3C", "wood")`, or paint, canvas, knit, leather, snow, stone, metal, ice. Copy the balloon in the sample scene. If it moves by itself, set `thing["mover"] = 1`, or it won't blur.

## Before you call it done

`bash film/go.sh check`, then `bash film/go.sh small`, then look. On the sheet: is anything in front of a face? Is the thing being talked about in the picture at the **start** of its shot? Is the last picture of the film the one you meant?
