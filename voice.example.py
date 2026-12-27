# This is an example. Copy this file and name the copy voice.py.
# Then fill in your own settings in voice.py. Keep your voice.py private.

import atexit       # runs something when the program quits
import random
import subprocess   # starts other programs
import time
from pathlib import Path

import requests     # talks to the server
import sounddevice  # plays sound on your speakers

from expressions import clean_tags

# ---------- Settings you can change ----------
VOICE_SAMPLE = "voices/my_voice.wav"  # the sample sound file that Breeze uses to copy the voice
VOICE_SAMPLE_TEXT = ""  # type the exact words spoken in your sample here
# No sample? Leave VOICE_SAMPLE_TEXT empty. Breeze then invents a voice from this description:
VOICE_DESCRIPTION = "A friendly young adult voice, warm and clear."
NORMAL_CFG = 1.0    # how hard she follows the mood. 1.0 is the most natural and the fastest
STRONG_CFG = 2.3    # used for sounds like [laugh] and for strong feelings. Above 3 sounds harsh
# ---------------------------------------------

HERE = Path(__file__).resolve().parent
BREEZE = HERE / "models" / "breeze"
SERVER = BREEZE / "app" / "breeze-tts-2-v0.1.7-windows-x64-vulkan" / "breeze-server.exe"
MODEL = BREEZE / "breeze-tts-2-q8_0.gguf"
SAMPLE_FILE = HERE / VOICE_SAMPLE
VOICES_DIR = HERE / "voices" / "breeze"
LOG_FILE = BREEZE / "server.log"
URL = "http://127.0.0.1:8137"   # 127.0.0.1 means "only this PC"
SAMPLE_RATE = 24000             # sound samples per second
START_LIMIT = 120               # give up if the server isn't ready after this many seconds


def server_is_ready():
    try:
        return requests.get(URL + "/health", timeout=2).ok
    except requests.RequestException:
        return False


def start_server():
    """Start Breeze, unless it is already running."""
    if server_is_ready():
        return

    print("Loading her voice, about 40 seconds...", flush=True)
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    command = [
        str(SERVER), str(MODEL),
        "--host", "127.0.0.1", "--port", "8137", "--ws-port", "-1",
        "--voices-dir", str(VOICES_DIR),
    ]
    with open(LOG_FILE, "w") as log:
        server = subprocess.Popen(command, stdout=log, stderr=log, stdin=subprocess.DEVNULL)
    atexit.register(server.terminate)  # stop Breeze when this program quits

    start = time.time()
    while not server_is_ready():
        if server.poll() is not None:
            raise RuntimeError(f"Breeze stopped while starting. Look in {LOG_FILE}")
        if time.time() - start > START_LIMIT:
            server.terminate()
            raise RuntimeError(f"Breeze was not ready after {START_LIMIT} seconds. Look in {LOG_FILE}")
        time.sleep(0.5)


def saved_voices():
    """The names of all the voices saved in voices/breeze."""
    return sorted(file.stem for file in VOICES_DIR.glob("*.breeze"))


def fix_tags(text):
    """Breeze wants (laugh) instead of [laugh]. It decides for itself how each sound is made."""
    return " ".join(clean_tags(text).split())


def expression_to_instruction(expression):
    """Turn the face sliders into a sentence that tells Breeze how to speak."""
    face = expression or {}
    smile = face.get("smile", 0)
    eyes = face.get("eyes_open", 5)

    # The first line that fits wins.
    if face.get("brows_angry", 0) >= 5:
        tone = "an annoyed, angry"
    elif face.get("blush", 0) >= 6:
        tone = "a shy, flustered"
    elif face.get("frown", 0) >= 5:
        tone = "a sad, quiet"
    elif face.get("brows_worried", 0) >= 6:
        tone = "a worried, nervous"
    elif smile >= 9:
        tone = "a very excited, energetic"
    elif eyes >= 9:
        tone = "a surprised, amazed"
    elif smile >= 7:
        tone = "a cheerful, playful"
    elif eyes <= 3:
        tone = "a sleepy, relaxed"
    elif face.get("head_tilt", 0) >= 6:
        tone = "a curious, interested"
    elif smile >= 5:
        tone = "a warm, caring"
    else:
        return "Speak naturally, like talking to a close friend."
    return f"Speak in {tone} tone."


