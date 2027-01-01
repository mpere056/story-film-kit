# Voices

Choosing a tool, casting, directing, recording once, and making every voice sound like it belongs in the same film.

[START_HERE](../START_HERE.md) has the rules for each step and wins if this page disagrees. Mixing the voice with music and effects is in [Sound](SOUND.md).

## The short version

1. **Free stand-in voices until the film is approved.** Then record every line once, last.
2. **One storyteller carries 85 to 95% of the words.** Other voices step in for short, sharp quotes of 1 to 8 words.
3. **Pick by ear, from your own lines.** Not from the tool's demo.
4. **Direct every storyteller line with energy, sad ones too.** The sadness comes from the words and the picture.
5. **Keep a performance you like.** Clean round it. Don't record it again to fix its speed.
6. **Slow a voice by 8% at most.** Speed it up by about 5%.
7. **Everybody at the same loudness and about the same tone.**
8. **One person, one setting.** The same speed and the same settings from first line to last. Never stretch a line to fill a gap. We did, and one boy sounded like several people and a bit like a robot.

## Before you use anybody's voice

- **Ask permission before sending a person's voice to an outside service.** That means a recording of you, a friend, an actor, anyone, for copying, cleaning up or even turning into text. Say which service and what it's for, and wait for a clear yes.
- Never make a voice that "sounds like" somebody real. Never use a child's voice, or an imitation of one: use a light grown-up voice.
- Check that your plan lets you post what you make, for a business if you are one. Free plans often don't.
- Say "AI-generated" where you post it. The platforms have rules about this, and they change, so read them on the day.
- Keep the receipt and the voice names with the film.
- Keep any service key in a file that git ignores. Never print it.

---

## 1. Tools

**Checked on the tools' own pages on 16 December 2026. Prices, plans and rules will have moved. Read them again before you pay or post.**

| | ElevenLabs | Qwen3-TTS (on your computer) | Google Gemini TTS | Kokoro (on your computer) | CapCut |
|---|---|---|---|---|---|
| **Cost** | Free to try; from $6 a month to post | Nothing | About 1.4 cents a minute, with a free level. Due to double on 1 January 2027 | Nothing | Free ones exist |
| **May a business post it?** | **Paid plan: yes,** even after cancelling. Free plan: **no** | Yes (Apache 2.0) | Nothing in the terms forbids it. They're written for developers | Yes (Apache 2.0) | **Not clear** for voices |
| **Make a voice from a description** | Yes | Yes | Yes | No, 28 ready-made English ones | No |
| **Acting** | Tags in the line, such as [whispers] | A written instruction | A written style, and tags | Only speed | – |
| **Same voice every time** | Yes, it's saved | Yes, by copying the voice it made | Yes, saved for up to a year unused | Yes | – |
| **The catch** | 18 or over. A shared library voice can be withdrawn by its owner | Needs a good graphics card; 6 GB is tight. About 4 GB or more to download | Needs a developer account with billing. 18 or over | Flat on very short lines | – |

- **For the final film we use ElevenLabs:** acting, the same voice every time, and a clear right to post.
- **For stand-ins, a free program on your own computer is enough.** The [starter](../starter/README.md) uses Chatterbox. Its makers had retired it by August 2026, so don't expect updates.
- **Shared library voices have a notice period.** We saw 90 days on one and 730 on another. For a long series, choose one of the tool's own voices, or design your own.
- **How much you need:** four short films came to about 4,200 letters of speech. The $6 plan gave 30,000, so about six takes of everything (worked out, not tried).

