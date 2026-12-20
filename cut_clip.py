import soundfile

samples, sample_rate = soundfile.read("voices/CustomAIVoice1.wav")
start = 450      # second where the clean speech begins
length = 90    # how many seconds to keep
clip = samples[start * sample_rate : (start + length) * sample_rate]
soundfile.write("voices/yuri.wav", clip, sample_rate)