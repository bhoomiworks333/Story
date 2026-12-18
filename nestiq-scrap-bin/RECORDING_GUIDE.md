# Recording NestIQ screens for the "Scrap bin" reel

**Who does what:** you record the screen, and Claude in Chrome drives the app.
Claude in Chrome can't produce a proper video file, so the screen recorder has to be yours.

## 1. Before you start (2 minutes)

- **Screen recorder:**
  - Windows: Win + Alt + R (Xbox Game Bar), or OBS.
  - Mac: Cmd + Shift + 5, then "Record Selected Portion" around the browser window.
  - Use 30 fps and the highest quality.
- **Browser window:** about 1400 × 900, with browser zoom at **125%** so the text is big enough after I crop to vertical.
  Hide the bookmarks bar (Ctrl/Cmd + Shift + B). Close other tabs.
- **Privacy:** make sure no customer names, emails or prices show on screen. Use the demo job below, or a job you're OK showing.
- **Plan limit:** the demo job is 162 pieces, so it needs Pro or a trial. The Free plan stops at 100 parts.
- **Demo job file:** `nestiq-scrap-bin/demo-job/nestiq_demo_holes.zip`. It has 8 part types, and the big parts have big holes so the small parts visibly go inside them.

| Part | Qty |
|---|---|
| FLANGE_RING_D600 | 6 |
| FRAME_PLATE_700x500 | 4 |
| SPROCKET_D560 | 4 |
| L_BRACKET_900 | 8 |
| WASHER_D120 | 40 |
| GUSSET_150 | 40 |
| TAB_160x80 | 30 |
| HEX_SPACER_90 | 30 |

## 2. Shots I need (record each as a separate clip)

| Clip | What to show | Length | Used for |
|---|---|---|---|
| A | Project with parts imported: the parts list with quantities | 5 s | "NestIQ" intro |
| B | Settings panel with **"Use waste inside cutouts" turned ON** | 4 s | holes beat |
| C | Click **Run all nests**, then the live canvas filling and improving. Don't touch anything | 15–20 s | "asli shape pe" |
| D | Zoom into one big ring or sprocket with small parts **inside its hole**. Hold still for 3 s | 6 s | "holes ke andar" |
| E | Results: sheets count and utilization | 5 s | proof |
| F | Export menu open (DXF, G-code, PDF), then open the PDF report | 6 s | ending |

Start recording **before** each clip's first action and stop **2 seconds after** the last one. Extra time at the edges is fine; I trim it.

## 3. Paste this into Claude in Chrome

Log in to NestIQ yourself first, then paste:

```
You are helping me record a product demo of NestIQ (I am logged in). I am screen-recording separately.
Move slowly and wait 2 seconds after every click so the recording is clear. Do not open other tabs.
Before each step below, STOP and tell me "Ready for clip X". Wait until I reply "go" before doing it.

Clip A: Create a new project named "Demo – Flanges and brackets". Material: Steel plate, 3 mm, laser.
Upload the ZIP file I will select (nestiq_demo_holes.zip). Set quantities:
FLANGE_RING_D600 6, FRAME_PLATE_700x500 4, SPROCKET_D560 4, L_BRACKET_900 8,
WASHER_D120 40, GUSSET_150 40, TAB_160x80 30, HEX_SPACER_90 30.
Then scroll the parts list slowly from top to bottom once.

Clip B: Open the sheet settings. Sheet 1500 x 3000 mm, kerf 0.3 mm, spacing 4 mm.
Make sure "Use waste inside cutouts" is ON. Hover over that setting for 2 seconds.

Clip C: Choose the Balanced search mode and click "Run all nests".
Do not click anything until the nest finishes. Then wait 3 more seconds.

Clip D: Zoom into one of the big rings or sprockets that has small parts nested inside its hole.
Center it on screen and hold still for 3 seconds.

Clip E: Zoom out to show all sheets, then show the results panel (sheets used and utilization). Hold 3 seconds.

Clip F: Open the Export menu and hold 2 seconds so DXF, G-code and PDF are visible.
Then export the PDF job report and open it. Hold 3 seconds.

If any button or setting has a different name, tell me what you see instead of guessing.
```

## 4. Send me

- The clips (MP4 or MOV). Names like `A.mp4` … `F.mp4` help, but any names work.
- Your ElevenLabs voice file.
- Optional: the YouTube demo MP4 from YouTube Studio.

If the results screen shows real numbers for this job (sheets and utilization), tell me. I'll only put on screen what the recording shows, and nothing invented.
