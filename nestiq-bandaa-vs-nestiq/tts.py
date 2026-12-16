import sys, json, numpy as np, soundfile as sf, espeakng_loader as e
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(e.get_library_path()); EspeakWrapper.set_data_path(e.get_data_path())
from kokoro import KPipeline
out, voice, speed = sys.argv[1], sys.argv[2], float(sys.argv[3])
LINES = [
 "शीट मेटल का काम है?",
 "तो सोचो, ग्यारह सौ दस पीसेज़ की नेस्टिंग, कितनी देर में होगी?",
 "एक बंदा, कैड खोलेगा, एक-एक पार्ट घुमाएगा.",
 "घंटे निकल जाएंगे. शायद दिन भी.",
 "और तब तक, मशीन, बस खड़ी.",
 "अब ये देखो,",
 "एक सौ तीन पार्ट टाइप्स, ग्यारह सौ दस पीसेज़, नेस्ट, आई, क्यू, में.",
 "ट्रू शेप पे नेस्टिंग, सिर्फ़ एक मिनट, आठ सेकंड में.",
 "फाइल तैयार, सीधा मशीन पे.",
 "और आपका बंदा, अब नेस्टिंग नहीं, प्रॉडक्शन, सँभालेगा.",
 "हर महीने, पंद्रह नेस्ट, फ्री. कमेंट में लिखो, नेस्ट.",
]
p = KPipeline(lang_code='h')
durs = []
for i, t in enumerate(LINES):
    a = np.concatenate([r.audio.numpy() for r in p(t, voice=voice, speed=speed)])
    sf.write(f'{out}/vo_{i:02d}.wav', a, 24000); durs.append(len(a) / 24000)
json.dump(durs, open(f'{out}/durs.json', 'w'))
print([round(d, 2) for d in durs], round(sum(durs), 2))
