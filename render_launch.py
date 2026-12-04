# Hero launch shot for ZG-42: lift-off from a 1/8" launch rod at dusk, motor flame, pad smoke. Opens zg42_rocket.blend.
#   blender -b zg42_rocket.blend --python render_launch.py
import bpy, math, os, sys, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(bpy.data.filepath))
from livery import band_material

OUT = os.path.dirname(bpy.data.filepath); random.seed(7)
P = {n: bpy.data.objects[n] for n in ('NoseCone', 'UpperBody', 'Coupler', 'FinCan')}
for k, o in P.items():
    o.data.materials.clear(); o.data.materials.append(band_material(k))
    for p in o.data.polygons: p.use_smooth = True
LIFT = 300.0
for o in P.values(): o.location.z += LIFT

def emission_mat(name, rgb, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*rgb, 1); em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0]); return m
def surf_mat(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m

# launch rod through the launch lug (lug sits between fins at 60 deg, r = 21 + 2.7 mm)
la = math.radians(60); rx, ry = math.cos(la) * 23.7, math.sin(la) * 23.7
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.6, depth=740, location=(rx, ry, 370)); bpy.context.active_object.data.materials.append(surf_mat('Rod', (0.7, 0.7, 0.72), 0.25, 1.0))
# pad: steel blast deflector plate on a small tripod base
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=150, depth=8, location=(0, 0, 4)); pad = bpy.context.active_object; pad.data.materials.append(surf_mat('Pad', (0.18, 0.18, 0.2), 0.4, 0.9))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 40)); dfl = bpy.context.active_object; dfl.scale = (90, 90, 4); dfl.rotation_euler = (math.radians(35), 0, 0)
dfl.data.materials.append(surf_mat('Deflector', (0.3, 0.3, 0.32), 0.35, 1.0))
for k in range(3):
    a = 2 * math.pi * k / 3; bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=4, depth=125, location=(math.cos(a) * 150, math.sin(a) * 150, -60), rotation=(math.cos(a + math.pi / 2) * 0.25, math.sin(a + math.pi / 2) * 0.25, 0))
    bpy.context.active_object.data.materials.append(surf_mat('Leg', (0.15, 0.15, 0.16), 0.5, 0.8))

# flame: two nested cones (hot white core, orange plume), pointing down from the nozzle
def flame(r0, length, rgb, strength, name):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.5, radius2=r0, depth=length, location=(0, 0, LIFT - length / 2))
    c = bpy.context.active_object; c.name = name; c.data.materials.append(emission_mat(name, rgb, strength))
    for p in c.data.polygons: p.use_smooth = True
flame(10.0, 60, (1.0, 0.82, 0.5), 22, 'FlameCore'); flame(17.0, 135, (1.0, 0.3, 0.03), 6, 'FlamePlume')
bpy.ops.object.light_add(type='POINT', location=(0, 0, LIFT - 40)); fl = bpy.context.active_object; fl.data.energy = 8e6; fl.data.color = (1.0, 0.55, 0.2); fl.data.shadow_soft_size = 30

# smoke: soft volumetric puffs on the pad, drifting away
smoke = bpy.data.materials.new('Smoke'); smoke.use_nodes = True; nt = smoke.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (0.75, 0.73, 0.72, 1)
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 0.02; noise.inputs['Detail'].default_value = 6
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.0045
nt.links.new(noise.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], v.inputs['Density']); nt.links.new(v.outputs[0], o.inputs['Volume'])
for i in range(14):
    r = random.uniform(40, 110); a = random.uniform(0, 2 * math.pi); d = random.uniform(0, 160)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=(math.cos(a) * d + 60, math.sin(a) * d + 80, r * 0.55 + random.uniform(0, 40)))
    s = bpy.context.active_object; s.scale = (1.3, 1.0, 0.75); s.data.materials.append(smoke)

# ground + dusk sky (Nishita)
bpy.ops.mesh.primitive_plane_add(size=60000, location=(0, 0, -120)); bpy.context.active_object.data.materials.append(surf_mat('Field', (0.05, 0.07, 0.04), 0.9))
sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
bgo = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); sky = nt.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'NISHITA'
except Exception: pass
for attr, val in (('sun_elevation', math.radians(4)), ('sun_rotation', math.radians(200)), ('altitude', 50.0), ('air_density', 1.3), ('dust_density', 3.0)):
    try: setattr(sky, attr, val)
    except Exception: pass
bg.inputs[1].default_value = 0.22; nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], bgo.inputs[0])

sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1200, 1600
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.4
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam; cam.data.lens = 42; cam.data.clip_end = 100000
cam.location = (-560, -820, 140); cam.rotation_euler = (Vector((0, 0, 430)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = os.path.join(OUT, 'renders', '00_liftoff.png'); bpy.ops.render.render(write_still=True); print('RENDER 00_liftoff.png')
