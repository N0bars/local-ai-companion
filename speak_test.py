from kokoro_onnx import Kokoro   # the voice model's tool
import sounddevice               # plays sound on your speakers

kokoro = Kokoro("models/kokoro/kokoro-v1.0.onnx", "models/kokoro/voices-v1.0.bin")
samples, sample_rate = kokoro.create("Good Afternoon!", voice="af_bella", speed=1.0, lang="en-us")

sounddevice.play(samples, sample_rate)
sounddevice.wait()