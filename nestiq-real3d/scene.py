# Realistic plasma-cutting table in a factory, built only from Python (no downloaded models, textures or HDRIs).
# usage: python scene.py still F [W H SAMPLES]   |   python scene.py video F0 F1 [W H SAMPLES]
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Euler
A = sys.argv[sys.argv.index('scene.py') + 1:] if 'scene.py' in sys.argv else sys.argv[1:]
MODE = A[0]; DIR = os.path.dirname(os.path.abspath(__file__))
FPS = 24; DUR = 6.0; NF = int(FPS * DUR)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; rnd = random.Random(7)

# ---------------- materials (procedural only) ----------------
def nodes(m): m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]; return nt
def mat_pbr(name, col, rough=.6, metal=0., noise_col=None, noise_scale=8., rough2=None, bump=.2, bump_scale=30., rust=0., emission=None, estr=0.):
    m = bpy.data.materials.new(name); nt = nodes(m); N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise_scale; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = .35; ramp.color_ramp.elements[1].position = .7
    ramp.color_ramp.elements[0].color = (*col, 1); ramp.color_ramp.elements[1].color = (*(noise_col or [c * .7 for c in col]), 1)
    if rust > 0:
        v = N.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value = noise_scale * .6; v.inputs['Detail'].default_value = 10; L.new(tc.outputs['Object'], v.inputs['Vector'])
        rr = N.new('ShaderNodeValToRGB'); L.new(v.outputs['Fac'], rr.inputs[0]); rr.color_ramp.elements[0].position = 1 - rust * .5; rr.color_ramp.elements[1].position = 1 - rust * .5 + .08
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(rr.outputs['Color'], mix.inputs['Factor']); L.new(ramp.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (.32, .13, .05, 1)
        L.new(mix.outputs[2], bs.inputs['Base Color'])
        rm = N.new('ShaderNodeMapRange'); L.new(rr.outputs['Color'], rm.inputs[0]); rm.inputs[3].default_value = rough; rm.inputs[4].default_value = .95; L.new(rm.outputs[0], bs.inputs['Roughness'])
    else:
        L.new(ramp.outputs['Color'], bs.inputs['Base Color'])
        rm = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'], rm.inputs[0]); rm.inputs[3].default_value = rough; rm.inputs[4].default_value = rough2 if rough2 is not None else min(1, rough + .2); L.new(rm.outputs[0], bs.inputs['Roughness'])
    bs.inputs['Metallic'].default_value = metal
    if bump > 0:
        bn = N.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = bump_scale; bn.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], bn.inputs['Vector'])
        b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .02; L.new(bn.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], bs.inputs['Normal'])
    if emission: bs.inputs['Emission Color'].default_value = (*emission, 1); bs.inputs['Emission Strength'].default_value = estr
    return m
def mat_emit(name, col, s):
    m = bpy.data.materials.new(name); nt = nodes(m); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s; nt.links.new(e.outputs[0], o.inputs[0]); return m
M_CONC = mat_pbr('concrete', (.42, .40, .37), .85, 0, (.30, .29, .27), 3, .97, .35, 60)
M_PLATE = mat_pbr('plate', (.20, .21, .23), .45, .85, (.13, .13, .14), 6, .8, .12, 80, rust=.25)
M_SLAT = mat_pbr('slat', (.18, .12, .09), .7, .6, (.08, .06, .05), 10, .95, .3, 50, rust=.8)
M_FRAME = mat_pbr('frame', (.10, .11, .12), .5, .5, (.06, .06, .07), 4, .8, .1)
M_YELLOW = mat_pbr('gantry', (.85, .55, .06), .38, 0, (.6, .38, .05), 5, .7, .08)
M_STEEL = mat_pbr('steel', (.55, .56, .58), .3, 1, (.4, .41, .42), 10, .55, .05)
M_KERF = mat_pbr('kerf', (.01, .01, .01), .9, 0, (.02, .015, .01), 20, 1, 0)
M_HOT = mat_emit('hot', (1., .38, .06), 40); M_WARM = mat_emit('warm', (1., .22, .03), 6)
M_SPARK = mat_emit('spark', (1., .55, .15), 80); M_TIP = mat_emit('tip', (.75, .85, 1.), 300)
M_WALL = mat_pbr('wall', (.36, .35, .33), .9, 0, (.26, .25, .24), 2, .98, .2, 20)
M_ROOF = mat_pbr('roof', (.16, .16, .17), .8, .5, (.10, .10, .11), 2, .9, .1)
M_BLUE = mat_pbr('drum_blue', (.05, .16, .45), .45, 0, (.03, .10, .30), 4, .7, .1, rust=.2)
M_RED = mat_pbr('drum_red', (.55, .06, .04), .45, 0, (.35, .04, .03), 4, .7, .1, rust=.2)
M_LINE = mat_pbr('floorline', (.85, .65, .05), .7, 0, (.5, .4, .05), 6, .9, .1)

