"""Builds Tamtam (drum-belly hippo) in Blender from primitives and renders stills / a short animation.
Usage: blender -b -P tamtam3d.py -- MODE OUTDIR   (MODE = still | turnaround | bounce)"""
import bpy, math, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['still', '/tmp/b3d']
MODE, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

def hexcol(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

MATS = {}
def mat(name, hexc, rough=0.55, sheen=0.25, emit=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexcol(hexc)
    b.inputs['Roughness'].default_value = rough
    for key, val in (('Sheen Weight', sheen), ('Sheen', sheen), ('Subsurface Weight', 0.08), ('Coat Weight', 0.0)):
        if key in b.inputs: b.inputs[key].default_value = val
    if 'Subsurface Radius' in b.inputs: b.inputs['Subsurface Radius'].default_value = (0.3, 0.15, 0.1)
    if emit and 'Emission Strength' in b.inputs:
        b.inputs['Emission Color'].default_value = hexcol(hexc); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m

root = bpy.data.objects.new('Tamtam', None); scn.collection.objects.link(root)

def blob(name, loc, scale, material, rot=(0, 0, 0), parent=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    o.rotation_euler = [math.radians(a) for a in rot]
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    o.parent = parent or root
    return o

CORAL, CORAL_DK, SNOUT = mat('coral', '#FF8A65'), mat('coral_dk', '#E8704D'), mat('snout', '#FFAB91')
CREAM, TEAL, PINK = mat('cream', '#FFF3E0'), mat('teal', '#26A69A', 0.5, 0.1), mat('pink', '#F48FB1')
NAVY = mat('navy', '#1E2A44', 0.15, 0.0); WHITE = mat('white', '#FFFFFF', 0.1, 0.0, emit=0.6); NOSE = mat('nose', '#A0503A', 0.4)

# pivot empties so we can animate the body squash and the arms
body_piv = bpy.data.objects.new('body_pivot', None); scn.collection.objects.link(body_piv); body_piv.parent = root
blob('legL', (-0.33, -0.02, 0.15), (0.22, 0.24, 0.17), CORAL_DK)
blob('legR', (0.33, -0.02, 0.15), (0.22, 0.24, 0.17), CORAL_DK)
blob('body', (0, 0, 0.8), (0.76, 0.64, 0.70), CORAL, parent=body_piv)
blob('belly', (0, -0.52, 0.76), (0.46, 0.16, 0.46), CREAM, parent=body_piv)
for k in range(6):
    a = k * math.pi / 3
    blob(f'dot{k}', (0.37 * math.cos(a), -0.66, 0.76 + 0.37 * math.sin(a)), (0.045, 0.03, 0.045), TEAL, parent=body_piv, seg=16)
# bandana: ring + flattened cone
bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.075, location=(0, -0.02, 1.33))
t = bpy.context.active_object; t.name = 'bandana_ring'; t.scale = (1, 0.9, 1); t.data.materials.append(TEAL); bpy.ops.object.shade_smooth(); t.parent = body_piv
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.24, depth=0.36, location=(0, -0.6, 1.13), rotation=(math.radians(165), 0, 0))
cn = bpy.context.active_object; cn.name = 'bandana_tip'; cn.scale = (1, 0.25, 1); cn.data.materials.append(TEAL); bpy.ops.object.shade_smooth(); cn.parent = body_piv
# head group
head = bpy.data.objects.new('head_pivot', None); scn.collection.objects.link(head); head.parent = body_piv
blob('head', (0, 0, 1.68), (0.56, 0.5, 0.45), CORAL, parent=head)
blob('snout', (0, -0.36, 1.53), (0.52, 0.34, 0.3), SNOUT, parent=head)
for s in (-1, 1):
    blob(f'nostril{s}', (s * 0.13, -0.68, 1.6), (0.045, 0.025, 0.03), NOSE, parent=head, seg=16)
    blob(f'ear{s}', (s * 0.38, 0.02, 2.06), (0.12, 0.08, 0.12), CORAL, parent=head)
    blob(f'earin{s}', (s * 0.38, -0.05, 2.06), (0.07, 0.03, 0.07), PINK, parent=head, seg=16)
    blob(f'eye{s}', (s * 0.2, -0.4, 1.86), (0.075, 0.05, 0.095), NAVY, parent=head)
    blob(f'hl{s}', (s * 0.2 + 0.025, -0.45, 1.9), (0.022, 0.012, 0.022), WHITE, parent=head, seg=12)
    blob(f'cheek{s}', (s * 0.4, -0.5, 1.48), (0.09, 0.03, 0.07), PINK, parent=head, seg=16)
# smile: bezier curve with bevel
cu = bpy.data.curves.new('smile', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.022; cu.bevel_resolution = 4
sp = cu.splines.new('POLY'); N = 13; sp.points.add(N - 1)
for i, p in enumerate(sp.points):   # points sampled on the snout surface so the smile hugs it
    x = -0.17 + 0.34 * i / (N - 1); z = 1.37 + 2.2 * x * x
    r = 1 - (x / 0.52) ** 2 - ((z - 1.53) / 0.3) ** 2
    p.co = (x, -0.36 - 0.34 * math.sqrt(max(r, 0)) - 0.012, z, 1)
sm = bpy.data.objects.new('smile', cu); scn.collection.objects.link(sm); sm.data.materials.append(NOSE); sm.parent = head
# arms on shoulder pivots
arms = []
for s in (-1, 1):
    piv = bpy.data.objects.new(f'shoulder{s}', None); scn.collection.objects.link(piv); piv.parent = body_piv
    piv.location = (s * 0.62, -0.05, 1.12)
    a = blob(f'arm{s}', (s * 0.12, -0.08, -0.25), (0.15, 0.15, 0.32), CORAL, rot=(15, -s * 20, 0), parent=piv)
    blob(f'hand{s}', (s * 0.2, -0.2, -0.52), (0.15, 0.14, 0.13), CORAL, parent=piv)
    arms.append((s, piv))

# ---- set: soft cyclorama, lights, camera ----
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); fl = bpy.context.active_object; fl.data.materials.append(mat('floor', '#F6E3C8', 0.8, 0.0))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 6, 0), rotation=(math.radians(90), 0, 0)); bg = bpy.context.active_object; bg.data.materials.append(mat('wall', '#BDE7E2', 0.9, 0.0))
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = hexcol('#FFF8E1'); world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
def area(name, loc, energy, color, size):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.color = color[:3]; L.size = size
    o = bpy.data.objects.new(name, L); scn.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 1.1)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
