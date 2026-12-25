# Start here: making a video

**Read this page first, whatever the video.** It takes you from an idea to a finished film, one step at a time, and each step has the rules you need for it. If another guide disagrees, this page wins.

**To start a new film:** `bash starter/new.sh my_film` makes a copy of [the starter](starter/README.md), a tiny film with every step laid out, from words to finished video.

"The model film" below is a 78-second story of ours that was approved after several versions. Its first version looked good, was easy to follow, and still didn't hold them. "The hits" are [eleven successful story shorts](analyses/README.md) we measured.

## The seven that matter most

These are what fixed the model film.

1. **People do things to each other,** in the same picture. (S6)
2. **The storyteller has trouble by 15 seconds,** and we know what they want by 25. (S3)
3. **Something new happens every 4 seconds,** and bad news is answered fast. (S7, S8)
4. **Change the light, the height and the shape** of the shots. (P5, P6)
5. **Whoever the line is about gets the picture,** whole and in the middle. (P2)
6. **A funny touch comes straight after its cause.** (P9)
7. **End on somebody doing something, and cut while it happens.** (S11)

---

**Is it under 40 seconds?** Then S1, S2, S5 to S9, P1 to P4, P7 to P9 and all of steps 4 to 8 still apply. Leave out S3's and S4's times, S10, S12 and P5: one light is fine, and somebody wanting or losing something in the first 5 seconds is enough. `plan_check.py` knows this.

## Step 1. The story and the words

**S1. Say the rule, the cause and what somebody wants, out loud, in plain words, the first time it matters.** The story makes sense with your eyes shut. Only cut an explanation if it's the *second* telling. Say who somebody is before they speak.

**S2. No important fact rests on an object nobody mentions.** (In a film of ours that failed: 21% of shots. The hits: 2 to 5%.) A hidden clue is a welcome bonus, as long as the words tell everyone else later.

**S3. The storyteller's own trouble starts by 15 seconds, and we know what they want by about 25** (30 in the model film, no later). It happens to them or is their fault. Say what they lose if they fail.

**S4. Raise what's being done to somebody, not only a number.** By 30 seconds the hero, or somebody they love, has been wronged in a way you can picture: she has to eat standing up, he carries everybody's cups.

**S5. Join lines with "so" and "because".** If two lines could swap places, there's no cause between them. A longer line, then a very short one for the hit.

**S6. People do things to each other.** In at least 25% of shots we see somebody do something *to* somebody (hand, grab, poke, pin, laugh in their face). 35% is better. The hits: 22 to 49%. The model film's first version had none; the final one has 25%. One person alone, facing us, being shown: 28% of shots at most, and never more than three in a row.

**S7. Something new happens at least every 4 seconds,** above all just before the climax. "She looks sad" is nothing new.

**S8. Bad news gets an answer fast:** within about 5 seconds, 12 at most, something strange, hopeful, funny or active follows. Say a sad fact once. If somebody is hurt again, it's a *new* wrong. It counts as bad news if somebody we like is sad or loses something, jokes included. A miss is never just nothing: something odd comes out of it (a crack that only one person hears).

**S9. Don't spend the climax in the opening, or say the answer early.** If the first seconds show the big moment, stop before it lands. Don't use the twist's words before the twist.

**S10. A number rule is shown on one object, from one spot, three times.** A ladder fails once, then stops before the next rung.

**S11. The end is an event, not a look.** In the last 5 seconds somebody does something big to somebody else. The last words are short: a threat, a question or a decision. The last picture is very close: push in on whoever it's done to, and let the other person slide out of the frame in the last second. Show that there is a secret and keep the answer. ([Analysis 16](analyses/16_LAST_FIVE_SECONDS.md))

**S12. Come back to something from the start with a new meaning.** Write the first line and the last line together. (For example: at the start everybody watches the winner and one boy sees his sister. At the end everybody watches the sister, and he is the only one who sees the winner.)

**S13. At least 125 words for each minute.** Hits: 129 to 254. One big action scene may be wordless. A clue may not.

**S14. Don't stretch it.** One mystery can be one minute.

**Gate 1: words only.** Someone who knows nothing hears only the words and retells the story. If they can't, fix the words. Don't add a prop. Use new readers for every version.

## Step 2. The shot plan, on paper

Fill in one row for each shot in `plan.csv`: the words, the light, the camera, who does what to whom, and what new thing happens. Then:

```
python checks/plan_check.py films/my_film/plan.csv
```

It would have caught our biggest mistake before we rendered anything: the model film's first version gets 10 FIX, the final one none. The columns are explained at the top of the program, and [the starter's plan](starter/plan.csv) is a small one to copy.

