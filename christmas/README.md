# Christmas profile reel (16 s, 1080x1920, 30 fps)
1. `python3 cutouts.py <dir with 1..6.webp>` builds `assets/`
2. `node render.js frames <dir>` renders frames (`snap <dir> t1 t2` for stills)
3. `python3 audio.py fx.wav` synthesises the sound effects
4. Mux with ffmpeg into `output/christmas_profile_reel.mp4`