def box(name, sx, sy, sz, loc, mat, bevel=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)
    if bevel: md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2
    return o
def cyl(name, r, h, loc, mat, rot=(0, 0, 0), v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o

# ---------------- factory ----------------
box('floor', 40, 40, .2, (0, 4, -.1), M_CONC)
for x in (-1.6, 1.6): box('line', .1, 14, .002, (x, 2, .001), M_LINE)
# left wall with a row of high windows (sun comes through them)
WX = -7.0
box('wall_low', .3, 30, 4.2, (WX, 5, 2.1), M_WALL); box('wall_top', .3, 30, 1.6, (WX, 5, 7.2), M_WALL)
for i in range(13): box('mullion', .3, .35, 2.2, (WX, -8 + i * 2.2, 5.3), M_WALL)
box('wall_r', .3, 30, 8, (7, 5, 4), M_WALL); box('wall_back', 14, .3, 8, (0, 19, 4), M_WALL)
box('roof', 14.6, 30, .2, (0, 5, 8.1), M_ROOF)
for i in range(8): box('truss', 14, .15, .35, (0, -6 + i * 3.5, 7.7), M_FRAME)
# background: plate stacks, drums, gas cylinders, a second table
for i, (x, y, n) in enumerate([(-4.6, 7, 14), (-4.6, 10, 9), (4.4, 9, 18), (4.6, 4.5, 6)]):
    for k in range(n): box('stack', 2.2 + rnd.uniform(-.1, .1), 1.3, .03, (x + rnd.uniform(-.05, .05), y + rnd.uniform(-.05, .05), .15 + k * .032), M_PLATE)
    box('pallet', 2.2, 1.3, .14, (x, y, .07), M_SLAT)
for x, y, m in [(3.2, 1.5, M_BLUE), (3.8, 1.8, M_BLUE), (3.5, 2.5, M_RED), (-3.6, 2.2, M_RED)]: cyl('drum', .29, .9, (x, y, .45), m)
for x in (2.2, 2.45): cyl('gas', .11, 1.5, (x, 3.2, .75), M_STEEL if x < 2.3 else M_BLUE, v=24)
box('table2', 2, 4, .8, (-3.8, 13.5, .4), M_FRAME)

# ---------------- the cutting table ----------------
TZ = .8; PT = .012
box('table_frame', 2.2, 4.3, .7, (0, 0, .35), M_FRAME, .01)
box('water_tray', 2.0, 4.1, .05, (0, 0, .71), M_SLAT)
for i in range(41): box('slat', 1.9, .006, .1, (0, -2.0 + i * .1, TZ - .05), M_SLAT)
box('plate', 1.8, 3.6, PT, (0, 0, TZ + PT / 2), M_PLATE, .002)
for x in (-1.2, 1.2): box('rail', .12, 4.6, .12, (x, 0, .95), M_STEEL)
PZ = TZ + PT + .0005

# kerf lines (the cuts) as thin dark tubes on the plate
def kerf(name, pts, closed=True, mat=M_KERF, r=.0028):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = closed
    for p, (x, y) in zip(sp.points, pts): p.co = (x, y, PZ - r * .6, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(mat); return o
def circle(cx, cy, r, n=72): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
# already-cut parts (nested): flanges with bolt holes and a washer inside the centre hole, gussets, brackets
for cx, cy in [(-.55, -1.25), (.0, -1.25), (.55, -1.25), (-.275, -.8), (.275, -.8)]:
    kerf('flange', circle(cx, cy, .2)); kerf('bore', circle(cx, cy, .085)); kerf('washer', circle(cx, cy, .05, 48))
    for k in range(6): a = k * math.pi / 3; kerf('bolt', circle(cx + .145 * math.cos(a), cy + .145 * math.sin(a), .016, 24))
for i in range(4):
    x0 = -.8 + i * .42
    kerf('gusset', [(x0, -.5), (x0 + .38, -.5), (x0, -.18)] if i % 2 == 0 else [(x0 + .38, -.5), (x0 + .38, -.18), (x0, -.18)])
for i in range(3): kerf('bracket', [(-.8 + i * .55, -.1), (-.3 + i * .55, -.1), (-.3 + i * .55, .35), (-.8 + i * .55, .35)]); kerf('slot', circle(-.55 + i * .55, .12, .04, 32))
# the part being cut now: torch path (plate coords) and timing
PATH = [(.8, .55), (.15, .55)] + [(.15 - .3 + .3 * math.cos(a), .55 + .3 * math.sin(a)) for a in [i * math.pi / 2 / 20 for i in range(1, 21)]] + [(-.15, 1.1)]
def seglen(p): return sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))
TOTAL = seglen(PATH)
def path_upto(d):
    out = [PATH[0]]; acc = 0
    for i in range(len(PATH) - 1):
        a, b = PATH[i], PATH[i + 1]; l = math.dist(a, b)
        if acc + l >= d: f = (d - acc) / l; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); return out
        out.append(b); acc += l
    return out