**P1. When a thing is named, we can already see it,** or see it within half a second. The words name what the picture shows. Holding something back? Show its cover, and open it within 2 seconds. (Talking scenes may stay on the speaker's face.)

**P2. Whoever the line is about gets the picture.** "But I'm ten now" is the boy alone, not the boy beside his sister again. In a reaction, the one who did the thing is in the middle and whole, and the other person is a step behind.

**P3. One main thing, in the middle,** and no more than two people competing. The background may be busy.

**P4. Whole heads, turned to us,** whenever somebody talks or feels something. Crop a face only on purpose. Backs and side views are fine while somebody is doing something.

**P5. Change the light: four or more different lights in 80 seconds.** Each scene gets its own time of day, and it never changes in the middle of a scene. The model film has seven, counting the daydream.

**P6. Change the height and the shape.** About 30% of shots look up or down by 7 degrees or more. Look down with the bully and up with the hero. Film past a shoulder. Not "one line, one shot, one slow push in" every time: cut inside lines too, and let some shots run over two.

**P7. A new place starts with whole people standing in it, then goes closer.** An object arrives in somebody's hands before it gets a close-up. Compare two things from the same camera spot.

**P8. The camera always drifts, and sometimes really travels:** after something thrown, or from the sky to a face.

**P9. A funny touch comes straight after its cause:** within about a second and a half, while the cause is still on screen or in the air. In our film a lump landed on a boy's hat four seconds after the smash, and nobody would have connected the two. At a second and a half it works.

**Gate 2.** `plan_check.py` has no FIX, and every LOOK has a reason.

## Step 3. A moving rough, with free voices

Make your folder (`bash starter/new.sh my_film`), put in your words, run `voice/run.sh` for the free stand-in voices, and render small pictures. Keep [Writing a scene](starter/WRITING_A_SCENE.md) open while you do it.

- **Look at the small sheet before anything bigger** (`film/go.sh small`, about a minute). It shows nearly every framing mistake.
- **Move everything from one clock** (`film/when.py`). Never type a time anywhere else.
- **Two cold viewers now, not later:** one with captions, one with pictures only. Ask "could you tell what each thing was?" They caught a door that looked like eyes and a bowl that looked like a ball.
- **Send the script and the first 30 to 40 seconds together** to whoever decides, and stop until they answer.

**Gate 3: they say yes.** (Working alone? Leave it a night, then watch it once on a phone.)

## Step 4. People, things and places

The level to match is Half a Sword and Hero: [Look and motion](guides/LOOK_AND_MOTION.md). Start from the [film kit](film_kit/README.md), which is already there.

**M1. A main character wears 12 or more separate things,** one that swings, and one mark that names them from behind. **A boy must read as a boy at phone size:** short messy hair on top only, bare ears and jaw, thick low brows, wide square jacket. A smooth cap of hair reads as a bob.

**M2. Leave room between people:** about 3.8 between two side by side, turned a little towards each other. Run `film/go.sh check`: it lists every shot where bodies sink into each other and says which to move. Hands that are meant to touch are fine.

**M3. A thing in a hand never jumps.** If it changes hands, both gloves are on it for a moment and it is **one object** the whole way (`handover()` in the starter). Check every hand-over picture by picture.

**M4. Every shot says which props it shows.** In our film a man held a microphone one shot too early, because it was left on. What somebody puts on stays on. Whoever was there a moment ago is still there.

**M5. Look at hair, plaits, scarves and sleeves when somebody leans.** They sink into coats and show as broken bits (`hair_in_front()` in the starter).

**M6. A close-up of a page, poster or sign is a close-up of art,** once it fills about a third of the picture. (Further away, simple shapes are fine.) Paint it as a picture, from your own characters. Never tubes and circles.

**M7. Wind up, snap, hold.** The other person reacts. Soft things arrive late. Nobody stands frozen. Every big hit has the [six layers](guides/LOOK_AND_MOTION.md#the-hit).

**M8. Say it big, show it big.** Numbers pop up big, on their word, clear of the face and the captions. When the camera pulls back off something close, do it fast enough that it turns into a thing, not a blob.

## Step 5. Sound

Read [the one-page sound guide](guides/SOUND.md#1-one-page). The ones we got wrong:

**A1. No wind, air or room noise under the whole film.** Ours was heard as static. `film_check.py` measures it.
**A2. A bang goes just after its word, never on it.** If a word is misheard in every take, change the word.
**A3. Everything that touches something makes a sound,** and a big hit is 5 to 10 dB louder than the talking.
**A4. Go quiet for about half a second before the line that turns the story,** and cut the music off at the end. Don't wind it down.
**A5. Music and effects can be made here for nothing** ([audio kit](audio_kit/README.md)). No singing under a storyteller. Using anybody else's music or voice? Check the licence covers your kind of video.
**A6. One steady beat, with bass and light drums, for the whole film.** Change how much plays, not the speed. It stops for the big thing and comes back on a word. `music_check.py` in your film folder measures whether it fits the voice. Why: [the sound guide](guides/SOUND.md#2-the-music).
**A7. With fuller music, lift the effects that tell the story** 3 to 6 dB, or leave a hole for them.

## Step 6. The full render

At most two Blenders at once, about 30 to 40 full-size pictures a minute, 30 pictures a second. Always into a new folder. If somebody asks for one change, `film/shift.py` keeps every finished picture that didn't change: a fix takes minutes, not hours.

## Step 7. Check it

```
python checks/film_check.py FILM.mp4
```

One command: words, stillness, richness, movement, loudness, hiss, black or stuck pictures, numbered sheets of the whole film, and what was heard. Then do the list it prints, with your own eyes and ears.

**Compare with the last version.** If the new one is harder to follow, stop, even if every check passes. Somebody's honest eyes beat every number here.

**Gate 4: show it.** Say plainly what's still weak. Fix exactly what they name, then look for the same mistake in the rest of the film.

## Step 8. The real voices, once, last

This step is only for paid voices. The free stand-ins stay until the film *and* the recording are agreed. Then every new line is recorded in **one** go, in small scenes of two to four lines so the telling flows. Check the words by listening back with speech-to-text, and never make a line twice by accident. Put the finished lines in `voice/lines/` and when each word is said in `voice/words.json` (`voice/pick.py` shows the shape). More: [Voices](guides/VOICES.md#5-recording-day-once-last).

- **The film follows the voice, not the other way round.** Slow a voice by 8% at most, speed it up by about 5%. The real voices came out 8% quicker than our stand-ins (0.27 seconds a word), and the film got better for it. Count on rendering about half the shots again, or pace the stand-ins at 0.27.
- **Direct every storyteller line with energy, sad ones too.** One line of 23 was sent back: the one we directed "quieter, sad". Its pitch moved by only 15 Hz, next to 60 to 100 in the lines around it. Measure that before mixing. Sadness comes from the words and the picture.
- **Look for leftover breaths** at the start of a line: 4 of 23 lines had one, then a third of a second of nothing. Cut them.
- **Give back the pauses that matter.** A faster voice took a second out of the hero's own shot; we put half a second of quiet back after "But I'm ten now."
- **End with the next part's name on something from the story,** about 2 seconds, over a picture that keeps moving. Name it after the question people are left with, about the character they worry about. Make it an object from the story, and let the character react to it. Leave room above the face for it when you plan the last shot.
- **Move later lines by whole pictures** (a tiny change to the next gap in `when.py`), and finished shots can be used again.

---

## Copy this into every brief

> Read `START_HERE.md` first and follow its steps in order. It beats every other note. Run `bash starter/new.sh NAME` to begin, and keep `starter/WRITING_A_SCENE.md` open. Keep the words that say the rule, the cause and the want. Report: the `plan_check.py` result, what two cold readers retold, the `film_check.py` result, any rule you broke and why, and which line or picture comes back at the end. Do not render past the first 40 seconds, and record nothing that costs money, until I have said yes.

## Which guide answers what

| I need to know | Go to |
|---|---|
| **A folder to start from**, with every step laid out | [The starter](starter/README.md) |
| **How to write a scene**: poses, faces, camera distances | [Writing a scene](starter/WRITING_A_SCENE.md) |
| Shapes, openings, turns, jokes, wording, endings | [Story](guides/STORY.md), [Analysis 16](analyses/16_LAST_FIVE_SECONDS.md) |
| Why somebody might stay | [Hooks and psychology](guides/HOOKS_AND_PSYCHOLOGY.md) |
| Short jokes, how-tos, product videos: length and shape | [Playbook](guides/PLAYBOOK.md#pick-your-kind-of-video) |
| Series: what carries over, how a part ends | [Series](guides/SERIES.md), [Analysis 10](analyses/10_WANTING_THE_NEXT_PART.md) |
| How good the 3D and the movement must be | [Look and motion](guides/LOOK_AND_MOTION.md), [film kit](film_kit/README.md) |
| Angles, moves, filming a conversation | [Camera](guides/CAMERA.md) |
| When to cut, keeping a long shot alive | [Pacing and cuts](guides/PACING_AND_CUTS.md) |
| Light and colour | [Light](guides/LIGHT.md) |
| Music and effects | [Sound](guides/SOUND.md), [audio kit](audio_kit/README.md) |
| Voices, free and paid | [Voices](guides/VOICES.md) |
| A video set to a song, with no speech and no cuts | [Analysis 17](analyses/17_ONE_SHOT_SONG.md) |
| What went wrong before, and the fix | [Production lessons](guides/PRODUCTION_LESSONS.md) |
| Checking a plan or a film by program | [Checks](checks/README.md) |
| Testing with AI viewers | [Viewer tests](viewer_tests/README.md) |
| The measurements behind this page | [Analyses](analyses/README.md) |

## Where the numbers come from, and their limits

Eleven hit story videos (Squishy, Donut, Boxer, Sword, Wings, Egg, Hero, One Percent, Two Elevators, Half a Sword, Two Holes), and one film of ours that was approved after four versions. They show what those share. They don't prove what gets views. AI viewers find holes and unclear pictures; they can't tell us what will be a hit, and they are never called real people. In one round every AI viewer finished our films, and none of them called those films fully clear.

## Adding a lesson

Put it in the step where somebody would need it, next to the rule it changes, in one or two lines with the example. Change the old rule rather than adding a second one. If a program can check it, add it to `plan_check.py`, `film_check.py` or the starter, because that's the only kind of rule nobody forgets. We once had five films come out worse in one day because the rules were spread over ten files and the brief named none of them.
