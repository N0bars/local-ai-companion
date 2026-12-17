# Lesson 1: talk to an AI that runs on your own PC.
# Read this from top to bottom. LESSON_1.md explains the ideas and has exercises.

# "import" borrows code someone else wrote. Ollama runs the AI model for us.
import ollama
from pathlib import Path

MODEL = "qwen3.5:4b"

# The personality is just text in a file. Edit personality.txt to change who the AI is.
# That file stays private on your PC. Without one, we use the shared example instead.
personality_file = Path(__file__).with_name("personality.txt")
if not personality_file.exists():
    personality_file = Path(__file__).with_name("personality.example.txt")
PERSONALITY = personality_file.read_text(encoding="utf-8")


def ask(user_text):
    """Send one message to the AI, print its answer, and return the answer."""

    # A model reads a list of messages. Each one has a role (who is speaking):
    #   "system"    = instructions for the AI
    #   "user"      = you
    #   "assistant" = the AI's earlier answers
    messages = [
        {"role": "system", "content": PERSONALITY},
        {"role": "user", "content": user_text},
    ]

    # stream=True gives us the answer in small pieces, as the AI writes it.
    # think=False skips the model's long private reasoning, so it answers faster.
    stream = ollama.chat(model=MODEL, messages=messages, stream=True, think=False)

    answer = ""
    for chunk in stream:
        piece = chunk.message.content
        print(piece, end="", flush=True)
        answer = answer + piece
    print()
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
