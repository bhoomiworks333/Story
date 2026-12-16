import numpy as np, soundfile as sf, espeakng_loader as e
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(e.get_library_path()); EspeakWrapper.set_data_path(e.get_data_path())
from kokoro import KPipeline
p = KPipeline(lang_code='h')
for i, t in enumerate(["और तब तक,", "मशीन,", "बस खड़ी."]):
    a = np.concatenate([r.audio.numpy() for r in p(t, voice='hm_psi', speed=1.05)])
    sf.write(f'/home/user/Story/nestiq-bandaa-vs-nestiq/vo/vo_04{"abc"[i]}.wav', a, 24000)
