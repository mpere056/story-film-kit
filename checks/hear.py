"""What does a listener catch in the finished mix? From a film's folder:  python ../../checks/hear.py [sound/mix.wav]      a minute or less
Writes down the mix with speech-to-text and puts it beside the script. A line that is clear alone can be buried by your own bang. Names are often misheard: that's the program, not your mix.
Play every short whispered or shouted line to it alone as well: a whisper can turn into another word."""
import difflib, os, re, sys
sys.path[:0] = ["film", os.path.dirname(os.path.abspath(__file__))]
from clear_check import words
from when import SAY
W = lambda s: re.findall(r"[a-z']+|\d+", s.lower().replace("’", "'"))
if __name__ == "__main__":
    heard = [x for w in words(sys.argv[1] if len(sys.argv) > 1 else "sound/mix.wav") for x in W(w[0])]
    want = [(x, k, w[1]) for k, ws in SAY.items() for w in ws for x in W(w[0])]
    m = difflib.SequenceMatcher(None, [x[0] for x in want], heard, False)
    print(f"{sum(b.size for b in m.get_matching_blocks())} of {len(want)} words came back")
    for o, i, j, a, b in m.get_opcodes():
        if o != "equal":
            print(f"  {want[min(i, len(want) - 1)][2]:6.1f} s  {want[min(i, len(want) - 1)][1]:5} script: {' '.join(x[0] for x in want[i:j]) or '-':30} heard: {' '.join(heard[a:b]) or '-'}")
