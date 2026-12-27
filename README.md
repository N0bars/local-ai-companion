# Local AI Companion

An AI companion with a personality that runs on my own PCs. I'm building it from the ground up to learn coding and how AI works.

It has two main parts:

- **The brain** writes the replies. It is a language model that runs in Ollama.
- **The voice** says them out loud. It is Breeze TTS 2.

## What works now

- Text chat with a local model: [G4 MeroMero 26B](https://huggingface.co/zerofata/G4-MeroMero-26B-A4B-gguf), through Ollama. A smaller model works too
- A voice that speaks every reply, with moods and sounds like a laugh or a sigh
- The brain can run on a second computer
- Conversation memory: the chat is saved in `history.json`
- A personality you can change

You type, and it talks back. It can't listen to you yet.

## Planned

- [x] Conversation memory
- [x] Voice: speaking
- [ ] Voice: listening
- [ ] Seeing the screen
- [ ] Watching YouTube together
- [ ] Simple actions, such as opening apps
- [ ] An animated avatar

## Choose your setup

| | A: two computers (my setup) | B: one computer |
| --- | --- | --- |
| Brain | Second computer, RTX 4060 (8 GB) | Same PC |
| Voice and chat | Main PC, RTX 2070 (8 GB) | Same PC |
| Model | MeroMero 26B | A smaller one |

I use A because the brain and the voice both need graphics memory. With the brain on the 4060, the 2070 has room for the voice and, later, for listening.

In B they share one graphics card, so use a smaller model.

## Set it up

You need Windows, [Python 3.11](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads) and [Ollama](https://ollama.com). For setup A, Ollama only has to be on the second computer.

Do steps 1 to 3 on your main PC. Run the commands in PowerShell.

### 1. Get the code

```powershell
git clone https://github.com/N0bars/local-ai-companion.git
cd local-ai-companion
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install ollama==0.6.5 sounddevice requests
```

Stay in this folder for the next steps.

### 2. Download Breeze TTS 2

You need two things:

- **The program:** `breeze-tts-2-v0.1.7-windows-x64-vulkan.zip` from the [releases page](https://github.com/HoppouAI/Breeze-TTS-2.cpp/releases). Use v0.1.7, because `voice.py` looks for that folder name.
- **The voice model:** `breeze-tts-2-q8_0.gguf` (3.3 GB) from [Hugging Face](https://huggingface.co/HoppouAI/Breeze-TTS-2.cpp). You don't need the other files there.

These commands download both and put them in the right place:

```powershell
mkdir models\breeze\app
curl.exe -L -o breeze.zip https://github.com/HoppouAI/Breeze-TTS-2.cpp/releases/download/v0.1.7/breeze-tts-2-v0.1.7-windows-x64-vulkan.zip
Expand-Archive breeze.zip models\breeze\app
curl.exe -L -o models\breeze\breeze-tts-2-q8_0.gguf https://huggingface.co/HoppouAI/Breeze-TTS-2.cpp/resolve/main/breeze-tts-2-q8_0.gguf
```

It should look like this:

```text
local-ai-companion
└── models
    └── breeze
        ├── breeze-tts-2-q8_0.gguf
        └── app
            └── breeze-tts-2-v0.1.7-windows-x64-vulkan
                ├── breeze-server.exe
                └── (the other files from the zip)
```

You don't have to start Breeze yourself. `voice.py` starts it and stops it for you.

### 3. Set the voice and the personality

Make your own copies of the example files:

```powershell
copy voice.example.py voice.py
copy personality.example.txt personality.txt
```

Edit `personality.txt` to change who the AI is. Then open `voice.py` and pick one:

- **Copy a voice:** make a `voices` folder and put a short, clear recording in it, such as `voices/my_voice.wav`. Set `VOICE_SAMPLE` to that path, and set `VOICE_SAMPLE_TEXT` to the exact words in the recording.
- **Invent a voice:** leave `VOICE_SAMPLE_TEXT` empty and describe the voice in `VOICE_DESCRIPTION`.

Only copy a voice if its owner said yes.

### 4. Set up the brain

#### Setup A: two computers

On the **second computer**:

1. Install Ollama and download the model (about 14 GB):

   ```powershell
   ollama pull hf.co/zerofata/G4-MeroMero-26B-A4B-gguf:IQ4_XS
   ```

2. Let other computers use Ollama. After this command, quit Ollama from the system tray and start it again.

   ```powershell
   setx OLLAMA_HOST 0.0.0.0
   ```

3. Let your home network through the firewall. Open PowerShell as administrator for this one. Your network must be set to Private in Windows.

   ```powershell
   New-NetFirewallRule -DisplayName "Ollama home network" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 11434 -Profile Private -RemoteAddress LocalSubnet
   ```

4. Run `ipconfig` and write down the IPv4 address. It looks like `192.168.1.50`.

**Never open port 11434 on your router.** Ollama has no password, so anyone who can reach it can use it.

On the **main PC**, save that address in a new file called `brain_address.txt`, next to `chat.py`. Use your own address here:

```powershell
Set-Content brain_address.txt "http://192.168.1.50:11434"
```

`chat.py` reads this file when it starts. Git ignores it, so your address stays private.

To test the connection, run this on the main PC. It should say `Ollama is running`.

```powershell
curl.exe http://192.168.1.50:11434
```

#### Setup B: one computer

Download a smaller model. `qwen3.5:4b` (3.3 GB) is the lightest one I've used:

```powershell
ollama pull qwen3.5:4b
```

Then change this line in `chat.py`:

```python
MODEL = "qwen3.5:4b"
```

You don't need `brain_address.txt`. Without it, `chat.py` uses Ollama on this PC.

With more graphics memory, you can try `hf.co/mlabonne/Hermes-3-Llama-3.1-8B-lorablated-GGUF:Q4_K_M` (4.9 GB). Pull it and set `MODEL` the same way.

## Run it

```powershell
.venv\Scripts\python.exe chat.py
```

The voice takes about 40 seconds to load. Type `quit` to stop.

In setup B, you can also double-click `start.bat`. It starts Ollama on this PC first, so don't use it in setup A.

## How fast it is on my PCs

| Part | Runs on | Speed | Graphics memory |
| --- | --- | --- | --- |
| Voice: Breeze Q8 | RTX 2070 (8 GB) | About 1.75x real time | About 4.8 GB for the whole PC |
| Brain: MeroMero 26B | RTX 4060 laptop (8 GB) | About 40 tokens per second | About 6.2 GB |

MeroMero doesn't fit in 8 GB, so the rest of it sits in normal memory. That computer has 32 GB.

## If something goes wrong

- **The voice didn't start:** check the folder layout in step 2, then look in `models\breeze\server.log`. You can still chat by text.
- **It can't connect to Ollama:** check that Ollama is running and that the address in `brain_address.txt` is right. The second computer's address can change after a restart.
- **`No module named 'voice'`:** copy `voice.example.py` to `voice.py` (step 3).

## Licence for the voice

The Breeze TTS 2 model is for research and non-commercial use only, and so is the audio it makes. Read the [full licence](https://huggingface.co/BreezeBlue/Breeze-TTS-2/blob/main/LICENSE) before you share anything made with it.

## Credits

- Voice model: [Breeze TTS 2](https://huggingface.co/BreezeBlue/Breeze-TTS-2) by BreezeBlue, running on [Breeze-TTS-2.cpp](https://github.com/HoppouAI/Breeze-TTS-2.cpp) by HoppouAI
- Chat model: [G4 MeroMero 26B](https://huggingface.co/zerofata/G4-MeroMero-26B-A4B-gguf) by zerofata
- Inspired by [Project AIRI](https://github.com/moeru-ai/airi). The code here is separate. Built with help from Claude.
