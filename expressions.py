# The sliders that control the character's face and body.
# The AI picks a mood in every reply, and the mood sets the sliders.
# Later, the VTuber model will read them.

import re

# Each slider goes from 0 (not at all) to 10 (as much as possible).
# These are for the VTuber face. The AI never sees them: it only picks a mood.
SLIDERS = {
    "smile": "happy mouth",
    "frown": "sad or displeased mouth",
    "eyes_open": "0 is closed, 5 is normal, 10 is wide open",
    "brows_angry": "eyebrows pulled down",
    "brows_worried": "eyebrows raised in the middle",
    "blush": "red cheeks",
    "head_tilt": "head leaning to one side",
    "lean_in": "body moving closer to the user",
}

# The face when nothing special is happening. Any slider not listed here rests at 0.
NEUTRAL = {"eyes_open": 5}

# The AI starts each reply with a mood word like "[shy]".
# Each mood word here turns into a ready-made set of sliders.
# To add a mood, add a line here. The AI is told about it automatically.
MOODS = {
    "happy":       {"smile": 8, "eyes_open": 7, "blush": 2, "lean_in": 5},
    "excited":     {"smile": 10, "eyes_open": 9, "blush": 3, "lean_in": 8},
    "shy":         {"smile": 3, "eyes_open": 4, "blush": 7, "head_tilt": 5, "brows_worried": 3},
    "embarrassed": {"smile": 2, "eyes_open": 3, "blush": 9, "head_tilt": 4, "brows_worried": 4},
    "sad":         {"frown": 7, "eyes_open": 3, "brows_worried": 7, "head_tilt": 3},
    "angry":       {"frown": 8, "eyes_open": 7, "brows_angry": 9, "lean_in": 6},
    "worried":     {"frown": 4, "eyes_open": 6, "brows_worried": 8, "lean_in": 3},
    "surprised":   {"smile": 2, "eyes_open": 10, "brows_worried": 3},
    "curious":     {"smile": 3, "eyes_open": 7, "head_tilt": 7, "lean_in": 6},
    "calm":        {"smile": 3, "eyes_open": 5},
    "playful":     {"smile": 8, "eyes_open": 6, "head_tilt": 6, "lean_in": 5, "blush": 2},
    "flustered":   {"smile": 4, "eyes_open": 8, "blush": 10, "brows_worried": 6},
    "nervous":     {"smile": 1, "frown": 3, "eyes_open": 6, "brows_worried": 7, "blush": 3},
    "bored":       {"frown": 3, "eyes_open": 3, "head_tilt": 5},
    "caring":      {"smile": 5, "eyes_open": 5, "head_tilt": 4, "lean_in": 5, "brows_worried": 2},
    "annoyed":     {"frown": 5, "eyes_open": 4, "brows_angry": 5, "head_tilt": 2},
    "sleepy":      {"smile": 1, "eyes_open": 2, "head_tilt": 6},
}

# Finds anything in square brackets, like [happy] or [laugh].
TAG = re.compile(r"\[([^\]]*)\]")


def make_rules():
    """Write the instructions that tell the AI how to use moods and sounds."""
    mood_list = ", ".join(MOODS)

    # The empty lines at the start keep this apart from the end of personality.txt.
    return f"""

[MOOD AND SOUND TAGS]
- Start every reply with exactly one mood in square brackets. Choose only from: {mood_list}.
- Optionally add one or two sounds in square brackets, where a real person would make them, like [laugh], [giggle], [yawn], [scoff] or [sigh].
- Everything else you write is spoken out loud."""


def split_reply(answer):
    """Split a reply into (expression, words)."""
    # Start from a neutral face, so every slider has a value.
    expression = {}
    for name in SLIDERS:
        expression[name] = NEUTRAL.get(name, 0)

    # The first mood in the reply sets the face.
    for tag in TAG.findall(answer):
        mood = tag.strip().lower()
        if mood in MOODS:
            expression.update(MOODS[mood])
            break

    # Take the moods out of the words. Every other tag is a sound, so it stays.
    def remove_mood(match):
        if match.group(1).strip().lower() in MOODS:
            return ""
        return match.group(0)

    words = TAG.sub(remove_mood, answer)
    return expression, " ".join(words.split())


def clean_tags(words):
    """Breeze writes sounds in round brackets, so [laugh] becomes (laugh)."""
    return TAG.sub(r"(\1)", words)


# A small test. It runs only when you start this file directly.
if __name__ == "__main__":
    print(make_rules())

    test_lines = [
        "[shy] Thank you... that means a lot.",
        "[Playful] Really? [giggle] You're so sweet.",
        "[laugh] I forgot my mood this time.",
        "[sleepy] Mm... [yawn] what time is it? [happy] Oh, hi!",
    ]
    for line in test_lines:
        expression, words = split_reply(line)
        print()
        print("Reply:", line)
        print("Face: ", expression)
        print("Voice:", clean_tags(words))
