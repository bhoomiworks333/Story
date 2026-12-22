# NestIQ "Scrap bin 2": ElevenLabs script

Same format as the scrap-bin reel (100k+ views): same structure, same 3D factory, same voice.
The changes: a question hook, the number per year instead of per month, and a new "buy at full price, sell by the kilo" line.

## Paste this into ElevenLabs

Use the same voice and settings as last time (Adam, Multilingual v2, stability 50, similarity 75), so both reels sound like one brand.

```
Aapki shop ka sabse mehenga dabba kaunsa hai? <break time="0.5s" /> Yeh. <break time="0.3s" /> Scrap bin. <break time="0.5s" />
Do sau sheets mahine wali shop mein, sirf saat percent better yield, matlab, saal ke, das lakh pachaas hazaar rupaye. <break time="0.5s" />
Kyonki haath se layout mein, parts rectangle maan ke lagte hain. Beech ki jagah? Seedha bin mein. <break time="0.3s" />
Aur bade part ke hole ke andar ka metal? Woh bhi, bin mein. <break time="0.4s" />
Steel aap poore daam pe khareedte ho. <break time="0.3s" /> Aur bechte ho, kabaadi ko, kilo ke bhaav. <break time="0.8s" />
Isliye humne banaya, Nest I Q. <break time="0.4s" />
Har part, uske asli shape pe. Aur chhote parts, bade parts ke holes ke andar. <break time="0.4s" />
Demo job mein, chhiyaasath parts. Do sheets ki jagah, <break time="0.3s" /> sirf ek sheet. <break time="0.5s" />
Haath se layout mein, ghante. Nest I Q mein, kuch seconds. <break time="0.5s" />
Free mein try karo. Comment karo, NEST.
```

Before you export, listen to these words. In the last take, Whisper heard them slightly off:
- **"sirf"** sounded like "surf". If it does again, try typing "sirrf".
- **"Kyonki"**: last time I wrote "Kyunki" and it sounded like "kinki", so this version uses "Kyonki".
- **"Nest I Q"**: should be read as "Nest I Q", not "nestik".

## What changes on screen vs the first reel

| Line | Voice | On screen |
|---|---|---|
| 1 | Sabse mehenga dabba kaunsa hai? Yeh. Scrap bin. | Camera moves through the factory and stops on the bin, with a big **?** chip that becomes "SCRAP BIN" |
| 2 | ...saal ke ₹10,50,000 | Pallet with 200 sheets, the 7% turning red, then the ₹ counter running to **₹10,50,000 / saal\*** |
| 3 | Rectangle maan ke... beech ki jagah bin mein | Same: bounding boxes, red gaps flying into the bin |
| 4 | Hole ke andar ka metal | Same: the slug from the ring's hole arcs into the bin |
| 5 | Poore daam pe khareedte ho... kilo ke bhaav | New: two chips, **"KHAREEDA: poore daam"** next to the steel rack and **"BECHA: kilo ke bhaav"** next to the kabaadi cart |
| 6 | Isliye humne banaya NestIQ | Same: NestIQ logo |
| 7 | Asli shape, holes ke andar | The coral nest (new recording, as in the loop) |
| 8 | Demo job, 2 → 1 sheet | Coral demo job, row by row → 1 sheet, "NOT NEEDED" stamp |
| 9 | Haath se ghante, NestIQ kuch seconds | Same: two cards |
| 10 | Comment karo NEST | Same end card |

## Where the claims come from

- **₹10,50,000 a year** = the ₹87,500 per month from NestIQ's ROI calculator example (200 sheets at ₹4,500, yield 65% → 72%) × 12. It's an example, not a promise. The small print on screen says so.
- **66 parts, 2 → 1 sheet**: the demo job on nestiq.si, labelled "DEMO JOB".
- **"Haath se ghante"**: you confirmed "hours" is real from your factories in the first reel.
- **"Steel poore daam pe, kabaadi ko kilo ke bhaav"**: generally true, and I give no ₹ per kilo figure, so nothing to prove.
