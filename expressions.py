# The sliders that control the character's face and body.
# The AI sets them in every reply. Later, the VTuber model will read them.

import re

# Each slider goes from 0 (not at all) to 10 (as much as possible).
# To add a slider, add a line here. The AI is told about it automatically.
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

# Sometimes the AI writes a mood word like "[shy]" instead of numbers.
# Each mood word here turns into a ready-made set of sliders.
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
}

# Sound tags the voice (Chatterbox Turbo) can play as real sounds, like a laugh.
# These are NOT sliders: they stay in the words so the voice hears them.
SOUND_TAGS = ["laugh", "chuckle", "sigh", "gasp", "cough", "sniff", "groan", "clear throat", "shush"]


def make_rules():
    """Write the instructions that tell the AI how to use the sliders."""
    lines = []
    for name, meaning in SLIDERS.items():
        lines.append(f"- {name}: {meaning}")
    slider_list = "\n".join(lines)

    return f"""

[OUTPUT FORMAT - THIS OVERRIDES EVERYTHING ABOVE]
You control your own face and body with sliders from 0 to 10:
{slider_list}

Start every reply with one pair of square brackets that sets every slider to match how you feel right now.
After the brackets, write only the words you say out loud, in two or three short sentences.
You may add one sound tag like [laugh], [chuckle], [sigh] or [gasp] inside your words, but not in every reply.
Never describe actions, expressions or tone. Never use asterisks.
Example: [smile=8 frown=0 eyes_open=7 brows_angry=0 brows_worried=0 blush=4 head_tilt=2 lean_in=5] Welcome back! [laugh] How was your day?"""


def split_reply(answer):
    """Split a reply into (expression, words)."""
    # Start from a neutral face, so a forgotten slider still has a value.
    expression = {}
    for name in SLIDERS:
        expression[name] = NEUTRAL.get(name, 0)

    start = answer.find("[")
    end = answer.find("]")
    if start == -1 or end < start:
        return expression, answer.strip()  # no brackets: keep all the words

    # If the first brackets are a sound tag like [laugh], the AI forgot the sliders.
    # Keep the tag in the words so the voice still plays it.
    if answer[start + 1:end].strip().lower() in SOUND_TAGS:
        return expression, answer.strip()

    # Find every "name=number" inside the brackets.
    inside = answer[start + 1:end].lower()

    # If there is a mood word (like "shy"), use its ready-made sliders first.
    for word in re.findall(r"[a-z]+", inside):
        if word in MOODS:
            expression.update(MOODS[word])
            break  # use only the first mood word

    # Any "name=number" values still win over the mood.
    for name, number in re.findall(r"(\w+)\s*[=:]\s*(\d+)", inside):
        if name in expression:
            expression[name] = min(int(number), 10)  # never above 10

    words = answer[:start] + answer[end + 1:]
    return expression, words.strip()


# A small test. It runs only when you start this file directly.
if __name__ == "__main__":
    expression, words = split_reply("[smile=2 eyes_open=9 head_tilt=7] Sarah? Who is that?")
    print("Face: ", expression)
    print("Words:", words)

    # A mood word instead of numbers.
    expression, words = split_reply("[shy] Thank you... that means a lot.")
    print("Face: ", expression)
    print("Words:", words)

    # A sound tag later in the reply stays in the words, so the voice can laugh.
    expression, words = split_reply("[smile=9 blush=6] Really? [laugh] You're so sweet.")
    print("Face: ", expression)
    print("Words:", words)
