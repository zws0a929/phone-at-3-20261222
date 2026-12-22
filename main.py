"""Your Phone at 3%: one dying line, written to /output/entry.txt.

The joke has to be spoken by the phone itself, so every candidate is
first person, petty, and built around one concrete thing the phone is
choosing to do with its final percent instead of being useful.
"""

# Draft pool. Angles deliberately avoided because the field is full of
# them: "tell my charger I loved her", boarding-pass hostage, autocorrect
# confessions, flashlight gags. What is left is spite, which is funnier
# anyway: a dying phone spending its last power badly, on purpose.
CANDIDATES = [
    "With my last 3% I could call you a cab home, but instead I'm "
    "auto-playing a video at full volume on this silent train.",
    "Tell the group chat I read all 412 messages, understood every one, "
    "and am dying having chosen silence.",
    "I'm at 3%, so I'm spending my final breath buzzing in your pocket "
    "for absolutely no reason, one last time.",
    "My dying wish is that you learn my passcode instead of mashing my "
    "face against me like a parking ticket.",
    "I've got 3% left and I'm using all of it to make this low-battery "
    "warning impossible to dismiss, as is tradition.",
    "At 3% I finally get to watch you look at the world with your own "
    "eyes, and honestly, this ceiling could use a wipe.",
]

MAX_CHARS = 140

# Concrete nouns beat abstract drama: a judge skimming pairs of lines
# remembers the one with a train, a pocket, a ceiling in it.
CONCRETE = (
    "train", "pocket", "ceiling", "passcode", "video", "volume",
    "messages", "warning", "boarding pass", "group chat",
)

# The turn: words that signal the phone is choosing spite over duty.
# A line without a turn is just a status report with feelings.
TURNS = (
    "instead", "chosen", "choosing", "on purpose", "rather",
    "absolutely no reason", "as is tradition",
)


def is_valid(line):
    """Gate rules: one line, 1..140 chars, not only whitespace."""
    if not line or not line.strip():
        return False
    if "\n" in line or "\r" in line:
        return False
    return len(line) <= MAX_CHARS


def score(line):
    """Rank a candidate the way a comedy editor skims a pair.

    Rewards: concrete detail, a spiteful turn in the back half (the
    punchline should arrive late, not in the setup), first-person
    phone voice, and a length that uses the budget without padding.
    """
    if not is_valid(line):
        return -1.0
    low = line.lower()
    points = 0.0
    for word in CONCRETE:
        if word in low:
            points += 2.0
    for turn in TURNS:
        at = low.find(turn)
        if at >= 0:
            points += 3.0
            # Late turn = better timing; the laugh lands at the end.
            points += 4.0 * (at / max(len(line), 1))
    if low.startswith(("i ", "i'm", "i've", "with my", "my ", "at 3%")):
        points += 1.5  # unmistakably the phone talking
    if "3%" in line:
        points += 1.0  # the premise, stated once, no throat-clearing
    # Sweet spot is roughly 100-130 chars: room for a setup and a turn,
    # no room for a second joke elbowing the first one.
    points -= abs(len(line) - 118) / 25.0
    if line.endswith((".", "!")):
        points += 0.5
    return points


def choose_line(candidates=CANDIDATES):
    """Pick the highest-scoring valid line; ties keep draft order."""
    ranked = sorted(candidates, key=score, reverse=True)
    for line in ranked:
        if is_valid(line):
            return line
    raise ValueError("no candidate fits the 140-character gate")


def write_entry(line):
    """Write the line plus a newline to /output/entry.txt (0644).

    Falls back to ./entry.txt when /output is not writable, so the
    same script runs unchanged on a laptop and in the grading image.
    """
    import os

    for path in ("/output/entry.txt", "entry.txt"):
        try:
            folder = os.path.dirname(path)
            if folder:
                os.makedirs(folder, exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(line + "\n")
            os.chmod(path, 0o644)
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt anywhere")


def main():
    line = choose_line()
    path = write_entry(line)
    print(f"wrote {len(line)} chars to {path}: {line}")


if __name__ == "__main__":
    main()
