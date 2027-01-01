# Sound: music, effects and the mix

How to make the sound for a short story video. **Read section 1 before you start;** the rest is there when you need it.

[START_HERE](../START_HERE.md) has the rules for each step and wins if this page disagrees. Choosing, recording and directing voices is in [Voices](VOICES.md). What was measured in the studied videos is in [Sound in the hits](../analyses/18_SOUND_IN_THE_HITS.md).

You need any music program that can write notes and export a file, some effects ([audio kit](../audio_kit/README.md) makes simple ones from code), and FFmpeg to measure loudness.

## 1. One page

1. **The voice is the loudest thing.** Everything else is built round it. Music with nobody talking on top sits about 13 to 20 dB under the voice.
2. **One steady beat from start to end,** with a warm bass and light drums under a few plucked notes. About 112 beats a minute worked for us.
3. **Change how much is playing, not the speed or the tune.** Drums out for a soft or sad line, fuller for a plan or a chase, one chord at a time after a failure. A few long stretches of 5 to 15 s, not a new piece for every scene.
4. **Take the music away before the biggest line.** About half a second (0.3 to 0.7) of near silence, or stop the music dead on a word and leave it off for a few seconds. At most three or four times in a film. **Bring it back on a word.**
5. **16 to 25 clear effects a minute.** More is patter; fewer feels empty. Every effect belongs to something we can see, and everything that touches something makes a sound.
6. **Put an effect just after its word, or in the gap.** Never on the word. The biggest ones go where nobody is talking.
7. **A big hit is 5 to 10 dB louder than the talking for a moment.** It has a click at the front, a low thump under it and a tail of 0.4 to 1.8 s. A small one is 0.12 to 0.3 s and has no low end.
8. **The same thing makes the same sound every time.** A sound that comes back is a joke or a clue the viewer can hear.
9. **A missing sound counts as a sound.** If three things went splat and the fourth goes nowhere, leave the hole.
10. **No singing and no words in the music.** They fight the voice.
11. **No wind, air or room noise under the whole film.** People hear it as static. Short winds only, with everything above 1.1 kHz cut. Steady hiss (2.5 to 12 kHz) should sit 34 dB or more under the talking: `film_check.py` in [checks](../checks/README.md) measures it.
12. **Never squash or slow the voice much.** Only effects go through the soft clipping.
13. **Cut the music off at the end,** on the last big action. Don't wind it down.
14. **A falling thing whistles down, then plops,** quietly enough that the word on top of it is still heard.
15. **Aim for about -14 LUFS, peaks under -1 dB.** LUFS is loudness as the ear hears it.

---

## 2. The music

### The order to work in
This order took a soundtrack of ours from "the rest is good" to liked, in three rounds.

1. **List the big moments and the stops, with their times,** in one file that the music and the effects both read.
2. **Write one tune shaped like what the story does.** Something thrown goes up. A walk walks.
3. **Do the first five seconds as a job of their own.**
4. **For every hit, write down how big it is, how far away, and whether we're waiting for it.** Then choose the sound.
5. **Measure, then listen.**
6. **Somebody has notes? Change only what they name.** Keep the rest exactly as it was.

### The first five seconds
- **Bang on the first picture, then step back,** so there's somewhere to build to.
- **Bass from the start.** In two hits and our best-liked film the first three seconds have as much bass (30 to 120 Hz) as the rest or more, with 6 to 13 thumps in six seconds. [`opening.py`](../checks/README.md) counts them.
- **A tiny hole before the first big hit,** a tenth of a second, and the hit 15 to 20 dB above that hole.

### Energy without more notes
- **Energy is a steady beat and deep bass,** not many quick notes. A busy climax sounds rushed.
- **Let one tune play for most of the film.** When we swapped ideas at every scene, it stopped feeling like one film. Follow the pictures with *how much* is playing.
- **Each scene can still have its own kind of music** (plucked, marching, held strings) if the beat and the speed stay.
- **The speed of the music fits the speed of the voice.**
- **After a peak, walk away.** Steps of 5 dB or less. A cliff sounds like a mistake.
- **After a line that shows something new,** leave a third to two thirds of a second before the next one, with the music alone.
- **A count can have its own speed.** A countdown on the film's beat was too quick to follow.
- **Joining two styles?** Same speed, same notes, and one sound that never stops across the join.
- **A dark scene can hold one low note** under the talking for a minute.
- **Save the deepest bass** for a few hits.

### Fit it round the voice
Speech lives mostly between 400 Hz and 3.5 kHz. **Go under and over the voice, never through it.** This is the change that helped our best film most. The better version of the music had:

| | The weaker version | The better version |
|---|---|---|
| **Beat** | About 20 little pieces, each at its own speed, no drums, no bass | One piece at one speed, with bass and light drums, cut into a few long stretches |
| **Space** | Nearly all in the middle, where the voice is | 13 dB more bass, 8 dB more sparkle at the top, 1 dB *less* from 1 to 4.2 kHz |
| **Ducking** (turning music down under talking) | 7.5 dB at every word, so it pumped | 2.9 dB, held across the small gaps |
| **Stops** | 15 silences of a quarter second or more, many between ordinary lines | 10, and the long ones are the three big moments |
| **Tune** | Good, but buried among other ideas | One small tune, saved for the six moments it's about |
| **On a phone** | Balanced as a whole | The part over 255 Hz lifted, the deep part trimmed, the harsh top softened |

