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
Never describe actions, expressions or tone. Never use asterisks.
Example: [smile=8 frown=0 eyes_open=7 brows_angry=0 brows_worried=0 blush=4 head_tilt=2 lean_in=5] Welcome back! How was your day?"""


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

    # Find every "name=number" inside the brackets.
    inside = answer[start + 1:end].lower()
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
