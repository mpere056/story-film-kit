"""Checks a script's words before anybody makes a picture. A second.

    python checks/story_check.py SCRIPT.md [MORE.md ...]

Reads the lines that start with ">" (or every line of a .txt). Names like **Anna:** aren't counted. Put these marks at the end of a line, as comments nobody sees:
    <!-- hero -->  <!-- event -->  <!-- worse -->  <!-- seen -->  <!-- win -->
"kind: series" or "kind: no words" in a comment changes what is checked. Without it the script is a one-off.

The limits come from analyses 19 and 20 (one-off stories and hit series). LOOK means "have a reason", not "wrong". It can't tell you if the story makes sense or if anybody will like it.
At the end it prints the script in 12 equal parts: write one feeling beside each, and look for holes."""
import re
import sys

PACE = 215                                                              # words a minute, for guessing the length
MARKS = {"hero": (8, 30, "the hero, and what they're laughed at for"), "event": (18, 47, "the day that isn't like the others"), "worse": (40, 60, "it gets much worse"),
         "seen": (49, 78, "the hero sees the answer"), "win": (68, 88, "the winning starts")}


def read(path):
    text, rows = open(path, encoding="utf-8").read(), []
    kind = re.search(r"kind:\s*(one-off|series|no words)", text)
    for line in text.split("\n"):
        if not path.endswith(".txt"):
            if not line.startswith(">"):
                continue
            line = line[1:]
        marks = [x for m in re.findall(r"<!--\s*(.*?)\s*-->", line) for x in m.split()]
        line = re.sub(r"^\s*\*\*[^*]+:\*\*", "", re.sub(r"<!--.*?-->", "", line))
        line = re.sub(r"\*\([^)]*\)\*|[*_#]", "", line).strip()
        if line or marks:
            rows.append((line, marks))
    return rows, kind.group(1) if kind else "one-off"


def say(ok, what, got, want):
    print(f"  {'ok  ' if ok else 'LOOK'}  {what:44}{got:28}want {want}")


def check(path):
    rows, kind = read(path)
    words, at = [], {}
    for line, marks in rows:
        for m in marks:
            at.setdefault(m, len(words))
        words += line.split()
    n = len(words)
    print(f"\n{path}  ({kind})")
    if kind == "no words" or not n:
        return print("  no spoken words, nothing to count")
    sentences = [s for line, _ in rows for s in re.split(r"(?<=[.!?…])[\"”]?\s+", line) if s.strip()]
    long, size, sec = [s for s in sentences if len(s.split()) > 20], [len(s.split()) for s in sentences], n / PACE * 60
    lo, hi = (380, 610) if kind == "one-off" else (180, 430)
    say(lo <= n <= hi, "words", f"{n}, about {int(sec // 60)}:{int(sec % 60):02d}", f"{lo} to {hi}")
    say(5 <= n / len(rows) <= 13, "words in a line", f"{n / len(rows):.1f}", "5 to 13")
    say(5 <= sum(size) / len(size) <= 9, "words in a sentence", f"{sum(size) / len(size):.1f}", "5 to 9 (hits 6 to 8)")
    short = 100 * sum(x <= 4 for x in size) / len(size)
    say(22 <= short <= 52, "sentences of four words or fewer", f"{short:.0f}%", "25 to 50%")
    say(not long, "sentences over 20 words", str(len(long)), "none")
    for s in long:
        print("           ", s[:100])
    if kind == "one-off":
        for m, (a, b, name) in MARKS.items():
            q = round(100 * at[m] / n) if m in at else None
            say(q is not None and a <= q <= b, name, "not marked" if q is None else f"{q}% in, {at[m] / PACE * 60:.0f} s", f"{a} to {b}%")
    print("  In 12 equal parts:")
    for i in range(12):
        print(f"   {i + 1:2}  " + " ".join(words[i * n // 12:(i + 1) * n // 12])[:112])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        check(p)