Pages: [ElevenLabs prices](https://elevenlabs.io/pricing) and [its rule on posting](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform) · [Google voices](https://aistudio.google.com/docs/speech-generation) · [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) · [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) · [Chatterbox](https://github.com/resemble-ai/chatterbox)

---

## 2. Casting

1. **Write the voice in one line:** "calm, patient, medium-low, never in a hurry". Then pick one or two short lines from your real script, one ordinary and one that matters.
2. **Make three samples** of each character and play them side by side. Let whoever decides pick by ear. If none is right, ask what they should be more like. Our first set was too slow and calm, with long pauses, next to the videos we'd studied.
3. **Check the words.** Turn every take back into text with a speech program and compare. Some takes add words that aren't in the script.
4. **Check nobody sounds like anybody else.** Play the storyteller and each character one after the other. A voice-matching program can help: over about 0.45 was confusing in the one we used.
5. **Play the whole cast in one file** before you settle.
6. **A boy gets a boy's or a young man's voice.** A light grown-up voice that reads as a girl confuses everybody, whatever the picture shows.

**One fixed storyteller across all your stories** is worth having. In the first eight videos, four sound like the same storyteller. That's our impression, not a fact we could check.

### The speed trick
**Speed a voice up and let the pitch rise with it** (in an editing program, turn "Keep pitch" off). It sounds younger, brighter and quicker. About 1.2 to 1.4 times is a useful range to try. Don't do it to make a voice sound like a real child.

This is a casting choice: made once, by ear, and kept for every line that character says. It isn't the same as stretching a finished line to fit a gap, where 8% is the limit.

- About 1.05 to 1.10: a touch brighter. 1.2 to 1.35: clearly younger. 0.95: older and heavier.
- If it's now too quick, slow it back **a little** with the pitch kept (`atempo=0.92` at the lowest).
- **It gets thin when it's sped up a lot.** Give each voice its own tone, and protect its low notes. One brightening setting for everybody made all our voices worse.

In FFmpeg, for a 44.1 kHz file at 1.25 times (44,100 × 1.25 = 55,125; check your file's own rate first):

```
ffmpeg -i line.wav -af "asetrate=55125,aresample=44100,highpass=f=85,acompressor=threshold=-18dB:ratio=3:attack=6:release=80" -ar 44100 line_fast.wav
```

---

## 3. Directing

**ElevenLabs settings that worked:** stability about 0.35 for lively lines, 0.5 only for level ones (0.5 flattens); similarity 0.75 to 0.80; style 0.20 to 0.35 for comedy, 0.05 to 0.15 for tender lines.

- **Record small scenes of two to four lines,** so the telling flows. Long passes flatten after about 20 seconds.
- **Never direct a storyteller line "quiet, sad".** In one of our films, one line of 23 was sent back: that one. Its pitch moved by only 15 Hz, next to 60 to 100 in the lines around it. **Measure that before mixing.**
- **The pitch should move a lot.** In the first eight videos it covers 17 to 23 semitones, and the middle half of it 6 to 9, roughly double a flat computer reading.
- **Check which word is stressed.** Measure the pitch and loudness of each word in a line that matters: the peak must be on the word that carries the meaning. A cheer whose weight falls on the wrong word sounds bored.
- **Listen to every short whisper and shout on its own, through speech-to-text.** A whisper easily turns into another word.
- **Put real pauses in yourself.** A tool's own comma pause is a mechanical 0.2 s. Try 0.4 s for a beat and 0.8 to 1.0 s after a reveal.
- **Stretch one word before a joke** by about 0.15 s.
- **The word that turns the story gets the stress:** "It was never *his* voice."

### Six tunes for a sentence

| Tune | For | How it goes |
|---|---|---|
| **Firm drop** | A rule, an opening | Falls clearly on the last word. If it drifts up like a question, take it again |
| **Hanging** | "Here's the catch…" | Holds mid-high, then a 0.2 s gap |
| **Staircase** | A list of three | Up, up, then a big swoop on the silly one |
| **Flat and small** | The saddest truth, a few words long | Almost no movement, a little quieter. For a very short line in a full scene, never for a whole passage |
| **Too happy** | Just before it all goes wrong | High and bouncing, then a cliff |
| **One spike** | A reversal | Everything level except the word that changes it |

### Four kinds of storyteller

| Kind | Sounds like | Words a minute | For |
|---|---|---|---|
| **Cheeky best friend** | A smile you can hear, stretched words, mock-serious on official ones | 160 to 180 | Comedy, silly rules |
| **Quiet confession** | Close, warm, no hype | 185 to 200, slower at the turns | Stories with a heart |
| **Crisp adventure** | Tight, quick, matching short phrases | 220 to 240 | Heists and chases |
| **Contrast** | Two people with the same words and different warmth | – | A kind person and somebody pretending to be |

### What different voices can do
- **A too-cheerful voice at the wrong moment is frightening.** V8 (something lives in the well) does this with one friendly question.
- **A whisper hides who is speaking.** It has no pitch, so nobody can tell. V7 (one phone call to your past) plays a warning through static, then the same whisper clean, and the ear solves it.
- **A sentence can change speaker halfway,** on a cut.
- **A character's voice can follow the rule.** V3 (your age floats over your head) gives a boy an old man's grumble whenever his number goes up.

---

## 4. One sound for everybody

- **Loudness first.** Our short lines came out up to 4.9 dB apart. That was most of what sounded "thin". After levelling, 0.3 dB.
- **Then tone.** Match each voice separately towards one reference, with its own low notes protected. The average gap between two voices went from 5.4 to 2.9 dB. What's left is the people.
- **Same compressor, same level, same top** (we cut at 13 kHz) for all.
- **Leave headroom.** Make single lines at about -19 LUFS. At -16, short loud words were pushed down by 5 dB. Make the finished film louder in the mix.
- Get the recordings at the highest quality on offer (192k rather than 128k).

### Glitches, and what caused them

| You hear | Cause | Fix |
|---|---|---|
| A click, or a chopped first letter | An automatic silence remover cut straight into the word | Leave room on both sides of every word, and fade every join |
| A smeared, watery voice | Stretched too far. We'd slowed most sentences by about 20%, and in another film by 14 to 18% | 8% at most |
| The feeling has gone | The line was recorded again with "slowly" to fix its speed | Keep the take you liked and move the gaps round it |
| Sharp "s" sounds | Speeding up and brightening | Turn down only the top of an "s", only while it's sharp |
| A little gasp, then nothing | A leftover breath at the start. 4 of 23 lines had one | Cut it, and the third of a second after it |
| Static under everything | Usually not the voice. Ours was a wind sound laid under the film | See [Sound](SOUND.md#1-one-page) |

### Phone, radio and other filters

Keep the storyteller clean. Put these on quoted lines, as FFmpeg audio filters (`-af "..."`):

```
Telephone                highpass=f=350,lowpass=f=3500,acompressor=threshold=-20dB:ratio=6
Walkie-talkie            highpass=f=500,lowpass=f=2800,acrusher=bits=10:mix=0.25,acompressor=threshold=-18dB:ratio=6
Behind glass or a door   highpass=f=150,lowpass=f=1250,aecho=0.8:0.7:18:0.25
Megaphone, far shout     highpass=f=450,lowpass=f=3200,aecho=0.8:0.88:120|240:0.35|0.18
```

Take the filter off when somebody's note is read warmly inside the hero's head.

---

## 5. Recording day: once, last

Stand-ins stay until whoever decides says yes to the film *and* to recording. Then every new line is recorded in **one** go. A second session needs a new yes.

1. **The film follows the voice, not the other way round.** Our real voices came out 8% quicker than the stand-ins (0.27 seconds a word), and the film got better for it. Count on drawing about half the shots again, or pace the stand-ins at 0.27.
2. **Never make a line twice by accident.** Have the script skip any line that already has a file.
3. **Send the voices alone first,** to whoever decides, before they go into the film.
4. **Check each line:** right words, enough pitch movement, no leftover breath, no gasp at the end.
5. **Give back the pauses that matter.** A faster voice took a second out of the hero's own shot. Half a second of quiet after the line put it right.
6. **Move later lines by whole pictures,** and finished shots can be used again.
7. **Keep the raw recordings.** Every fix starts from them.

## Limits

- Which voices other videos use is worked out by computer from finished mixes. Similar is not the same as proven, and it doesn't show who made the voice.
- The settings come from our own few voices. Start there and listen.
