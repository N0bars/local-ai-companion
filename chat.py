import ollama
import json
from pathlib import Path
from voice import speak
from expressions import split_reply, make_rules, clean_tags

MODEL = "hf.co/zerofata/G4-MeroMero-26B-A4B-gguf:IQ4_XS"

# Where the brain runs. For a second computer, put its address in brain_address.txt.
# That file stays private on your PC. Without one, we use Ollama on this PC.
address_file = Path(__file__).with_name("brain_address.txt")
BRAIN_ADDRESS = ""
if address_file.exists():
    BRAIN_ADDRESS = address_file.read_text(encoding="utf-8-sig").strip()
if BRAIN_ADDRESS == "":
    BRAIN_ADDRESS = "http://localhost:11434"
brain = ollama.Client(host=BRAIN_ADDRESS)

REMINDER = {
    "role": "system",
    "content": "Answer the user's last message first. "
               "If they ask about something you mentioned, tell them what happened to you, with specific made-up details. "
               "Remember who said what: your day is yours, their day is theirs. "
               "Never hand their question back to them.",
}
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
    history = []

# Always use today's personality and rules, even when an old chat was loaded.
system_message = {"role": "system", "content": PERSONALITY + make_rules()}
if history and history[0]["role"] == "system":
    history[0] = system_message
else:
    history.insert(0, system_message)


def ask(user_text):
    history.append({"role": "user", "content": user_text})
    stream = brain.chat(model=MODEL, messages=history, stream=True, think=False, keep_alive="1h", options={"temperature": 0.9, "num_ctx": 8192})

    answer = ""
    for chunk in stream:
        piece = chunk.message.content
        print(piece, end="", flush=True)
        answer = answer + piece
    print()
    history.append({"role": "assistant", "content": answer})
    expression, words = split_reply(answer)
    words = words.replace("Yuri:", "")
    words = clean_tags(words)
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
