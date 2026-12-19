import torch                                # runs the voice model (on the graphics card if it can)
import sounddevice                          # plays sound on your speakers
from chatterbox.tts import ChatterboxTTS    # the voice model's tool

# Load the voice model once, when this file starts. Use the graphics card ("cuda") if there is one.
# The first time, this downloads the model (about 3 GB).
device = "cuda" if torch.cuda.is_available() else "cpu"
model = ChatterboxTTS.from_pretrained(device=device)


def emotion_to_settings(expression):
    """Turn the face sliders into two voice settings: exaggeration and cfg_weight."""
    if expression is None:
        return 0.5, 0.5  # no feelings given: a calm, normal voice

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

    # Stronger feeling = more emotion in the voice (0.4 calm, up to 1.0 very dramatic).
    exaggeration = 0.4 + intensity * 0.06
    # Lower cfg_weight = slower, more dramatic pacing. Never go below 0.3.
    cfg_weight = max(0.5 - intensity * 0.02, 0.3)
    return exaggeration, cfg_weight


def speak(text, expression=None):
    """Say the text out loud, with as much emotion as the sliders show."""
    if text.strip() == "":
        return  # nothing to say

    exaggeration, cfg_weight = emotion_to_settings(expression)
    wav = model.generate(text, exaggeration=exaggeration, cfg_weight=cfg_weight)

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
    speak("Oh wow, you came back! I missed you so much!", happy)
    speak("Oh... you have to leave already? I'll miss you.", sad)
