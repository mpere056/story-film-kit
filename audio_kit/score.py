"""Plays a written tune. A part is (beat, note or notes, how many beats, how hard) in a list."""
import instruments as I
from core import FS, RNG, Track, level, place, room


def play(track, start, bpm, part, how, pan=0.0, gain=1.0, ring=0.25, loose=0.008, **more):
    """how = one of the instruments. loose = how far off the beat a real player might be, in seconds."""
    beat = 60 / bpm
    for b, notes, long, hard in part:
        for k, n in enumerate(notes if isinstance(notes, (list, tuple)) else [notes]):
            x = how(n, long * beat + ring, hard, **more) * gain
            at = start + b * beat + RNG.normal(0, loose) + 0.012 * k * (how in (I.piano, I.guitar))
            track.put(x, at, pan=pan + (0.12 * k if x.ndim == 1 else 0))


def cue(dur, build, wet=0.22, space="hall"):
    """A piece of music on its own: build(track) writes it, then it gets a room round it."""
    t = Track(dur)
    build(t)
    return room(t.x, space, wet)