area('key', (-3.5, -4.5, 5), 420, hexcol('#FFE6C7'), 3)
area('fill', (4, -3.5, 2.5), 140, hexcol('#E3F2FD'), 4)
area('rim', (2.5, 3.5, 4), 320, hexcol('#FFFFFF'), 2)
camd = bpy.data.cameras.new('cam'); camd.lens = 50
cam = bpy.data.objects.new('cam', camd); scn.collection.objects.link(cam); scn.camera = cam
cam.location = (2.2, -6.2, 2.0)
cam.rotation_euler = (Vector((0, 0, 1.15)) - cam.location).to_track_quat('-Z', 'Y').to_euler()

# ---- render settings ----
scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'
scn.cycles.samples = int(os.environ.get('SAMPLES', 128)); scn.cycles.use_denoising = bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scn.view_settings.view_transform = 'Standard'; scn.view_settings.look = 'None'
scn.render.resolution_x, scn.render.resolution_y = (1280, 720) if MODE != 'bounce' else (960, 540)
scn.render.fps = 24
scn.render.image_settings.file_format = 'PNG'

if MODE == 'still':
    scn.render.filepath = os.path.join(OUT, 'tamtam_hero.png'); bpy.ops.render.render(write_still=True)
elif MODE == 'turnaround':
    cam.location = (0, -7.0, 1.6); cam.rotation_euler = (Vector((0, 0, 1.1)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scn.render.resolution_x, scn.render.resolution_y = (720, 900)
    for name, ang in (('front', 0), ('three_quarter', -35), ('side', -90), ('back', 180)):
        root.rotation_euler = (0, 0, math.radians(ang))
        scn.render.filepath = os.path.join(OUT, f'tamtam_{name}.png'); bpy.ops.render.render(write_still=True)
else:  # 'bounce': 2-second Belly Bounce loop (boom-boom, then hip sway) at 112 BPM feel
    scn.frame_start, scn.frame_end = 1, 52
    def key(obj, f, **kw):
        for attr, val in kw.items():
            setattr(obj, attr, val); obj.keyframe_insert(data_path=attr, frame=f)
    # boom (frame 1), boom (frame 14), sway (27-52)
    for f, sq in ((1, 1.0), (4, 0.93), (8, 1.02), (12, 1.0), (14, 1.0), (17, 0.93), (21, 1.02), (25, 1.0), (52, 1.0)):
        key(body_piv, f, scale=(1 + (1 - sq) * 0.6, 1 + (1 - sq) * 0.6, sq))
    for s, piv in arms:
        for f, ang in ((1, 0), (3, -55), (6, -10), (14, 0), (16, -55), (19, -10), (27, 25), (52, 25)):
            key(piv, f, rotation_euler=(math.radians(ang), math.radians(-s * (10 if f < 27 else 35)), 0))
    for f, rz, x in ((27, 0, 0), (33, 10, 0.12), (39, 0, 0), (45, -10, -0.12), (52, 0, 0)):
        key(root, f, rotation_euler=(0, math.radians(rz * 0.4), math.radians(rz)), location=(x, 0, 0))
    for f, rx in ((1, 0), (4, -6), (8, 2), (14, 0), (17, -6), (21, 2), (27, 0), (33, 5), (39, 0), (45, 5), (52, 0)):
        key(head, f, rotation_euler=(math.radians(rx), 0, 0))
    scn.render.filepath = os.path.join(OUT, 'bounce_'); bpy.ops.render.render(animation=True)
