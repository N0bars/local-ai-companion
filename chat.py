import ollama
import json
from pathlib import Path
from voice import speak
from expressions import split_reply, make_rules

MODEL = "qwen3.5:4b"

# The personality is just text in a file. Edit personality.txt to change who the AI is.
# That file stays private on your PC. Without one, we use the shared example instead.
personality_file = Path(__file__).with_name("personality.txt")
if not personality_file.exists():
    personality_file = Path(__file__).with_name("personality.example.txt")
PERSONALITY = personality_file.read_text(encoding="utf-8")
HISTORY_FILE = Path(__file__).with_name("history.json")
if HISTORY_FILE.exists():
    history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
else:
    history = [{"role": "system", "content": PERSONALITY}]
    history[0]["content"] = PERSONALITY + make_rules()


def ask(user_text):
    history.append({"role": "user", "content": user_text})
    stream = ollama.chat(model=MODEL, messages=history, stream=True, think=False)

    answer = ""
    for chunk in stream:
        piece = chunk.message.content
        print(piece, end="", flush=True)
        answer = answer + piece
    print()
    history.append({"role": "assistant", "content": answer})
    expression, words = split_reply(answer)
    speak(words, expression)
    HISTORY_FILE.write_text(json.dumps(history), encoding="utf-8")
    return answer


def main():
    print("Type a message and press Enter. Type quit to stop.\n")

    # Repeat forever, until "break" ends the loop.
    while True:
        user_text = input("You: ").strip()
        if user_text.lower() == "quit":
            break
        if user_text == "":
            continue  # nothing typed, so go back and ask again

        print("AI: ", end="")
        ask(user_text)


# This line means: start main() only when you run this file directly.
if __name__ == "__main__":
    main()
