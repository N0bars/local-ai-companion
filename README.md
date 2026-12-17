# Local AI Companion

An AI companion with a personality that runs on my own PC. I'm building it from the ground up to learn coding and how AI works.

## What works now

- Text chat with a local model (Qwen3.5 4B, through Ollama)
- A personality you can change: copy `personality.example.txt` to `personality.txt` and edit it

It doesn't remember earlier messages yet. That's the next thing I'm adding.

## Planned

- [x] Conversation memory
- [ ] Voice: listening and speaking
- [ ] Seeing the screen
- [ ] Watching YouTube together
- [ ] Simple actions, such as opening apps
- [ ] An animated avatar

## Run it

You need [Ollama](https://ollama.com) and Python 3.11. I run it on Windows with an RTX 2070 (8 GB).

```powershell
ollama pull qwen3.5:4b
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe chat.py
```

Type `quit` to stop.

## Credits

Inspired by [Project AIRI](https://github.com/moeru-ai/airi). The code here is separate. Built with help from Claude.
