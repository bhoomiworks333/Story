# NestIQ Reel 04: "Offcut kahan gaya?" (~33 sec)

The angle is sheet waste, proved with two features shown in reel 03: offcuts used first, and AI review saving a plate.
It doesn't use the 41% website-demo figure or "half the price of scrap", and true shape isn't the hero.
The look is the same as reel 03 (see `README.md`): blueprint grid, line art, stamp labels, Roman Hinglish word-by-word captions.

VO column: Devanagari for the TTS tool, English words in Latin script. Caption column: Roman, as in reel 03. Pause at every "/".

| # | Time | Beat | Voiceover (AI) | Caption (keyword in caps = highlight) | Animation |
|---|---|---|---|---|---|
| 1 | 0–3 s | Hook | "पिछले job का offcut, / अभी कहाँ है?" | "Pichle job ka OFFCUT... abhi KAHAN hai?" | Line-art L-shaped offcut drops on frame 0. Stamp: "OFFCUT?" (orange outline) |
| 2 | 3–6 s | Truth | "Rack में पड़ा है. / या scrap में गया." | "RACK mein pada hai. Ya SCRAP mein gaya." | Offcut slides onto a rack with others, then one tips into a scrap bin. Red stamp: "SCRAP" |
| 3 | 6–9 s | Cost | "और नए job के लिए, / नई sheet काट दी." | "Aur naye job ke liye... NAYI SHEET kaat di." | Fresh full sheet slams onto the machine bed. Small ₹ tag on it |
| 4 | 9–11 s | Turn | "अब ये देखो. / नेस्ट आई क्यू." | "Ab yeh dekho. NESTIQ." | Logo, same as reel 03 |
| 5 | 11–16 s | Feature 1 | "पहले offcut. / Stock के बचे pieces पे / parts पहले nest होते हैं." | "Pehle OFFCUT. Stock ke bache pieces pe... parts PEHLE nest." | Real UI card: Remnants panel, "Fill first: Remnants" box-highlighted. Then the offcut shapes from beat 2 fill with orange parts |
| 6 | 16–18 s | Feature 2 | "फिर AI review." | "Phir AI REVIEW." | Stamp "02 AI REVIEW" (blue). UI card: AI review panel |
| 7 | 18–23 s | Proof | "एक demo job में, / आखिरी plate / सिर्फ 37% भरी थी." | "Ek demo job mein... AAKHRI plate sirf 37% bhari thi." | Plate row, last plate mostly empty, "37%" counter in red. Footnote: "* demo job" |
| 8 | 23–26 s | Payoff | "टेल को री-पैक करो... / एक पूरी प्लेट, बच सकती है." | "Tail RE-PACK karo... ek POORI PLATE bach sakti hai." | Last plate's parts slide into gaps of the earlier plates. Empty plate lifts away, green stamp "−1 PLATE", counter 26 → 25 PLATES. Low thud |
| 9 | 26–29 s | Human outcome | "कम नई sheet. / कम scrap." | "KAM nayi sheet. KAM scrap." | Rack of offcuts empties into finished parts, scrap bin stays empty |
| 10 | 29–33 s | Offer + CTA | "हर महीने 15 nest free. / नेस्ट आई क्यू डॉट एस आई पे try करो." | "Har mahine 15 nest FREE. NESTIQ.SI pe TRY karo." | End card exactly as in reel 03 (15 NESTS / MONTH FREE, nestiq.si typed, Try free / Book demo). Disclaimer: "*Example figures. Results vary by job." |

Footer on every frame: `NESTIQ | DWG: REEL-04 | SCALE 1:1`.

## Claims and their source

| Claim | Source | Status |
|---|---|---|
| Offcuts / remnants used first | Reel 03 UI: Remnants panel, "Fill first: Remnants" | Shown in product |
| AI review: last plate only 37% used, one plate can be saved by re-packing the tail | Reel 03 UI: AI review panel text | Shown in product, but the UI says **"can be saved"**, not "saved". Confirm the final result before saying "bach gayi" (beat 8) |
| 15 nests a month free, nestiq.si | Reel 03 end card | Confirmed as of reel 03 |

**Don't show** the "estimated minimum 17 plates" against 26 from the same screen. It makes viewers ask why only one plate was saved and not nine.

## Built version (`reel04/`, rendered to `output/nestiq_reel04_offcut.mp4`)

- 1080x1920, 30 fps, 38.7 s, H.264 + AAC, -15.4 LUFS, true peak -2.5 dBTP.
- Beat 8 uses **"bach sakti hai"** ("can be saved"), matching the app's own wording. Change it only once the saving is confirmed.
- Beat 1's stamps: OFFCUT? / KAHAN? / RACK?, the reel-03 three-stamp hook pattern.
- Voice: reel 03's narrator, cloned with Chatterbox Multilingual (MIT licence) from 11 s of reel 03 (`vo_clone.py`). Each line is the best of 3-4 takes, scored on words heard by Whisper, voice similarity to reel 03 (0.83-0.94; reel 03 against itself scores 0.95) and length. Chatterbox adds an inaudible AI watermark to its audio.
- Music: soft original bed synthesised in `audio.py` (96 BPM, Fmaj7-G-Em7-Am), about 16 dB under the voice, ducked while speaking. Reel 03's file itself has no music.
- The AI-review line now says "फिर, ए आई रिव्यू" and the re-pack line "आख़िरी पार्ट्स री-पैक करो" ("tail" was garbled by the voice).

Rebuild:
```bash
cd nestiq/reel04
python3 vo_clone.py REF.wav 3        # reel-03 voice (needs chatterbox-tts, faster-whisper, librosa)
python3 timing.py                    # trims takes, writes timing.js
python3 snap.py /tmp/snap 1 9.6 19.5 25                       # spot-check frames
python3 render.py /tmp/frames 4                               # frames + sound + MP4
```
Change words in `lines.json`, rerun `vo.py`, and every caption, stamp and sound re-times itself.
