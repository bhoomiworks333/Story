# NestIQ "Do plate, ek job": prompts for building the realistic shot in Blender

Use with the "12 words instead of make it realistic" guide: send the STARTING PROMPT, then the guide's 12 look prompts with the swaps listed at the bottom.

## Requirements
- A Windows or Mac computer with a graphics card (NVIDIA RTX 3060 / 8 GB or better). Without one, rendering takes hours.
- Blender 5.3 (free, blender.org).
- Claude Code with a paid Claude plan. In Claude Code: `/model opus` (Opus 5.6) and `/effort xhigh`.
- Time: about 1.5 to 2 hours of building and checking, then about 15 to 20 minutes of rendering.
- Deliver back: the MP4 (1080 x 1920, 30 fps, 8 s, NO text on it), plus the still of look 12. Text, NestIQ logo, music and the end card are added in the edit afterwards.

## Starting prompt

```text
Build a 3D scene in Blender using only Python code. No downloaded models, no image textures, no HDRIs. Everything must come from your own code.

THE SHOT
Inside a steel fabrication factory at golden hour. Two cutting tables stand side by side. On the LEFT table lie two steel plates end to end; on the RIGHT table lies one steel plate. All three plates carry cut parts. The camera starts low near the front of the tables and slowly cranes up and back, so by the end we look down at all three plates and can compare them. Vertical video, 1080 x 1920, 30 fps, 8 seconds.

HOW TO WORK
- Blender is here: PUT THE PATH TO YOUR BLENDER HERE
- Run it in the background: blender -b --factory-startup -P scene.py -- still 0
- Files: parts.py (the cut parts and plates), factory.py (the hall, tables, background), scene.py (camera, light, looks, rendering).
- Units are metres. X is right, Y is away from the camera, Z is up. Use the Eevee engine.
- scene.py needs two commands: "still N" renders one picture to stills/step-NN.png, and "video N" saves every frame as a PNG and then makes one MP4. N is the look, from 0 to 12.
- Build one switch for the look. I will add looks 1 to 12 later, one at a time. The plates, the factory, the camera and the frame of the still must never change between looks, and older looks must keep working.

THE PLATES AND PARTS
- Every plate: 3.0 m x 1.5 m, 12 mm thick, mild steel with mill scale, lying flat on the table slats. The long side runs along Y.
- The cuts are thin dark grooves (kerf) about 3 mm wide, cut right through the plate, so you can see the dark slats below through them. The parts stay in the plate where they were cut. Do not lift them out.
- The SAME list of parts is cut on both sides:
  - 6 flanges: outer diameter 400 mm, centre hole 170 mm, six bolt holes of 32 mm on a 290 mm circle.
  - 12 washers: outer diameter 100 mm, hole 40 mm.
  - 8 gussets: right triangles, 380 x 320 mm, one 30 mm hole near the right angle.
  - 6 brackets: rectangles 500 x 250 mm with two 40 x 20 mm slots.
- LEFT table (the usual way): each part sits in its own rectangle, in straight rows, with 40 to 60 mm gaps, nothing rotated, nothing inside a hole. This fills the first plate and about half of the second plate. The rest of the second plate is uncut.
- RIGHT table (NestIQ): the same parts nested tightly on one plate, 6 to 8 mm apart, gussets turned and paired into rectangles, and 6 of the washers placed inside the 170 mm centre holes of the flanges. Everything fits on the one plate, with a clean uncut strip at the far end.
- The three plates must look like the same steel from the same stack.

THE FACTORY
- A large steel hall, about 30 m long, 16 m wide, 8 m high, with a concrete floor, worn yellow safety lines, oil stains and a few shallow wet patches.
- Two cutting tables, each 3.4 m x 1.9 m frame, 0.8 m high, dark steel, with rusty vertical slats every 100 mm under the plate and a shallow water tray. A yellow gantry with a torch head is parked at the far end of each table.
- High windows along the left wall. Steel roof trusses. Hanging industrial lamps.
- In the background: stacks of steel plates on pallets, blue and red oil drums, gas cylinders on a trolley, a workbench, a forklift parked in shadow, hanging chains. No brand names or logos anywhere.
- Keep everything at least 2 m away from the camera path.

THE CAMERA
- Starts 1.1 m above the floor, 1.8 m in front of the near edge of the tables, between the two tables, looking along them at the plates. Ends 4.2 m above the floor, 1.2 m in front of the tables, looking down at about 55 degrees so all three plates are in frame. Ease in and out. Vertical field of view 50 degrees. A very small handheld wobble.
- For the still, pick the last frame, where all three plates are clearly visible.

LOOK 0: PLAIN
- Every material is one flat colour with roughness 0.9. No texture, no bump, no reflections. The kerf grooves are near black.
- Even white light plus one weak white sun without shadows. Plain light blue sky outside the windows, view transform Standard. No fog, no glow, no motion blur.
- It should look like a simple 3D model. Do not add any realism yet.

CHECK YOUR OWN WORK
- Render the plates alone from straight above and check: the part counts match on both sides, the left needs about 1.5 plates, the right fits on one, and no parts overlap.
- Then render "still 0", look at it, and fix anything that floats, overlaps or blocks the view.
- After every later prompt do the same: render the still for the new look, compare it with the one before, fix what is wrong, and show me the picture.

Stop after look 0 and show me the picture.
```

## The guide's 12 look prompts: what to swap
Send them in order, unchanged except for these names:
1. Procedural textures: "road" -> "concrete floor", "walls" -> "steel plates and table frames", "truck" -> "gantries". Add: mill scale on the plates, a thin rusty bloom near the kerf edges.
2. Normal map: "truck paint" -> "plates", "road and sand" -> "concrete floor".
3. Roughness: "truck paint" -> "plates (0.35 clean, 0.7 dusty)", "puddles" -> "wet patches on the floor".
4. Golden hour sun: the sun comes through the high LEFT windows, 18 degrees above the horizon, so long beams cross the tables.
5. Soft shadows: "flags, poles, wires and cactus" -> "roof trusses, window frames, chains and gantries".
6. Ambient occlusion: "truck bed and wheel arches" -> "the kerf grooves, under the tables, between the slats".
7. Subsurface scattering: skip it (nothing thin and see-through here), or use it on a plastic strip curtain at a side door.
8. Reflections: "puddles" -> "wet patches and oil stains on the floor"; "chrome bumper" -> "steel plate surface and the gantry rails".
9. Volumetric fog: "dust haze inside the hall"; the window beams must be clearly visible over the tables. The plates must stay clear.
10. Bloom: "tail lamps" -> "hanging lamps"; "wall lanterns" -> "the small green status light on each gantry".
11. Motion blur: shutter 0.3. There are no wheels; only the camera moves.
12. ACES tone mapping: unchanged.
Last prompt (render the video): unchanged.
