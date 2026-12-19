from kokoro_onnx import Kokoro   # the voice model's tool
import sounddevice               # plays sound on your speakers

kokoro = Kokoro("models/kokoro/kokoro-v1.0.onnx", "models/kokoro/voices-v1.0.bin")

def speak(text, voice="af_bella", speed=1.0, lang="en-us"):

    samples, sample_rate = kokoro.create(text, voice=voice, speed=speed, lang=lang)
    sounddevice.play(samples, sample_rate)
    sounddevice.wait()

if __name__ == "__main__":
    speak("Hi, I'm Yuri. Can you hear me?", voice="af_bella", speed=1.0, lang="en-us")