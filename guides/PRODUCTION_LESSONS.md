# Production lessons

What went wrong while we made our own animated shorts, how it was noticed, and how to avoid it. Grouped by the kind of problem, so you can look yours up.

[START_HERE](../START_HERE.md) has the rules for each step and wins if this page disagrees. The timings come from our own films, at 24 or 30 pictures a second. They're starting points. There are no audience results here.

**Jump to:** [What people say](#what-people-say-and-what-it-usually-means) · [Holding attention](#holding-attention) · [Framing](#framing-and-camera) · [Props and bodies](#props-and-bodies) · [Faces and feelings](#faces-and-feelings) · [Timing and sync](#timing-and-sync) · [Sound](#sound) · [Rendering](#rendering) · [One-shot song films](#one-shot-films-set-to-a-song) · [Working with notes](#working-with-notes) · [Checklist](#review-checklist)

---

## What people say, and what it usually means

| The note | Check first | Smallest useful test |
|---|---|---|
| "It doesn't hold my attention" | Does anybody do something *to* anybody? When does the hero's own trouble start? | Mark every shot in the plan: who does what to whom, and what's new |
| "I don't get why he changed his mind" | Did the face change before we saw the reason? | Carry the old expression across the cut. Let the eyes find the thing before the face changes |
| "He moves too fast" | Which thought is missing between two poses? | Hold the last clear pose. Delay the *start* of the next expression, and keep the action after it at its old speed |
| "Something feels awkward after the action" | Is a spare gesture filling the pause? | Remove it. Let the prop land once and the eyes take over |
| "It sounds flat" | Which sound lost its character? What disappears between words? | Match the two whole cuts in loudness. Then compare one contact, its tail, and what's under it |
| "Better music, but worse effects" | Which layer was actually approved? | Keep that exact music. Change one family of effects against the same picture |
| "There's static" | Your own background sound | Mute everything except the voice |
| "It feels rushed" | How many things happen in that second? | Take one out. Don't stretch the rest |
| "It's confusing" | Is the person doing the verb the one in the picture? Was it ever said aloud? | Play it muted, then with your eyes shut |
| "The voices sound robotic" | Were any lines stretched, or made with different settings? | Use the raw recording at one setting |
| "It's too bright, too glossy" | The glow and the whites you added at the end | Halve the glow, hold the whites at 92% |
| "It doesn't have a good message" | What would somebody take home? | If there's no answer, no polish will save it. Write another story |

---

## Holding attention

Our first big film looked good, was easy to follow, and still didn't hold people. We compared it with the hits before changing anything, then rebuilt it.

| | First version | Approved version | The hits |
|---|---|---|---|
| Somebody does something to somebody | 0% of shots | **25%** | 22 to 49% (one: 6%) |
| One person alone, facing us | 67% | **23%** | 26 to 41% |
| Looking up or down | 7% | **32%** | 18 to 51% |
| Different lights | 1 | **7** | 5 to 7 |
| Longest wait for something new | about 13 s | **3 s** | |
| The hero's own trouble starts | never really | **14 s** | 6 to 22 s |
| We know what they want | 42 s | **30 s** | |
| Bad news waits for an answer | 31 s | **6 s** | 2 to 12 s |
| Steady hiss against the talking | -27 dB | **-36 dB** | |
| Words a minute | 180 | 167 | 129 to 254 |

**What did not make the difference:** speed, shot length (1.8 s before, 1.7 after), how good it looked, or how clear it was. Those were already fine. (Small differences mean nothing: not every column was counted by the same eyes.)

| What went wrong | How it was noticed | How to avoid it |
|---|---|---|
| Nobody did anything to anybody, the hero came late, the big moment was shown at 3 seconds, one light throughout | "It's not holding me." Then fresh viewers put it last beside the hits | Plan it on paper first. `plan_check.py` in [checks](../checks/README.md) finds all four before you render |
| One sad fact sat there for 31 seconds and came back three times | The director felt the film sink | Answer bad news within about 5 seconds, 12 at most. A miss is never just nothing: something odd comes out of it |
| It ended on two looks and a whisper | "The ending might need work" | End on somebody doing something, and cut while it happens |
| A small joke was lost while something else was being fixed | It was missed | Compare every new version with the last one, start to finish |
| The joke came 4 seconds and two shots after its cause | Nobody would have joined them up | Within about a second and a half, while the cause is still in the air |
| Nothing new for three seconds after the biggest moment | A small moving rough | After the peak, keep things arriving |
| It was 3 minutes 14 and felt long | The director | Two minutes, two and a half at most. Time the words with voices first |
| A countdown came from nowhere | "It comes all of a sudden" | Show the clock, say what happens at zero, count from ten |
| The danger and the person in danger were never in one picture | The director | At least one shot with both |

**Ideas worth copying:** start in the middle of an action, and don't let it land yet. Show a rule by its silliest case. Show somebody's plan as a daydream with a soft white edge, so it can't be mistaken for real. Everybody looks one way and one person turns round. Show the thing nobody touched, clean and still.

---

## Framing and camera

| What went wrong | How it was noticed | How to avoid it |
|---|---|---|
| A two-person shot was used for a line about one of them | The director | Whoever the line is about gets the picture, alone and whole |
| The one who did the thing was half out of the frame | The director | They go in the middle, and the other person a step behind |
| Two whole people didn't fit side by side | A small sheet of pictures | About 3.3 body heights away. Put a third person behind and between |
| Everybody in the picture, and all too small for a phone | Phone-size check | Bring people closer *together* before you pull the camera back |
| The camera, pulled back, was inside a wall or a neighbour's house | A blocked picture | Check where the camera is standing in every wide shot |
| Skipping everything near the camera also cut off the ground | The bottom of the picture was missing | To look into a house from the side, take the wall away |
| The camera swung through a wall | Smooth curves overshoot between points | One camera path that never overshoots |
| Something huge looked small | A still camera for five seconds | Circle it, tilt, and move in on the beat. Keep something beside it to compare with |
| Two people at a window: we only saw the back of a head | A sheet | Put them side by side |
| A big payoff was hidden behind somebody | A sheet | Before a payoff, move the camera until the view is clear |
| A white ramp couldn't be seen on snow | A small test sheet | Never put a prop on its own colour. Wooden planks and lit poles showed at once |
| The picture showed the wrong person doing it | "Wait, who caught it?" | For each line, put a finger on whoever does the verb |
| The camera was inside a hat, a tree or a crowd | Full-size pictures, in rows | `rows.py`, six pictures of every shot |
| A spear or a pole stood across the face that mattered | Full-size pictures | Clear a whole lane between the camera and the face |
| A shape was mistaken for something else: a door for eyes, a bowl for a ball | Two people who had never seen the story | Test pictures only, with no sound, on somebody new. Start wide enough to say what it is |

---

## Props and bodies

| What went wrong | How it was noticed | How to avoid it |
|---|---|---|
| **A prop jumped from one hand to the other at a cut.** Two copies, swapped | The director | One object the whole way. Both hands are on it for a moment |
| **Somebody held a prop that belonged to the next idea.** It was left switched on | It spoiled the shot | Every shot says which props it shows. What somebody puts on stays on |
| **Two people's shoulders passed through each other** | The director | Leave about 0.6 of a body height between them and turn each a little towards the other. Let a script list every shot where bodies overlap: ours is described in the [starter](../starter/README.md) |
| **Hair or a plait sank into a coat** when somebody leaned | Looking picture by picture | Look at hair, scarves and sleeves in every lean |
| Hands went through a window | The director | Check every hand from the side: does it pass the glass? Press it flat *on* the pane and let it stay put while the body sways |
| **One pair of mittens at a window looked like two** | The director. Mist covered the thumbs but not the hands, and no arms showed | Mist covers all of a thing or none of it. Always show the arm that owns a hand |
| Drawings on a page, built from tubes and circles, looked poor | The director | Paint anything that fills a third of the picture |
| A stream of tea missed the cup | Stepping through frames | Check source, path, landing and release on the first, middle and last frame. Turn the pot round its spout while pouring and round its body while carrying. Stop the stream when the pot is upright |
| A cup was snatched up and came back too slowly | Watching the *next* two seconds, after fixing the pour | If somebody is waiting, they can stop handling things. Last drop, then the pot lands, then the hand lets go |
| Something crossed a face for a few frames | Both ends of the move looked fine | Step through fast moves, not only the poses |
| A scarf whipped over a face on a quick pop-up | A sheet | Start the move less low, or make the scarf heavier and slower |
| A raised arm crossed the face | A close shot | Raise it to the side and out |
| Somebody stood in the way after letting go of a thing | A small rough | Get them out of the camera's way in half a second |
| Something picked up by a rolling ball: nobody saw it | Watching at normal speed | Make it big, on the camera's side, and let it swell for a moment as it sticks |
| Bits thrown in one shot lay about in the next | A sheet | Keep each shot's flying bits in that shot |
| Lumps round a giant hung in front of his face | Real-world gravity looks slow at that size | Big things need fewer, faster lumps |
| Fur on a hat looked like straw | A still | Woolly knobs read as fleece. Real fur only on creatures |
| A raised hand, seen from its edge, looked like a rude sign | A small sheet | Turn the palm to us, fingers spread |
| People walked beside their own footprints | The director | Put the feet on the prints, one step for each |
| A dog looked worse than the people | The director | Whoever the story turns on gets the hero's care |
| A thrown ball floated across the street | "It looks slow" | About a second, and faster as it falls |
| A thing that bounced off left the picture at once | Nobody saw what it hit | It stays at least a third of a second where it hit |
| Somebody sitting showed the camera a black sole | A small sheet | Bend the knees, or let the clothes hang over |
| Something worn slid off the body | A turn | It must follow the chest, not a fixed point |

**When a cut divides a movement,** start the next shot from the exact last pose. Check grip, tilt, how full it is and which way it's going on both sides.

---

## Faces and feelings

- **Start with the decision.** Finish this sentence before choosing an angle: *they see ___, they change their mind about ___, and we know because they ___.* If you can't see the answer, stage one before you polish the light.
- **A longer pause didn't fix a rushed smile.** We added 12 frames, then 14 more, and it still felt quick, because the smile started the instant the surprise ended. What fixed it: 12 frames with a level mouth and eye contact *before* the smile, then the corners rising over about 10 frames. "More pause" can mean before they recognise something, inside the expression, or between seeing and speaking. Mark the three separately.
- **Order:** evidence, eyes, face, action, words.
- **Play it at normal speed.** Stepping through finds the problem; only motion tells you if it works. Ask "what did they notice?" before you say what you meant.
- **Cold is a colour and a mouth first.** Ice and shivering alone were missed twice. A blue face, a red nose and chattering teeth worked.
- **Then let the cold arrive slowly.** Half blue within a second, at 7.5 shakes a second, felt rushed. We let the colour climb over four seconds and shook her four times a second, in short fits, never faster towards the end.
- **A shiver faster than six shakes a second smears the face.** Hold still for two pictures, then jump: every picture stays sharp.
- **Never put breath, falling bits or drips in front of the face that tells the story.** Breath goes below the nose. Drips on cheeks look like tears.
- **Peaceful shut eyes need both lids and a thin curved line.** Fully covered they look missing. The top lid alone looks cross.
- **Eyebrows:** know which way each control tilts them. One sign is worried, the other is cross.
- **Repeat a habit and change its outcome.** Somebody who always straightens things sees one crooked thing they love, reaches, and leaves it. No words needed. Bring back the sound of the habit and leave out the last tap.
- **Show a failed try early.** Use the same direction and a landmark for the later one, so the difference is easy to see.

---

## Timing and sync

- **Move everything from one clock.** One file holds every shot's start and end and every line's time. Never type a time anywhere else.
- **Work in whole frames.** Turn each frame boundary into sound samples with `round(frame × sample_rate / fps)`. At 44.1 kHz and 24 pictures a second a frame is 1,837.5 samples, so rounding every frame *separately* drifts.
- **To add a pause:** find a gap clear of voice and music, let the tails die away, and move later words, captions, mouths, effects and cuts together.
- **Captions are a moving object in front.** Look at the first frame, the longest word and the next cut. Move a caption that covers eyes, hands or a clue.
- **Loops:** end on the same pose, place and camera as the start, and let falling bits fall fast.
- **Leave room for the end title when you plan the last shot.** Check it doesn't cover the payoff. Leave out other platforms' end cards when you measure somebody else's ending.

---

## Sound

| What went wrong | How it was noticed | How to avoid it |
|---|---|---|
| Static through the whole film | The director. It was our own wind sound | No constant background sound |
| The real voice sounded worse than in an earlier film | The director. We'd slowed it by 14 to 18% | 8% at most ([Voices](VOICES.md)) |
| The music pumped, had no beat, and was about 20 little pieces | A better version by somebody else | One beat for the whole film, fitted round the voice ([Sound](SOUND.md#fit-it-round-the-voice)) |
| A word was misheard in every take | Turning takes back into text | Change the word |
| The same splat twice, a second apart | The director | Every big hit its own sound |
| The music fell off a cliff after the climax | Measured, then heard | Steps of 5 dB or less |
| A cheer sounded bored | Pitch and loudness, word by word | The stress goes on the word that matters. Real voices, loud, not stretched |
| A line was clear alone and lost in the mix | Speech-to-text on the finished mix | `hear.py` before you send it |
| Bells sounded wrong over a song | Listening | Use only notes from the song's key |
| Seven seconds were far too quiet for a phone, though the film's average was fine | Loudness measured every 3 seconds | Look at the whole line, not one number ([Sound](SOUND.md#6-the-final-mix)) |
| Effects would have been buried under a song added in the app | Measuring the effects and the song separately | Set an effects-only file by its distance under the song ([Sound](SOUND.md#6-the-final-mix)) |

---

## Rendering

- **Look at a small sheet of 15 to 20 pictures before anything bigger.** About a minute, and it shows nearly every framing mistake.
- **Then a moving rough with stand-in voices.** Show the words and the first 30 to 40 seconds together, and stop until there's an answer.
- **Render only what changed.** One round of notes needed 60 new pictures out of 3,010.
- **Join old and new pictures where the movement is the same,** then look at the pictures on both sides of every join. Another round needed 588 out of 1,826, in five pieces.
- **Always render into a new folder.** Old pictures left in a folder end up in the film.
- **Tell ffmpeg the picture speed when you join.** A list file is read at 25 a second unless you say otherwise. Ours showed every sixth picture twice and dropped the next, so movement jerked. Use `-framerate 30 -i %04d.jpg`, or `-fps_mode passthrough`, then count doubled pictures in the finished file.
- **Count the pictures before joining them.** In our scripts a range `a-b` leaves out b, and two pictures went missing at the joins.
- **At most two Blenders at once.** For fur, one: a furry creature took about 4 GB of a 6 GB card.
- **12 samples looked like 24 in half the time.** Compare at full size before you believe it.
- **Look for pictures that jumped** (`jumps.py`) and pictures cut short because the disk filled up (`damaged.py`).
- **A film is 2 to 3 GB of full-size pictures.** Look at the free space before you start, not after it stops.
- **Never change a shell script while it runs.** It reads itself as it goes, and does something you didn't write.
- **Fast light and dark changes can make people ill.** A sky of ours went from day to night 29 times a second. `flashes.py` now checks every film.
- **Check the file you send,** not the one you worked on: length, picture count, sound at both ends, last frame, black or stuck pictures.

---

## One-shot films set to a song

No cuts, no speech, no words on screen. From two finished films. See also [One shot, one song](../analyses/17_ONE_SHOT_SONG.md).

- **Set the big moments to the music first, then join them up.** Write every key pose as a beat number.
- **Look at where the next line of the song starts** before you choose where to stop.
- **Give the background something to do on the beat.** A ride was dull until things lit up one by one.
- **Nearly stop before the biggest moment.**
- **A big change of place needs a cause you can see.** Everybody was suddenly in the air, and it felt off. A ramp seen from the side, a launch, and a burst that fills the picture made sense of it.
- **A plain stretch needs company, not a new idea.** For two dull seconds of rolling we added four small characters leaping alongside, one landing every half beat.
- **To make a film longer, find the question it never asked.** The new part should answer the first part, not add to it.
- **When a lot is flying about, the camera needs to be twice as far back as you think.**
- **Fast spinning hides the joke.** Turning at 62% of the true speed let people see who was on it.
- **A burst with too much powder hides itself.** Half the powder, half the time.
- **Growing only reads if something stays to compare with.** Keep the last place in the picture for a moment. It can be easier to shrink the world than to grow the hero: light, lens and acting stay the same.
- **The quiet picture is the one people keep.** After six huge jumps, the best shot was somebody very small. Build the biggest thing first, then go tiny.
- **Give each place one strong colour.** You know at once you've moved.
- **A famous song may not be free to use,** above all to promote a business. Check each platform's rule, and keep a copy with only your own effects. On YouTube, [a Short over one minute with an active copyright claim is blocked](https://support.google.com/youtube/answer/15424877) (read December 2026), so stay under 60 seconds there.

---

## Working with notes

1. **Find out why before changing anything.** "Something feels off" isn't a brief. Measure yours beside films that work, and let fresh viewers compare them without knowing which is yours.
2. **Say the plan in one page, with one test scene of about 15 seconds.** Wait for a yes.
3. **Rebuild with stand-in voices, from one clock.**
4. **Send it, get a short list, fix exactly that, send it again.** Our best film took four versions in about 13 hours. The second answered 3 notes, the third 5, the fourth 1.
5. **Then look for the same mistake in the rest of the film.**
6. **Protect what's liked.** Keep the approved file playable, and write down what must not change. A picture fix can copy the sound; a sound fix can copy the picture.
7. **Keep every version's code.**
8. **If the new one is harder to follow, stop,** even if every check passes. Eyes beat numbers.
9. **When you learn something, change the old rule** instead of adding a second one. Five of our films came out worse because the rules were spread over ten files. If a program can check it, make it.

**Still weaker than the hits,** even in our best film: camera movement (1.5 against about 3), the liveliest part (3.5 against about 7), how soon we hear what the hero wants, and too many cuts exactly where a line starts (70% against 25 to 55%).

---

## Review checklist

Copy this into each new film's folder.

```markdown
# Film / version / date
- Last version, and what's already approved:
- What the viewer should understand, and when:
- What they might misunderstand:
- The change asked for, and the first frame it touches:
- Order (frames): evidence > eyes > face > action > line
- Sound that leads / stops / is left in the gap:
- For a series: the last promise / who knows / what carries over / first action of the next part:
- What changed after watching at normal speed:

## Before sharing
- [ ] The opening question and the payoff make sense to a stranger.
- [ ] Muted, at phone width, the cause comes before the reaction.
- [ ] Contacts, grips, letting go and fast crossings survive stepping frame by frame.
- [ ] At normal speed, the expression and the punchline are two separate beats.
- [ ] Captions clear faces, props and cuts.
- [ ] Eyes closed, every word is clear and the important sounds are different from each other.
- [ ] Compared with the last version at the same loudness, then watched whole.
- [ ] Sync, length, last frame and the end of the sound.
- [ ] For a series: does the opening work without the part before?
- [ ] Saved: a preview, the full file, the sources, the decision and what's still uncertain.
```