On a phone the two were equally loud under the words (about 15 dB below the voice). The better one wasn't louder. It had a beat, it was fuller, and it stayed put.

**Settings to start from:** down 3 dB while somebody talks, quick to go down (about 0.05 s), held over gaps of about 0.12 s, slow to come up (about 0.25 s). Plus a dip of 3 to 4 dB from about 1 to 4.2 kHz, only in the middle of the stereo, only while somebody talks. Set the level by what a phone plays (over 280 Hz): about 15 dB under the voice.

### Instruments

| Safe under talking | Clashes with talking |
|---|---|
| **Plucked strings** (gone in under 0.1 s) | Strummed or distorted electric guitar (a wall from 500 Hz to 2.5 kHz) |
| **Celesta, glockenspiel, music box, sleigh bells** (2.5 to 8 kHz sparkle) | Busy snare or loud hi-hats (they fight "s", "t" and "k") |
| **Marimba, xylophone, kalimba** | Brass tunes. Save brass for hits with no words |
| **Soft felt piano,** few notes | Bright lead synths, or voices of any kind |
| **Plucked bass, a soft low pad** (55 to 160 Hz) | Thick string chords in the middle, unless dipped at 1 to 3.5 kHz |

### Let the story decide
- **Stop for the big thing, come back on a word.** In our best film no music plays under the opening action, only effects. The beat returns on the punchline.
- **After a failure, one chord at a time with air between.** The energy has gone out.
- **For a quiet, tender line, drop the beat** and leave soft strings.
- **Don't chase the cuts.** In the better version, strong notes land on 7% of the cuts, about what chance gives. The music follows the story, not the edit.
- **Work on the opening more than anywhere else.** That's where people decide to stay.
- **Move music only at quiet places,** so no phrase is chopped. If two pieces are in different keys, listen to every change-over.

### Ideas to try, not rules
These come from estimates on finished mixes, which are weak evidence. Change the instruments first and compare.
- **From a playful minor to a warm major** at the truth, about three quarters of the way through.
- **Stay in one gentle minor key** for a bittersweet end, so there's longing under the happy words.
- **Up one semitone** for the last 15 to 20 seconds of an action story.
- **Narrow, then wide.** Keep the first act narrow (30 to 40% of the stereo width) and open it up when the good thing happens. V4 (a story about a mood cloud) does this. Check it still works in mono.
- **Rest the ear before a big hit:** take everything under 150 Hz out of the quiet stretch before it.

### Writing to picture
1. **Write the hardest change first,** with no echo on it. If the turn doesn't work dry, no polish saves it.
2. **Keep one line you could hum going across the change.**
3. **Don't put a new note on every picture event.** Pick the few that matter and let the rest be effects.
4. **One shared room (echo) at the end,** not a different one on each part.
5. **Compare two versions at the same loudness,** or the louder one always seems better.
6. **Keep every version,** with its settings beside it. Never write over one.

---

## 3. The effects

### Build an effect from layers
- **The click,** exactly on the picture. **The body,** which says what it's made of and how heavy it is. **The tail,** which says where we are.
- **Design past the hit.** A crash has an approach, a break, flying pieces and a softer landing. A knock has a hollow panel behind the sharp contact. The loudest contact goes on the visible landing.
- **No two big hits near each other are the same sound.** The same splat twice sounds like a copy. Change the size, the wetness, the distance.
- **Size is weight under 200 Hz plus a longer tail,** not just more volume.
- **After the hit, what's still moving?** A flying piece, a ringing pot and a settled chair should end differently. Save a sharp cut-off for something that really stops.
- **Every thump needs something above 280 Hz,** or a phone won't play it at all.
- **Tell things apart by material before loudness.** If two objects both sound like clicks, change what's vibrating, the pitch or the tail. A watch is small, bright metal; a room clock is a lower wooden case.

### Which sounds

| Kind | Examples | Level against the voice |
|---|---|---|
| **A big hit with nobody talking** | slam, crash, burst | +5 to +10 dB, for a moment |
| **The sound of your rule** | a chime for up, a droop for down | -5 to -8 dB, clear and above 1.5 kHz |
| **Hands and props** | a pat, a clink, a page, a switch | -8 to -18 dB, tucked into gaps |
| **Whips and wipes** | a soft rounded swish, about 0.13 s, 280 Hz to 1.8 kHz | -14 to -18 dB |
| **Music** | | -13 to -20 dB |

