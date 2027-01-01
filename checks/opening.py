"""Do the first seconds hit? Loudness, bass (30 to 120 Hz), bass thumps and sharp edges in the first six seconds.
    python checks/opening.py FILE [FILE ...]          films or sounds. Put one you admire beside yours
In two hits and our best-liked film: as much bass in the first three seconds as in the rest of the film, or more, and 6 to 13 thumps in six seconds. About 5 seconds a file."""
import subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
FS = 22050
H = FS // 50
band = lambda x, a, b: sosfilt(butter(3, (a, b), "bandpass", fs=FS, output="sos"), x)
db = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12)
part = lambda y, a, b: db(y[int(a * FS):int(b * FS)])


def read(p):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(FS), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(float)


def starts(y, jump, gap):
    """Where the loudness jumps, in the first six seconds."""
    e = 10 * np.log10((y[:len(y) // H * H].reshape(-1, H) ** 2).mean(1) + 1e-9)
    top, out, last = np.percentile(e, 95), [], -9
    for i in range(3, min(300, len(e))):
        if e[i] - e[max(0, i - 4):i - 1].min() > jump and e[i] > top - 14 and i / 50 - last > gap:
            out.append(round(i / 50, 2))
            last = i / 50
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        x = read(p)
        lo = band(x, 30, 120)
        th, ed = starts(lo, 9, .2), starts(band(x, 2500, 9000), 12, .1)
        d = part(lo, 0, 3) - db(lo)
        print(p)
        print(f"   loudness: {part(x, 0, 3):.0f} dB in 0 to 3 s, {part(x, 3, 6):.0f} in 3 to 6 s, {db(x):.0f} in the whole film")
        print(f"   {'ok  ' if d >= -2 else 'LOOK'} bass in the first three seconds: {d:+.0f} dB against the whole film (want 0 or more)")
        print(f"   {'ok  ' if len(th) >= 6 else 'LOOK'} bass thumps in six seconds: {len(th)} (want 6 to 13), at {th}")
        print(f"        sharp edges in six seconds: {len(ed)}")