kerf('plan_ghost', [(.8, 1.1), (.8, .55)], closed=False)   # the part's first edge was cut earlier

# gantry + torch
gantry = box('gantry', 2.7, .28, .3, (0, 0, 1.42), M_YELLOW, .012)
for x in (-1.25, 1.25): box('gantry_leg', .2, .34, .5, (x, 0, 1.15), M_YELLOW, .01).parent = gantry
carriage = box('carriage', .26, .34, .4, (0, 0, 1.42), M_FRAME, .01)
torch = cyl('torch', .028, .5, (0, 0, 1.08), M_STEEL); torch.parent = carriage; torch.location = (0, -.17, -.34)
tipc = cyl('nozzle', .016, .05, (0, 0, 0), M_STEEL); tipc.parent = torch; tipc.location = (0, 0, -.27)
for k in range(3):
    cu = bpy.data.curves.new('hose', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .011
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
    sp.bezier_points[0].co = (.05 * k - .05, -.1, .2); sp.bezier_points[0].handle_left = sp.bezier_points[0].co; sp.bezier_points[0].handle_right = (.05 * k, .1, .9)
    sp.bezier_points[1].co = (.3 + .05 * k, .5, 1.2); sp.bezier_points[1].handle_left = (.2, .3, 1.2); sp.bezier_points[1].handle_right = sp.bezier_points[1].co
    h = bpy.data.objects.new('hose', cu); sc.collection.objects.link(h); h.data.materials.append(M_FRAME); h.parent = carriage
bpy.ops.mesh.primitive_uv_sphere_add(radius=.007, location=(0, 0, 0)); arc = bpy.context.object; arc.data.materials.append(M_TIP)
pl = bpy.data.lights.new('arc_light', 'POINT'); pl.energy = 60; pl.color = (1, .6, .3); pl.shadow_soft_size = .02
arcL = bpy.data.objects.new('arc_light', pl); sc.collection.objects.link(arcL)
# spark pool: thin emissive streaks, positions computed per frame (ballistic)
bpy.ops.mesh.primitive_cylinder_add(radius=.0012, depth=1, vertices=6); sp_proto = bpy.context.object; sp_proto.data.materials.append(M_SPARK); sp_proto.hide_render = True
SPARKS = []
for i in range(70):
    o = bpy.data.objects.new('spark', sp_proto.data); sc.collection.objects.link(o); SPARKS.append(o)
SP = [(rnd.uniform(0, DUR), rnd.uniform(0, 2 * math.pi), rnd.uniform(.6, 2.6), rnd.uniform(-1.2, .6), rnd.uniform(.12, .35)) for _ in range(500)]
hotA = hotB = None

# ---------------- light: low warm sun through the windows, dim sky, haze ----------------
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 9; sun.color = (1., .62, .34); sun.angle = math.radians(.6)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = Euler((math.radians(90 - 22), 0, math.radians(-80)))   # from the left, 22 deg above the horizon
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree
bg = wn.nodes['Background']; sky = wn.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
try: sky.sun_elevation = math.radians(22); sky.sun_rotation = math.radians(170); sky.sun_disc = False
except Exception: pass
wn.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .08
for x in (-3, 3):   # soft fill from the roof
    al = bpy.data.lights.new('fill', 'AREA'); al.energy = 260; al.size = 4; al.color = (.75, .82, 1.)
    ao = bpy.data.objects.new('fill', al); ao.location = (x, 4, 7.6); sc.collection.objects.link(ao)
# haze (volumetric fog) inside the hall
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 5, 4)); fog = bpy.context.object; fog.scale = (13.6, 29, 7.9); fog.name = 'fog'
fm = bpy.data.materials.new('fog'); nt = nodes(fm); pv = nt.nodes.new('ShaderNodeVolumePrincipled'); o = nt.nodes.new('ShaderNodeOutputMaterial')
pv.inputs['Color'].default_value = (1., .8, .6, 1); pv.inputs['Density'].default_value = .018; pv.inputs['Anisotropy'].default_value = .6
nt.links.new(pv.outputs[0], o.inputs['Volume']); fog.data.materials.append(fm)

# ---------------- camera ----------------
cd = bpy.data.cameras.new('cam'); cd.lens_unit = 'FOV'; cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(50)
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def ease(p): return p * p * (3 - 2 * p)
def lerp(a, b, p): return [x + (y - x) * p for x, y in zip(a, b)]

