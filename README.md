# Story Film Kit

Everything we use to make short, tall, animated story videos (TikTok, Shorts, Reels): how to write them, how to plan, build, light, animate, score and check them, and what we learned by taking successful ones apart.

It contains **no finished videos**, no clips or pictures from the videos we studied, and no recordings of real people.

**See what it makes:** a 61-second Christmas film, on [YouTube](https://www.youtube.com/shorts/-0xmVV5Cpfo) or [Instagram](https://www.instagram.com/reel/DhX6zPGRLX_/).

## Start

1. **[START_HERE.md](START_HERE.md)** takes you from an idea to a finished film in eight steps. Read it first. If two pages disagree, it wins.
2. Set up the programs (below), then:

```
bash starter/new.sh my_film
```

That makes `films/my_film`, a copy of a tiny film to build on: [how to use it](starter/README.md).

> **Not finished yet:** every part of the sample film has been run here, but not yet all together as one finished film, and its free voices haven't been made. (Its Blender scene was checked and rendered small on 1 January 2027. Its words, clock, captions, music, mix, cut and checks were run with plain pictures and stand-in voices.) Make them first with `bash voice/run.sh` in your new folder. The tools come from films we did finish, but expect to fix small things the first time.

## What's inside

| Folder | What it is |
|---|---|
| [guides/](guides/) | How to do each part: story, hooks, one-offs, series, characters, camera, light, cuts, look, sound, voices, posting, lessons |
| [analyses/](analyses/README.md) | What we measured in successful videos, and what each study teaches |
| [starter/](starter/README.md) | A small sample film (each part tested, not yet one finished film): words, free voices, clock, scene, sound, music, cut |
| [film_kit/](film_kit/README.md) | People, clothes, hair, faces, places, light, snow and movement for Blender, all made by code |
| [audio_kit/](audio_kit/README.md) | Instruments and sound effects made from scratch in Python |
| [checks/](checks/README.md) | Programs that check a script, a shot plan, the pictures, the sound and a finished film |
| [viewer_tests/](viewer_tests/README.md) | Testing with AI viewers: what it can and can't tell you |

## What's new

**31 December 2026.** Lessons from a week of films and newer hits:
- [Six newer hits](analyses/22_SIX_NEWEST_HITS.md), [who's in the hits](analyses/21_WHO_IS_IN_THE_HITS.md), [what they're about](analyses/23_THEMES.md), [films for a special day](analyses/24_A_FILM_FOR_A_DAY.md) and [the calm hero](analyses/25_THE_CALM_HERO.md).
- New guides: [one-offs](guides/ONE_OFFS.md), [characters](guides/CHARACTERS.md), [the calm hero](guides/CALM_HERO.md), [posting](guides/POSTING.md). START_HERE and the sound, voice, light and look guides have grown.
- New tools: a script check, a check for flashing that can make people ill, rows of pictures, a listening test for the finished mix, big faces that read on a phone, and a last polish for the pictures.

## Made with Claude

Claude Code wrote nearly all of this with a person directing: choosing ideas, giving notes, and saying yes or no. The tools let it write a scene as Python, render it in Blender, look at the pictures and fix what it sees. No AI video generator is involved.

**A recent example:** [a 61-second Christmas film](https://www.youtube.com/shorts/-0xmVV5Cpfo) about a snowman who can't come inside, and the friend who brings Christmas out to him. It went from idea to finished film in about a day: three different versions, then rounds of notes on the one we liked. The film's own files aren't in here, but what it taught us is, mostly under [one-shot films set to a song](guides/PRODUCTION_LESSONS.md#one-shot-films-set-to-a-song).

**What still needs a person:** watching and listening. Claude can check pictures, timing and loudness, but nearly every note that made our films better came from somebody watching them.

## What you need

- **Blender 5.2** and **ffmpeg**
- **Python 3.12** with `pip install -r requirements.txt`
- **bash** (on Windows, Git Bash)
- For the free voices: a Python with `chatterbox-tts` and a CUDA build of torch, and one with `faster-whisper`, `librosa` and `soundfile`. A graphics card with 6 GB is enough.

Tell the kit where yours are by making `local.sh` at the top of this folder. git ignores it. The lines to write are in [config.sh](config.sh).

## What's private

git ignores `films/`, `voices/`, `references/`, `local.sh` and every video, so your own films, voice samples and reference videos stay on your computer. **Use only voices, music and pictures you have the right to use.** Take techniques from other people's videos, never their characters, stories, looks, words or tunes.

## Reusing this

Free to use, change and share, even in paid work, under the [MIT licence](LICENSE). Keep the copyright notice when you copy the code or the guides. The films you make with it are yours. The licence covers what's in this repository, not the films we link to or any song in them. The programs it calls (Blender, ffmpeg, the voice and speech tools) have their own licences.

## How sure is any of this?

The numbers come from a small set of videos that did well, and from a few films of ours. They show what those videos share. They don't prove what gets views.
