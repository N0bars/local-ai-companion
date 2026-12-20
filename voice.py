import torch                                          # runs the voice model (on the graphics card if it can)
import sounddevice                                    # plays sound on your speakers
from chatterbox.tts_turbo import ChatterboxTurboTTS   # the voice model's tool (the fast "Turbo" version)

# How to go back to the original Chatterbox (slower, but has an "exaggeration" dial):
#   1. Change the import to:  from chatterbox.tts import ChatterboxTTS
#   2. Load it with:          model = ChatterboxTTS.from_pretrained(device=device)
#   3. In speak(), call:      model.generate(text, exaggeration=..., cfg_weight=...)
#   (Your older version of this file is in git: commit fb290ff.)

# Load the voice model once, when this file starts. Use the graphics card ("cuda") if there is one.
# The first time, this downloads the model (a few GB).
device = "cuda" if torch.cuda.is_available() else "cpu"
model = ChatterboxTurboTTS.from_pretrained(device=device)
model.prepare_conditionals("voices/CustomAIVoice2.wav")  # the voice Yuri copies


def emotion_to_temperature(expression):
    """Turn the face sliders into one voice setting: temperature.

    Turbo has no "exaggeration" dial. Temperature is the closest thing:
    low = calm and steady, high = livelier and more varied.
    """
    if expression is None:
        return 0.75  # no feelings given: a normal voice

    # How strong is the feeling right now? Take the biggest slider (0 to 10).
    # eyes_open rests at 5, so we measure how far it is from 5.
    intensity = max(
        expression["smile"],
        expression["frown"],
        expression["brows_angry"],
        expression["brows_worried"],
        expression["blush"],
        abs(expression["eyes_open"] - 5) * 2,
    )

    # Calm = 0.7, very strong feelings = up to 0.9.
    temperature = 0.7 + intensity * 0.02

    # Keep it inside safe limits (too high makes odd sounds).
    temperature = min(max(temperature, 0.7), 0.9)
    return temperature


def speak(text, expression=None):
    """Say the text out loud, with as much emotion as the sliders show.

    Sound tags like [laugh] or [chuckle] inside the text are kept: Turbo plays them as sounds.
    """
    if text.strip() == "":
        return  # nothing to say

    temperature = emotion_to_temperature(expression)
    wav = model.generate(text, temperature=temperature)

    # The model gives back a tensor. Turn it into plain numbers the speakers can play.
    samples = wav.squeeze(0).cpu().numpy()
    sounddevice.play(samples, model.sr)
    sounddevice.wait()  # wait until she finishes talking


# A small test. It runs only when you start this file directly.
if __name__ == "__main__":
    happy = {"smile": 9, "frown": 0, "eyes_open": 8, "brows_angry": 0,
             "brows_worried": 0, "blush": 4, "head_tilt": 2, "lean_in": 6}
    sad = {"smile": 0, "frown": 7, "eyes_open": 3, "brows_angry": 0,
           "brows_worried": 8, "blush": 0, "head_tilt": 4, "lean_in": 1}
    speak("Oh wow, you came back! [laugh] I missed you so much!", happy)
    speak("Oh... you have to leave already? I'll miss you.", sad)