def update(f):
    global hotA, hotB
    t = f / FPS; p = ease(min(1, t / DUR))
    # camera: slow push along the table, low, toward the torch
    pos = Vector(lerp((.62, -2.75, 1.22), (.42, -1.55, 1.08), p)); tgt = Vector(lerp((.05, .3, .86), (.05, .62, .84), p))
    pos += Vector((math.sin(t * 1.7) * .006, 0, math.sin(t * 2.3 + 1) * .005))
    cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    cd.dof.focus_distance = (Vector((.1, .6, .82)) - pos).length
    # torch position along the path
    d = TOTAL * min(1, (t + .4) / (DUR + .6)); pts = path_upto(d); tx, ty = pts[-1]
    gantry.location.y = ty + .17; carriage.location = (tx, ty + .17, 1.42)
    arc.location = (tx, ty, PZ + .004); arcL.location = (tx, ty, PZ + .03)
    # cut so far: cold black, then warm, then the white-hot bit next to the torch
    for o in (hotA, hotB):
        if o: bpy.data.objects.remove(o, do_unlink=True)
    full = path_upto(d)
    def tail(dist):
        out = [full[-1]]; acc = 0
        for i in range(len(full) - 1, 0, -1):
            a, b = full[i], full[i - 1]; l = math.dist(a, b)
            if acc + l >= dist: fr = (dist - acc) / l; out.append((a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr)); return out[::-1]
            out.append(b); acc += l
        return out[::-1]
    if len(full) > 1: hotA = kerf('cut_cold', full, closed=False)
    hotB = kerf('cut_hot', tail(.06), closed=False, mat=M_HOT, r=.003) if len(full) > 1 else None
    w = kerf('cut_warm', tail(.22), closed=False, mat=M_WARM, r=.0029) if len(full) > 1 else None
    if w: bpy.data.objects.remove(hotA, do_unlink=True); hotA = w; kerf_cold = kerf('cut_cold', full, closed=False); kerf_cold.name = 'cut_cold_keep'
    # sparks: born at the arc, fly down and out (most go under the plate)
    live = [s for s in SP if 0 <= t - s[0] < s[4]][:len(SPARKS)]
    for o, (b, ang, v, vz, life) in zip(SPARKS, live + [None] * (len(SPARKS) - len(live))):
        if (b, ang) == (None, None) if False else o is None: pass
    for i, o in enumerate(SPARKS):
        if i >= len(live): o.hide_render = True; continue
        b, ang, v, vz, life = live[i]; a = t - b
        vel = Vector((math.cos(ang) * v, math.sin(ang) * v * .6, vz * v)); g = Vector((0, 0, -9.8))
        posn = Vector((tx, ty, PZ + .005)) + vel * a + .5 * g * a * a; vnow = vel + g * a
        o.hide_render = False; o.location = posn - vnow * .012
        o.rotation_euler = vnow.to_track_quat('Z', 'Y').to_euler(); o.scale = (1, 1, max(.01, vnow.length * .024))
    # clean up extra cold copies from the frame before
    for o in [o for o in sc.objects if o.name.startswith('cut_cold_keep') and o is not None]:
        pass

# ---------------- render settings ----------------
def setup(W, H, S):
    r = sc.render; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = 100
    r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = S; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.volume_bounces = 0
    c.volume_step_rate = 4; c.volume_max_steps = 96; c.caustics_reflective = c.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.view_settings.exposure = .2
    r.image_settings.file_format = 'PNG'
def clean_cuts():
    for o in [o for o in sc.objects if o.name.startswith(('cut_cold', 'cut_warm', 'cut_hot'))]: bpy.data.objects.remove(o, do_unlink=True)
    global hotA, hotB; hotA = hotB = None
if MODE == 'still':
    f = int(A[1]); W, H, S = (int(A[2]), int(A[3]), int(A[4])) if len(A) > 4 else (540, 960, 16)
    setup(W, H, S); clean_cuts(); update(f); os.makedirs(f'{DIR}/stills', exist_ok=True)
    sc.render.filepath = f'{DIR}/stills/f{f:03d}.png'; bpy.ops.render.render(write_still=True)
else:
    f0, f1 = int(A[1]), int(A[2]); W, H, S = (int(A[3]), int(A[4]), int(A[5])) if len(A) > 5 else (720, 1280, 20)
    setup(W, H, S); os.makedirs(f'{DIR}/frames', exist_ok=True)
    for f in range(f0, f1):
        out = f'{DIR}/frames/{f:04d}.png'
        if os.path.exists(out): continue
        clean_cuts(); update(f); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', f, flush=True)
