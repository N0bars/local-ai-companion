# Lesson 1: talk to your AI, then give it a memory

You have a working chat program. It has one big flaw, and fixing it is your job.

## Run it

1. Open **Ollama** from the Start menu. It runs the AI model in the background.
2. Open PowerShell and run these two lines:

```powershell
cd "G:\Project AI"
```

```powershell
.venv\Scripts\python.exe chat.py
```

Type `quit` to stop.

## The files

| File | What it is |
|---|---|
| `chat.py` | The program. About 60 lines, with comments. |
| `personality.txt` | Who your AI is, in plain English. Private: it is never uploaded. |
| `personality.example.txt` | A generic personality that is shared on GitHub. |
| `.venv` | A private copy of Python for this project. Leave it alone. |
| `models` | Hearing and speaking models for later lessons. |

## Four ideas to know

- **Model:** a huge file of numbers that predicts the next bit of text. Yours is `qwen3.5:4b`. The 4b means about 4 billion numbers.
- **Token:** a small piece of text, often part of a word. Models read and write in tokens.
- **System prompt:** instructions the model reads before your message. The personality is only this.
- **Context:** everything the model is sent for one answer. It knows nothing about your chat beyond that.

## Exercise 1: change the personality

Edit `personality.txt` (if you don't have one, copy `personality.example.txt` to that name), save it, and start the program again. Give your AI a new name and a different attitude.

Try a vague instruction ("be funny"), then a specific one ("make one dry joke about what I said"). Which works better?

## Exercise 2: find the flaw

Tell the AI your name. Then ask, "What is my name?"

It doesn't know. Read `ask()` in `chat.py` and work out why before you go on. Look at what is in `messages` each time.

## Exercise 3: give it a memory

Make the AI remember the conversation. You need about four changed lines.

The idea: keep **one** list that lives as long as the program does, and keep adding to it.

<details>
<summary>Hint 1: where does the list go?</summary>

`messages` is created inside `ask()`, so it starts fresh every time. Create a list called `history` near the top of the file, below `PERSONALITY`. Start it with only the system message.
</details>

<details>
<summary>Hint 2: how do I add to a list?</summary>

`my_list.append(thing)` puts `thing` at the end. Here, each thing is a dictionary with a `role` and a `content`, like the ones already in `ask()`.
</details>

<details>
<summary>Hint 3: what do I add, and when?</summary>

Two things: your message before calling the model, and the AI's answer after the loop finishes. Check the comment in `ask()` for the right role names. Then pass `history` to `ollama.chat` in place of `messages`.
</details>

**Check your work:** tell it your name, chat a little, then ask for your name again.

## Exercise 4 (stretch): remember after a restart

Close the program and the memory is gone. Save `history` to a file when you quit, and load it when you start. Look up Python's `json.dump` and `json.load`.

One thing to think about: what happens when the history gets very long?

## Stuck or finished?

Paste your code or the error in the project thread. Ask for a hint, an explanation or a review, whichever you want.
