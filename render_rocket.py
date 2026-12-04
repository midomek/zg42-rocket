# Renders for ZG-42: hero assembly, exploded view, cutaway with CP/CG markers. Opens zg42_rocket.blend.
#   blender -b zg42_rocket.blend --python render_rocket.py
import bpy, bmesh, math, os, json, sys
sys.path.insert(0, os.path.dirname(bpy.data.filepath))
from livery import band_material
from mathutils import Vector

OUT = os.path.dirname(bpy.data.filepath)
S = json.load(open(os.path.join(OUT, 'rocket_summary.json')))
L, D = S['length_mm'], S['diameter_mm']
P = {n: bpy.data.objects[n] for n in ('NoseCone', 'UpperBody', 'Coupler', 'FinCan')}

def mat(name, rgb, rough=0.4, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m
MAT = {k: band_material(k) for k in ('NoseCone', 'UpperBody', 'Coupler', 'FinCan')}
for k, o in P.items():
    o.data.materials.clear(); o.data.materials.append(MAT[k])
    for poly in o.data.polygons: poly.use_smooth = True
    o.modifiers.new('ws', 'WEIGHTED_NORMAL') if hasattr(o.modifiers, 'new') else None
# dummy D12 motor (24 x 70 mm) in the mount
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=12.0, depth=70, location=(0, 0, 37)); motor = bpy.context.active_object; motor.name = 'Motor'
motor.data.materials.append(mat('MotorCase', (0.55, 0.42, 0.25), 0.7))

sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1200, 1600
w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.04, 0.045, 0.06, 1); bg.inputs[1].default_value = 1.0
def light(loc, energy, size):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.active_object; l.data.energy = energy; l.data.size = size
    l.rotation_euler = (Vector((0, 0, L / 2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return l
light((-400, -500, 600), 2.5e6, 400); light((500, -200, 200), 8e5, 300); light((0, 600, 300), 6e5, 300)
bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -0.5)); floor = bpy.context.active_object
floor.data.materials.append(mat('Floor', (0.06, 0.065, 0.08), 0.6))
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam; cam.data.clip_end = 10000

def shoot(name, loc, look, lens=50, ortho=None):
    cam.location = loc; cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else: cam.data.type = 'PERSP'; cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, 'renders', name); bpy.ops.render.render(write_still=True); print('RENDER', name)

# 1) hero: assembled, three-quarter view, slightly from below so it looks like it's leaving the ground
shoot('01_assembly.png', (430, -640, 330), (0, 0, L * 0.5), lens=50)

# 2) exploded view: separate the parts along z
gap = {'FinCan': 0, 'Coupler': 45, 'UpperBody': 95, 'NoseCone': 150}
for k, o in P.items(): o.location.z += gap[k]
motor.location.z -= 70
shoot('02_exploded.png', (700, -1050, 520), (0, 0, (L + 150 - 70) * 0.5), ortho=(L + 230) * 1.12)
for k, o in P.items(): o.location.z -= gap[k]
motor.location.z += 70

# 3) cutaway: remove the +y half of every part and show CP / CG markers
cut_objs = list(P.values()) + [motor]
for o in cut_objs:
    m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'MANIFOLD' if o.name != 'Motor' else 'EXACT'
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -300, L / 2)); c = bpy.context.active_object; c.scale = (2000, 600, 3000); c.hide_render = True; c.name = 'Cutter_' + o.name
    m.object = c
xcg, xcp = S['Xcg_with_ballast_mm'], S['Xcp_mm_from_tip']
def marker(z, rgb, label, side):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=5, location=(0, -2, z)); s = bpy.context.active_object; s.data.materials.append(mat('M' + label, rgb, 0.3))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=D + 36, location=(0, 0, z), rotation=(math.radians(90), 0, 0)); bpy.context.active_object.data.materials.append(mat('L' + label, rgb, 0.3))
    bpy.ops.object.text_add(location=(side * 34, -2, z - 4), rotation=(math.radians(90), 0, 0)); t = bpy.context.active_object
    t.data.body = label; t.data.size = 11; t.data.align_x = 'LEFT' if side > 0 else 'RIGHT'; t.data.materials.append(mat('T' + label, (0.95, 0.95, 0.95), 0.5))
marker(L - xcg, (1.0, 0.75, 0.05), f'CG {xcg:.0f} mm', 1)
marker(L - xcp, (0.15, 0.55, 1.0), f'CP {xcp:.0f} mm', -1)
bpy.ops.object.text_add(location=(0, -2, -26), rotation=(math.radians(90), 0, 0)); t = bpy.context.active_object
t.data.body = f'stability margin {S["stability_margin_calibers"]:.2f} cal  |  {S["mass_with_ballast_g"]:.0f} g  |  D12 T/W {S["thrust_to_weight_avg"]:.1f}'; t.data.size = 9; t.data.align_x = 'CENTER'
t.data.materials.append(mat('Tinfo', (0.95, 0.95, 0.95), 0.5))
floor.hide_render = True
shoot('03_cutaway.png', (0, -1400, L / 2 - 15), (0, 0, L / 2 - 15), ortho=L * 1.22)
