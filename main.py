#!/usr/bin/env python3
"""Entry for make.fun's "Fridge Raid Breakfast: The $5 Student Recipe Contest".

Writes one complete recipe -- a 10-minute, high-protein student breakfast
from a basic fridge: smoky garlic mushrooms and a jammy egg on cheesy
toast -- to $MAKEFUN_OUTPUT_DIR/entry.txt (default ./output), validating
the output gate first: UTF-8 text, 1-1000 characters, not only white
space, no control characters other than newlines, no leading or trailing
white space, no U+2028/U+2029 line separators, no U+0085 next-line
character, no zero-width characters, no byte order mark. Deterministic:
Python standard library only, no network, no randomness, no clock. The
written file is read back and verified byte for byte against the
validated text.
"""

import os
import sys

TEXT = """The Mushroom Melt
One pan, 10 minutes, ~26g protein, ~$1.80. Serves 1.

Ingredients
- 2 eggs
- 150g mushrooms, sliced
- 1 thick slice of bread
- 30g cheddar, grated
- 1 tbsp butter
- 1 garlic clove, thinly sliced
- 1 tsp soy sauce
- Pinch of chilli flakes, salt and pepper

Steps
1. Toast the bread and butter it lightly.
2. Melt the butter in a pan over medium-high heat. Fry the mushrooms for 4 minutes until browned at the edges.
3. Stir in the garlic, soy sauce and chilli flakes; cook 30 seconds until it smells amazing.
4. Push the mushrooms to one side. Crack in the eggs, cover with a lid and cook 2-3 minutes until the whites are set and the yolks stay jammy.
5. Pile the mushrooms onto the toast, scatter over the cheddar so it melts, and top with the eggs. Season and eat hot."""

MIN_CHARS = 1
MAX_CHARS = 1000


def validate(text):
    """Raise ValueError unless text passes the bounty output gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if text.startswith("\ufeff"):
        raise ValueError("entry must not start with a byte order mark")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing white space")
    if "\u2028" in text or "\u2029" in text:
        raise ValueError("entry must not contain U+2028 or U+2029")
    if "\u0085" in text:
        raise ValueError("entry must not contain U+0085 (next line)")
    for ch in text:
        if ch in "\u200b\u200c\u200d":
            raise ValueError("entry must not contain zero-width characters")
    for ch in text:
        if ch != "\n" and (ord(ch) < 0x20 or ord(ch) == 0x7F):
            raise ValueError("entry must not contain control characters")
    for line in text.split("\n"):
        if line != line.rstrip():
            raise ValueError("entry must not contain trailing white space")
    # The recipe must carry every part the brief asks for.
    for part in ("Ingredients", "Steps", "protein"):
        if part not in text:
            raise ValueError("entry is missing %r" % part)
    if not any(line[:3] in ("1. ", "2. ", "3. ") for line in text.split("\n")):
        raise ValueError("entry must carry numbered steps")
    # Numbered steps must run in order, 1, 2, 3, ... with no gaps.
    steps = [
        int(line.split(".")[0])
        for line in text.split("\n")
        if line[:1].isdigit() and ". " in line[:4]
    ]
    if steps != list(range(1, len(steps) + 1)):
        raise ValueError("numbered steps must run 1, 2, 3, ... in order")


def main():
    validate(TEXT)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.getcwd(), "output"
    )
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = TEXT.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise ValueError("entry.txt read-back does not match the validated text")
    print(
        "wrote %s (%d characters, %d bytes)" % (path, len(TEXT), len(data))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
