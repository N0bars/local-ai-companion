# Makes a new voice from a description and saves it, so she always sounds like the same person.
# Use it like this:
#   .venv\Scripts\python.exe make_voice.py NAME "DESCRIPTION"

import re
import sys
import wave

import voice  # this also starts Breeze

# She reads this once to create the voice. It is plain on purpose, and takes about 10 seconds.
SCRIPT = ("The morning train was almost empty, so I took a seat by the window. "
          "Outside, the fields went by slowly, and the sky turned from grey to a pale blue.")
SAMPLE = "Hey, I was just thinking about you. So, what do you want to do today?"


def save_wav(file, sound):
    file.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(file), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(voice.SAMPLE_RATE)
        wav.writeframes(sound)


def make_voice(name, description):
    # 1. Breeze invents a voice that fits the description and reads the script.
    print("Making the voice...")
    clip = b"".join(voice.get_sound(SCRIPT, description, 2.0))
    clip_file = voice.VOICES_DIR / "clips" / f"{name}.wav"
    save_wav(clip_file, clip)

    # 2. Save that clip as a voice, so it stays the same from now on.
    with open(clip_file, "rb") as file:
        reply = voice.requests.post(
            voice.URL + "/v1/voices",
            files={"ref_audio": file},
            data={"ref_text": SCRIPT, "name": name, "description": description},
            timeout=60,
        )
    if not reply.ok:
        sys.exit(f"Breeze could not save the voice: {reply.text}")

    # 3. Say something with the new voice, save it and play it.
    sound = b"".join(voice.get_sound(SAMPLE, "Speak naturally, like talking to a close friend.", voice.NORMAL_CFG, name))
    sample_file = voice.VOICES_DIR / "samples" / f"{name}.wav"
    save_wav(sample_file, sound)
    print(f"Saved. Sample: {sample_file}")
    voice.play([sound])
    print("To use it, open voice.py and write:")
    print(f'VOICE_SAMPLE = "voices/breeze/clips/{name}.wav"')
    print(f'VOICE_SAMPLE_TEXT = "{SCRIPT}"')


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('Use it like this: .venv\\Scripts\\python.exe make_voice.py NAME "DESCRIPTION"')
    name, description = sys.argv[1], sys.argv[2]
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name):
        sys.exit("The name can only have letters, numbers, - and _ (no spaces).")
    if name in voice.saved_voices():
        sys.exit(f'There is already a voice called "{name}". Pick another name.')
    make_voice(name, description)