def get_sound(text, instruction, cfg, voice=None, sample=None, seed=None):
    """Ask Breeze to say something. Gives back pieces of sound as they arrive."""
    form = {
        "text": text,
        "instruction": instruction,
        "cfg_scale": cfg,
        "seed": seed or 42,  
    }
    files = None
    if voice:
        form["voice_id"] = voice
    if sample:
        form["ref_text"] = VOICE_SAMPLE_TEXT
        files = {"ref_audio": ("sample.wav", sample)}

    # 409 means "busy". Wait a second and ask again, up to 5 times.
    for attempt in range(5):
        reply = requests.post(URL + "/v1/audio/speech", data=form, files=files, stream=True, timeout=60)
        if reply.status_code != 409:
            break
        reply.close()
        time.sleep(1)

    with reply:
        if reply.status_code == 404:
            names = ", ".join(saved_voices()) or "none yet"
            raise RuntimeError(f'There is no voice called "{voice}". Saved voices: {names}')
        if not reply.ok:
            raise RuntimeError(f"Breeze said: {reply.status_code} {reply.text}")

        # Each sound sample is 2 bytes. If a piece ends in the middle of one, keep the odd byte for later.
        leftover = b""
        for piece in reply.iter_content(None):
            piece = leftover + piece
            even = len(piece) - len(piece) % 2
            leftover = piece[even:]
            if even:
                yield piece[:even]


def play(pieces):
    """Play the sound while it is still being made. Returns when she has finished."""
    with sounddevice.RawOutputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16") as speaker:
        waiting = b""
        started = False
        for piece in pieces:
            waiting += piece
            # Collect half a second before starting, so the sound doesn't stutter.
            if started or len(waiting) >= SAMPLE_RATE * 2 * 0.5:
                started = True
                speaker.write(waiting)
                waiting = b""
        speaker.write(waiting)
        speaker.stop()  # waits for the last bit to finish playing


def sample_is_ready():
    return SAMPLE_FILE.exists() and VOICE_SAMPLE_TEXT.strip() != ""


def speak(text, expression=None):
    """Say the text out loud, with the feeling the sliders show."""
    text = fix_tags(text)
    if text == "":
        return  # nothing to say

    has_sound = "(" in text
    face = expression or {}
    strong_feeling = max(face.values(), default=0) >= 9
    cfg = STRONG_CFG if has_sound or strong_feeling else NORMAL_CFG

    instruction = expression_to_instruction(expression)

    try:
        if sample_is_ready():
            sound = get_sound(text, instruction, cfg, sample=SAMPLE_FILE.read_bytes())
        else:
            # The same seed every time helps the invented voice stay similar.
            sound = get_sound(text, VOICE_DESCRIPTION + " " + instruction, cfg, seed=7)
        play(sound)
    except Exception as error:  # a voice problem should never end the chat
        print(f"(Her voice didn't work: {error})")


if SAMPLE_FILE.exists() and not sample_is_ready():
    print("Fill in VOICE_SAMPLE_TEXT in voice.py with the words spoken in your sample. Until then she uses VOICE_DESCRIPTION.")

# This runs when chat.py imports this file. If it fails, you can still chat by text.
try:
    start_server()
except Exception as error:
    print(f"(Her voice didn't start: {error})")


if __name__ == "__main__":
    from expressions import split_reply  # turns the [mood] into sliders

    test_lines = [
        "[happy] Hey, you're back! How was your day?",
        "[excited] Wait, seriously?! [gasp] That's awesome!",
        "[curious] Hmm, let me think about that for a second... [sigh] okay, I've got an idea.",
        "[playful] Oh, come on, you know I'm right! [chuckle]",
        "[caring] Aw, don't worry, we'll figure it out together.",
        "[annoyed] Ugh, really? Again? [groan] Fine, let's fix it.",
        "[sleepy] Goodnight! Get some rest, okay? Talk to you soon.",
    ]
    for line in test_lines:
        expression, words = split_reply(line)
        print(words)
        speak(words, expression)
