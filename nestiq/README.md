# NestIQ reels (separate product from the AlfaStack founder story)

This repo holds two unrelated projects:

| Folder | What | Style |
|---|---|---|
| `animation/`, `output/`, `pre-production.md` | **AlfaStack founder story** (Prashant). Paper-cut, crayon, warm. | Story / brand film |
| `nestiq/` | **NestIQ** nesting software reels for CNC / laser / plasma shops. | Product reels, blueprint line-art |

Don't mix the two visual systems.

## Reference: Reel 03 "CNC" (`reference/reel-03-cnc.mp4`)

1080x1920, 30 fps, 47.3 s. Contact sheets (1 frame/sec) in `reference/`.

### Beat structure (what is actually on screen)

| Time | Beat | Caption (Roman Hinglish, word-by-word highlight) |
|---|---|---|
| 0–4 s | Callout: CNC? / LASER? / PLASMA? stamps over a line-art machine cutting | "CNC LASER ya PLASMA machine chalate ho?" |
| 4–7 s | Question | "Toh ek SAWAAL. Nesting KAUN karta hai?" |
| 7–10 s | Problem: worker at CAD desk, labels "1 BANDA", "CAD", "HAATH SE" | "Ek BANDA... CAD mein, HAATH se." |
| 10–13 s | Proof: DAY 1 → DAY 2, big red "2 DIN", footnote "example: one project, nested by hand" | "Hamare ek project mein... DO DIN lag gaye." |
| 13–16 s | Consequence: clock spins, "MACHINE KHADI" stamp, red light | "Aur tab tak... machine KHADI rehti hai." |
| 16–18 s | Turn: NestIQ logo | "Ab yeh dekho. NESTIQ." |
| 18–24 s | Real UI screen: counters 103 part types, 1,110 pieces, timer 1:08 | "103 part types. 1110 pieces. Sab NEST... sirf EK MINUTE AATH SECOND mein!" |
| 24–35 s | 4 numbered features: 01 TRUE SHAPE, 02 OFFCUT PEHLE, 03 AI REVIEW, 04 FASTCAM TXT | "TRUE SHAPE pe nesting. Pichle job ke OFFCUT... PEHLE USE. AI REVIEW... aur BETTER layout dhoondhta hai. Aur FASTCAM ki TXT file... LEAD-IN ke saath." |
| 35–40 s | Machine cutting, "SEEDHA MACHINE PE", then banda moves from CAD to machine, "NESTING → NESTIQ", "PRODUCTION" | "SEEDHA machine pe. Aur aapka BANDA? Ab nesting NAHI... PRODUCTION sambhaale." |
| 40–47 s | Offer + CTA: logo, "15 NESTS / MONTH FREE", nestiq.si typed, buttons Try free / Book demo | "Har mahine 15 nest FREE. NESTIQ.SI pe TRY karo." |

Footer on every frame: `NESTIQ | DWG: REEL-03 | SCALE 1:1`. Disclaimer on the end card: `*Example figures. Results vary by job.`

### Visual system (the real one)

- Light background with a faint blueprint grid. **Not** a dark background.
- Black line-art machines and people. The worker has a yellow hard hat and a green shirt.
- Stamp labels: black box with white text, orange outline, blue outline, red fill ("MACHINE KHADI"), green fill.
- Colours: black, orange (#f05a28-ish), blue, green (brand), yellow (highlights and the "15" badge), red for bad news.
- Mono font for headers ("Ek sawaal.", "1 PROJECT", "SEEDHA MACHINE PE"). Heavy grotesk for stamps.
- Captions at the bottom, Roman Hinglish, one word lit at a time with a coloured marker highlight on keywords. No white caption box.
- Real product UI screenshots in a tilted, shadowed card for the proof section.
- Transition: an orange paper-tear / scratch line sweeps diagonally.

### Product facts shown in the reel (verified on screen, as of this reel)

- Demo job: 103 part types, 1,110 pieces, nested in 1:08. Result: 55% yield, 46 plates.
- Features: true-shape nesting; remnants / offcuts from earlier jobs used first; AI review that compares against an estimated minimum plate count and re-packs (UI text: "One 16 mm group of 26 plates against an estimated minimum of 17; the last plate is only 37% used, so one full plate can be saved by re-packing the tail"); FastCAM TXT export with lead-in / lead-out, torch codes M07/M08, cut order inside-to-outside.
- Offer: 15 nests a month free. URL: nestiq.si. CTAs: Try free, Book demo.
- "2 din" (hand nesting) is labelled as one example project.

### Rules for later reels, learned from this one

- Each reel's yield claims must agree with what earlier reels showed. Reel 03 shows NestIQ at 55% yield, so don't call 41% "more than half wasted" as if it were unusually bad.
- True shape is already feature 01 in reel 03. Don't make it the hero of the next reel.
- The sheet-waste angle has its strongest proof in the product's own features: **offcut reuse** and **AI review saving a plate**.
