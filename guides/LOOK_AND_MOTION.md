# Look and motion: the quality bar

What good 3D and animation look like in this kind of video, how far a simple film usually is from it, and how to get there in Blender on one ordinary computer.

[START_HERE](../START_HERE.md) still comes first: a rich picture of a story nobody follows is worth nothing. Take techniques from these films, never their characters, places or designs.

**The bar** is two studied films: *Half a Sword* (a boy with a broken sword) and *Hero* (a hero who becomes the villain he beat). They were studied from frame strips (every frame around the big hits), full-size stills, and measurements next to four of our own early films. Which program they used, and how long they took, isn't known.

## The short version

1. **Their people are plain blocks.** Boxy heads, stiff arms and legs, no elbows or knees that we could see. The quality is in what's *on* the blocks, and how they move.
2. **Nothing is one flat colour.** Cloth has folds and seams, wood has grain, metal has dents, stone has chips.
3. **Every hero wears about 12 to 15 separate things.** Our weak films had 6 or 7.
4. **There is always a place.** A town up a hill, a forest, a hall. Never a blank slope.
5. **Something soft trails behind everything that moves:** scarf, cape, hair tips, skirt.
6. **A hit is a recipe,** with six layers in a set order. See [The hit](#the-hit).
7. **The camera flies with the action,** and fast things blur.
8. **Strong colour, real shadows.** One warm light, one cool one, and dark parts in the picture.

## How far off is a plain film?

| | Half a Sword | Hero | Four early films of ours | Aim |
|---|---|---|---|---|
| Picture with nothing in it | 22% | 36% | 34 to 63% | 40% or less |
| Strength of colour (0 to 100) | 51 | 62 | 16 to 23 | 35 to 70 |
| Dark part of the picture | 34% | 53% | 3 to 6% | 15 to 60% |
| Middle brightness (0 to 100) | 41 | 27 | 67 to 78 | 25 to 60 |
| Whole picture moving | 3.4 | 2.9 | 0.3 to 0.8 | 1.5 to 5 |
| Liveliest part moving | 7.0 | 7.3 | 1.9 to 2.7 | 4.5 to 10 |
| Pictures a second | 30 | 60 | 24 | 30 |

"Moving" is measured between pictures about a twelfth of a second apart. Cuts add to it, so it flatters films with many cuts, such as Hero. `look_check.py` in [checks](../checks/README.md) measures all of this. A good number is not a good picture: LOW or HIGH only says "look here first". Pale ground, such as snow or sand, makes a film paler than these two will ever be. It doesn't excuse 3% dark.

## 1. The people

What a hero at this level is made of, for example: about 30 separate hair spikes with streaks painted in, one odd-coloured lock, a mark on the cheek, a fat scarf with a fringed end and a long tail, a tunic with a laced neck and sewn seams, two patches with visible stitches, rolled cuffs, wrapped forearms, a rope belt with a knot, a pouch, boots with laces.

- **12 or more separate things on a main character, 6 on a background one.** Count them. Seams, buttons, cuffs, patches, zips, laces and pockets all count. A second colour doesn't.
- **Layers stick out.** A collar stands off the neck, a cuff is wider than the arm, a hem flares past the legs. That breaks up the box shape.
- **One thing that swings:** scarf tail, hat bobble, coat hem, plait.
- **One mark that names them from behind and at thumbnail size.** An odd-coloured lock, a mop of orange curls.
- **A boy must read as a boy, and a girl as a girl, at phone size.** What the hits do for boys: short messy hair on top only, bare ears and jaw, thick low brows, a wide square jacket.
- **Fingers for anyone who holds something in a close shot.** If they wear mittens, give them a seam, a cuff and a closed grip.
- **Hair: 25 or more pieces with a pointed end,** in 3 or 4 sizes, with streaks lighter and darker than the base.
- **Eyes have weight.** A dark upper lid line, a coloured eye with a light spot and thin brows that move, or just plain black dots. Both work. Pick one style for a whole series.
- **The face changes about once a sentence,** and the eyes go to the thing before the head does.

## 2. Surfaces

Every material needs **four things** beyond its colour:

1. **A second tone,** patchy, about 15 to 40% darker.
2. **A grain that says what it is:** knit, weave, wood lines, dents, chips.
3. **Edges and joints that differ:** worn pale on edges, dirt in corners, a seam where two pieces meet.
4. **Its own shine.** Hair is glossy, wool is dull, ice is wet, metal has a hard bright spot.

Skin is the exception: smooth, with only a soft change of tone.

Worth copying as *techniques*: rust that is a colour, a roughness and a bitten edge all at once; slime you can see through, with bubbles inside and a bright rim; glowing cracks and letters that really light the face beside them.

**Whatever covers most of the picture needs the most work,** usually the ground. Snow, for example, wants ripples, lumps, footprints and tracks, blue shade and warm light, and sparkle close up.

**A close-up of a page, poster or sign is a close-up of art,** once it fills about a third of the picture. Paint it. Never build it from tubes and circles.

## 3. Places

- **Three depths in every wide shot:** something close and soft at the edge, the people, and a far place with its own shape.
- **Something at the top of the picture:** bunting, branches, arches, chains, a tower.
- **The ground has a pattern.** Coloured tiles, grass, cracked slabs. It shows speed, and it makes feet look planted.
- **Build one place really well and turn round in it.** One town square can serve 30 seconds: castle one way, town the other, sea the third.
- **Crowds are cheap copies,** each with its own hat, colour and pose. Everyone does something.
- **Something always floats:** dust, leaves, butterflies, embers, confetti.

## 4. How things move

| What they do | How long it takes |
|---|---|
| Wind-up before a hit: body turns away, holds | 0.3 to 0.4 s |
| The swing itself | 1 or 2 pictures at 30 a second, very blurred |
| Hold on the finished pose after contact | about 0.3 s |
| Back to standing | about 0.3 s |
| A spin to face something | 5 pictures, blurred |
| Straining to pull something out, then it's out | about 0.6 s, then 4 or 5 blurred pictures |
| Something soft lands: half as tall, much wider, then springs back taller | flat for 2 or 3 pictures, back in about 5 |

- **Slow, sudden, still.** Slow wind-up, sudden move, hold. One smooth ease for everything means nothing has weight.
- **The whole body does it.** Hips turn, the chest leans, the back foot slides, the head arrives last.
- **Soft things arrive late.** When the body stops, the scarf keeps going, then swings back. To start from (a guess, tune by eye): 0.2 to 0.4 s, 2 to 4 pictures late, one overshoot.
- **Squash soft things, never hard ones.** Stone and wood shake, crack or bounce.
- **The other person reacts.** The body flinches, the crowd jumps, the banner shakes.
- **Nobody freezes.** Standing still means breathing, a small sway, a blink every 2 to 4 seconds and a glance.
- **Blur everything fast.** It's why one or two pictures are enough for a swing.

## The hit

Half a Sword uses this for every hit and only changes the size. It works for anything smashing, landing or bursting, and for a number changing.

1. **Wind-up** and hold, 0.3 to 0.4 s.
2. **Swing,** 1 or 2 blurred pictures, with a bright trail.
3. **Contact, one picture:** a hot flash at the point, coloured light on everything near, and the crack or dent already there.
4. **Ring** grows outward, thin and see-through, gone in 0.2 to 0.3 s.
5. **Bits:** 3 sizes. Dust starts just after the ring, chunks fly past the camera, small bits bounce and stay.
6. **After:** the camera jolts for 3 to 5 pictures, the hero holds the pose, dust hangs for about a second, and the damage stays.

**Make a ladder by adding layers, not only size.** ×1 bounces off. ×5 cracks it. ×20 blows it apart, and the number on screen grows too. Later, ×1 is a small bubble, ×10 a white shock on the ground, ×300 breaks the ground and lights the whole wood red.

**The one odd picture.** Just before the big blow lands in Hero, the picture turns into white lines on black for a tenth of a second. Once a film, at most. One change, never a flicker: strobing can harm people.

Its sound: [Sound, "Build an effect from layers"](SOUND.md#build-an-effect-from-layers).

## 5. Light and colour

- **One warm, one cool.** Sun and blue shade. Purple fire and teal window.
- **Let part of the picture go dark,** so the hero is the brightest or strongest-coloured thing in it.
- **A bright edge** on hair and shoulders, so people come away from the background.
- **Things that glow light their surroundings.** A red blade turns the face red.
- **Each scene gets its own colour.** Blue and white noon, peach sunset, gold forest, blue night, red cave: five in 78 seconds.
- **Light tells time.** A tree's shadow sweeps over someone lying there, so we know the day is gone.

More: [Light](LIGHT.md).

## 6. Camera

- **It travels with the thing.** Something is hit and the camera flies after it, over roofs and out to sea, in one go.
- **It swings round people while they act,** a third of a circle or more, and passes close things on the way.
- **Low for strong, high for small.** In our best film 32% of shots look up or down by 7 degrees or more.
- **Wide lens near the action,** so near hands look huge and speed feels fast.
- **It drifts even in quiet shots.**
- **Focus:** near and far go a little soft. The main thing never does.

More: [Camera](CAMERA.md).

## Why plain films fall short, and the fix

| What we did | Why it looks poor | The fix |
|---|---|---|
| One flat colour per piece | Plastic toys | A small library of surfaces: knit, felt, canvas, leather, wood, ice, brass, ground |
| Each picture posed from nothing, by a script | Blender sees no movement, so **no blur at all** | Set keys on the frames before and after, so the renderer knows the movement |
| Same reason | Scarves and hats can't trail | A small spring for each soft part, run from the start of the shot |
| One smooth ease for nearly every move | No weight | A few named moves: wind-up, snap, land, overshoot, settle |
| 6 or 7 things each | Looks unfinished | 12 or more on each main character |
| A big smooth slope with trees along the top | A blank picture | Two or three proper places, good from every side |
| Bursts of round puffs | No force | A hit with the six layers |
| 24 pictures a second | Fast moves stutter | 30 a second, with blur |

The [film kit](../film_kit/README.md) has working versions of these: surfaces, people, swinging parts, blur, hits, places and lights.

### Can an ordinary computer do it?

One shot at full size (1080 × 1920) on a graphics card with 6 GB, in Blender's Eevee.

| | Seconds a picture |
|---|---|
| Flat colours, no blur | 0.9 |
| With movement blur | 0.9 |
| Blur, new surfaces, smoother edges (32 samples) | 1.8 |
| All that, rough ground, 6,000 loose lumps, low sun | 2.5 |

- An 80-second film at 30 pictures a second is 2,400 pictures: about 1 hour 40 minutes, one at a time. Fuller places are slower.
- Two Blenders at once used about 1.7 GB. Real fur can need 4 GB by itself, so draw furry creatures with one Blender at a time.
- 12 samples looked the same as 24 in one film and took half the time. Compare side by side at full size.

**In reach:** surfaces, clothes, places, blur, trailing cloth, the hit, glow, light, camera flights. It's work, not computer power. **Harder:** a real creature such as a dragon, long fights, thick fur, water up close. Choose stories that don't need them, or give one creature a week of its own.

## The order to build it

1. **One test shot, about 6 seconds,** with everything on: one character, one good corner of a place, one hit. Show it to whoever decides, before anything else. Ours took about 20 minutes to draw and came out inside all six aims (empty 33, colour 40, dark 17, middle 49, camera 3.7, action 8.8). It was the first shot at the right level.
2. The surfaces, the hit, the spring and the named moves. Every film uses them.
3. Two or three places.
4. Main characters, one film at a time.
5. Then the film.

## The gate

Before a film goes out:

- [ ] `look_check.py` on the film ([checks](../checks/README.md)). Anything LOW or HIGH has a reason.
- [ ] Six stills beside six from films you admire, at phone size. Can you tell which is yours from quality alone?
- [ ] Main characters: 12 things, one that swings, one mark.
- [ ] No material is one flat colour, except on purpose.
- [ ] No wide shot has a blank top or a blank ground.
- [ ] Every big hit has all six layers.
- [ ] Freeze three fast pictures. They blur.
- [ ] Something soft arrives late in every shot with a moving person.
- [ ] Hand-overs, left-over props, and hair sinking into coats: looked at picture by picture ([Production lessons](PRODUCTION_LESSONS.md#props-and-bodies)).
- [ ] Any close-up of a page or sign is painted.