- **Give your story's rule its own sound.** V3 (your age floats over your head) teaches the ear a bright rising chime for older and a bubbly drop for younger. Then a sound alone can tell the joke.
- **For a repeated action, keep one thing and change one.** The same cup keeps its ring while the pouring rises in pitch. For a repeated joke, hold back the expected second sound.
- **A funny literal sound can carry a joke:** a tiny robot whir on the word "bot", quietly.
- **Never read a sound word flat.** Let the real effect play, alone, instead of a narrator saying "kaboom".
- **Never stack two small effects at the same instant,** and keep them off the "t", "k", "p" and "s" of a word that matters.
- **With fuller music, lift the effects that tell the story by 3 to 6 dB,** or leave a hole for them. When our music got fuller, one splat fell from 26 to 11 dB above it, and nobody had touched the splat.
- **A loud sound in silence sounds far louder.** One drop falling in silence had to come down by 9 dB.

**About counting effects.** An older count found 50 to 72 "hits" a minute in the first eight videos. That program also counts consonants and drum beats. Counted more carefully in later hits, clear effects run at 9 to 25 a minute.

---

## 4. Quiet

**A pause needs a reason the viewer can feel.** Decide what they're waiting for: an answer, something they've noticed, something they can't quite hear, something familiar. Then decide what stops, what carries on through the gap, and what answers it.

- **Before the line that turns the story: about half a second of nearly nothing, once or twice in a film.** It works because the scene before was full. One-off hits mostly don't pause there at all ([Analysis 20](../analyses/20_PACE_AND_FEELING.md)).
- **Withhold the reply.** Somebody asks, and nobody answers yet.
- **Keep one tiny sound alive** in a long stop: a watch, a crackle, a crumb falling.
- **Leave one small world sound at a quiet ending,** after the music has gone.
- **Let an earlier sound come back with a new meaning.** Two Elevators (two friends with a secret knock) uses the *rhythm* of the knock as a name. At the end we know who it is from the sound alone. V7 (one phone call to your past) plays a warning buried in static, then the same whisper clean, and the ear solves the twist before the narrator does.
- **Hear it first.** Start the next sound 0.2 to 0.45 s before we see what makes it.

---

## 5. The voice in the mix

- **Listen to the finished mix with a speech program,** not only the voice alone: `hear.py` in [checks](../checks/README.md) puts what it heard beside the script.
- **A big crowd shout** needs two leaders exactly together, six times louder than the crowd, and the crowd loud and happy behind them. Let the other effects step back 10 dB under it. Never stretch crowd words: they turn into robots.
- **The storyteller is dry and in the middle.** No echo. Cut everything under about 85 Hz.
- **The world is wet.** Quoted lines and effects carry the room: a phone, a radio, a tunnel, a closed door. So nobody confuses the storyteller with a character, even with no moving mouths. Filter settings are in [Voices](VOICES.md#phone-radio-and-other-filters).
- **Quoted lines** sit level with the storyteller or up to 2 dB under.
- **Start at once.** Seven of the first eight videos have speech and sound within 0.05 s of the first picture.

---

## 6. The final mix

- **About -14 LUFS** for the whole film, peaks under -1 dB. A small difference between loud and quiet parts (2 to 3 LU) keeps whispers audible on a phone outdoors.
- **Fix a flat mix where it's flat.** Two of our mixes both measured -14.3 LUFS, yet in one the room under a quiet scene had dropped by 5.8 dB and a skid had lost its treble. A change to the whole mix would have hurt every word and instrument. Fix the one layer.
- **Don't encode the sound twice.** A second AAC pass pushed our phone copy's peaks from -1.8 to -0.7 dB.
- **A master chain to start from:** `loudnorm=I=-14:TP=-1:LRA=3` in FFmpeg, once, at the very end.
- **Songs have their own rules.** A song's cymbals set off the hiss check, and any bells you add must be notes from the song's key. See [One shot, one song](../analyses/17_ONE_SHOT_SONG.md).
- **Measure every three seconds, not only the whole film.** One of ours averaged -14.1 LUFS, but the song dropped by about 13 dB for seven seconds. We lifted that part by 6 dB, with slow ramps on both sides, so it stayed softer without vanishing.
- **A film carried by a song can be louder.** One reference measured -5.6 LUFS and was squashed flat. We stopped at about -11, where the limiter seldom held anything back by more than 3 dB. That's our choice, not a rule.
- **If the song is added in the app, set the effects by their distance under it.** In our mix they sat 3 dB under the song. The effects-only file, made to a level of its own, would have sat 10 dB under. Measure both, and match the gap.

## 7. Checks before it goes out

- [ ] **First frame.** Does sound start at once, with no breath before the first word?
- [ ] **Eyes closed.** Can you tell when the rule changes, when the story turns, and who said each quote?
- [ ] **Phone speaker at 30% volume.** Is every word clear? Can you hear every thump?
- [ ] **Mono.** Has anything disappeared?
- [ ] **The softest word after the loudest bang.** Still clear?
- [ ] **Quiet parts.** Any hiss or steady noise?
- [ ] **Two versions at the same loudness,** with a second of lead-in and the whole tail.
- [ ] **The last second.** Does the music stop with the last big action?

## Limits

- The studied videos were measured from finished mixes. No program separated the voice from the music, so levels are close, not exact.
- The "better version" numbers come from **one** film that people liked. Move them if a better one comes along.
- A measurement can't tell you whether music is good. Somebody has to listen.
