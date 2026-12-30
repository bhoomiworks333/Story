# NestIQ "Do plate, ek job": one message to paste into Claude Code

Open Claude Code ON THE MAC (the desktop app or the terminal, not claude.ai in the browser) in an empty folder. Type `/model opus` and `/effort xhigh`. Put your Blender path in the line marked below, then paste everything in the box as one message.

```text
Build a 3D scene in Blender using only Python code. No downloaded models, no image textures, no HDRIs. Everything must come from your own code.

THE SHOT
Inside a steel fabrication factory at golden hour. Two cutting tables stand side by side. On the LEFT table lie two steel plates end to end; on the RIGHT table lies one steel plate. All three plates carry cut parts. The camera starts low near the front of the tables and slowly cranes up and back, so by the end we look down at all three plates and can compare them. Vertical video, 1080 x 1920, 30 fps, 8 seconds.

HOW TO WORK
- Blender is here: PUT THE PATH TO YOUR BLENDER HERE
- Run it in the background: blender -b --factory-startup -P scene.py -- still 0
- Files: parts.py (the cut parts and plates), factory.py (the hall, tables, background), scene.py (camera, light, looks, rendering).
- Units are metres. X is right, Y is away from the camera, Z is up. Use the Eevee engine.
- scene.py needs two commands: "still" renders one picture to stills/final.png, and "video" saves every frame as a PNG to frames/ and then makes one MP4.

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

THE LOOK (make it photoreal, all of these together)
1. Procedural textures only (Noise, Voronoi, Brick nodes, no image files): concrete floor with stains, cracks and oil; plates with mill scale, faint scratches and a thin rusty bloom along the kerf edges; rusty slats; worn yellow paint on the gantries; dust thickest near the ground.
2. Bump from the same noise on every material, subtle: plates strength 0.3, floor 0.8, walls 0.6.
3. Roughness driven by the dirt mask: plates 0.35 clean to 0.7 dusty, gantry paint 0.4, rails 0.2, wet floor patches 0.05, dry concrete 0.85 to 0.97.
4. One warm low Sun through the high LEFT windows, 18 degrees above the horizon, colour (1.0, 0.56, 0.26), strength 9.5. Sky Texture (multiple scattering) for the world, sun disc off, strength 0.12. View transform AgX, exposure -0.25.
5. Soft shadows: sun angle 0.57 degrees, 2 shadow rays, 8 shadow steps, large shadow pool. Window frames, trusses, chains and gantries throw long shadows across the floor and tables.
6. Eevee ray tracing, Fast GI, Ambient Occlusion 2 m: the kerf grooves, under the tables and between the slats get properly dark.
7. Reflections: Screen Trace at full resolution for roughness up to 0.45. Wet patches and oil stains mirror the windows and lamps. Put a sphere light probe over the tables.
8. Volumetric fog inside the hall: Principled Volume, colour (1.0, 0.70, 0.45), anisotropy 0.6, density 0.004 per metre near the floor, thinning upwards, soft noise patches, volumetric shadows on. The window beams must be clearly visible over the tables, and the plates must stay clear.
9. Bloom: hanging lamps emission 18, small green status light on each gantry emission 8. Compositor Glare node, Bloom, threshold 3.0, strength 1.0, size 0.4, clamp 200. Only lamps and sun glints glow.
10. Motion blur on, shutter 0.3. Only the camera moves.
11. Colour: ACES 2.0, exposure 0.10, done in the compositor with a Convert to Display node and the scene view transform set to Raw. After ACES: red x 1.10, blue x 0.88, saturation +25 percent, a soft S-curve, slightly deeper shadows.

CHECK YOUR OWN WORK (do this, step by step, before rendering the video)
1. Build everything with plain flat colours first and render one still. Fix anything that floats, overlaps or blocks the view.
2. Render the plates alone from straight above and check: the part counts match on both sides, the left needs about 1.5 plates, the right fits on one, and no parts overlap. If the right side does not fit on one plate, tell me instead of faking it.
3. Add the look items 1 to 11 one or two at a time. After each, render the still, compare with the one before, and fix what got worse (too dark, too foggy, plastic-looking, missing shadows).
4. Show me the final still.
5. Then render the video: every frame at 1080 x 1920 to PNG files, so you can continue if something stops. Look at 8 frames spread over the video and fix anything that flickers or jumps. Join the frames into one MP4: H.264, 30 fps, high quality, no text on it. Tell me where the file is.
```
