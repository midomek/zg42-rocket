# ZG-42 "Defying Gravity" - fully 3D-printed 24 mm model rocket (no glue, no screws, no added ballast). Blender background script (1 unit = 1 mm, z = rocket axis,
# aft end at z = 0, nose tip at the top). Builds 4 print-ready parts, checks them, computes mass / CG / Barrowman CP,
# exports STLs and renders (assembly, exploded, cutaway with CP/CG markers).
#   blender -b --python build_rocket.py
import bpy, bmesh, math, os, json, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from barrowman import barrowman

OUT = os.path.dirname(os.path.abspath(__file__))
SEG = 128                          # facets around the circumference
D, WALL = 42.0, 0.8                # body diameter and wall (2 perimeters x 0.4 mm nozzle)
R, RI = D / 2, D / 2 - WALL
FIT = 0.15                         # radial clearance for slip fits (coupler, nose shoulder)
MT_RI, MT_WALL = 24.4 / 2, 1.2     # motor tube for 24 mm motors (Estes D12), +0.4 mm clearance
FINCAN_L, BAND_L, UPPER_L = 120.0, 3.0, 160.0
NOSE_L, SHOULDER_L = 126.0, 30.0
FIN = {'root': 70.0, 'tip': 24.0, 'span': 75.0, 'sweep': 46.0, 'n': 3, 't': 2.0}
MOTOR = {'name': 'Estes D12-5', 'mass_g': 44.0, 'len': 70.0, 'avg_thrust_N': 11.8, 'peak_thrust_N': 29.7, 'max_liftoff_g': 396}
TARGET_MARGIN = 1.5
PLA = 1.24                          # g/cm3
Z_BAND = FINCAN_L; Z_UPPER = Z_BAND + BAND_L; Z_NOSE = Z_UPPER + UPPER_L; L_TOTAL = Z_NOSE + NOSE_L

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)

def mk(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob

def lathe(name, prof, closed=True):
    """Revolve a closed (r, z) polygon around the z axis -> watertight solid."""
    bm = bmesh.new(); rings = []
    for (r, z) in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / SEG), r * math.sin(2 * math.pi * k / SEG), z)) for k in range(SEG)])
    n = len(rings)
    for i in range(n if closed else n - 1):
        A, B = rings[i], rings[(i + 1) % n]
        for k in range(SEG):
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: bm.faces.new((A[0], B[k], B[(k + 1) % SEG]))
            elif len(B) == 1: bm.faces.new((A[k], B[0], A[(k + 1) % SEG]))
            else: bm.faces.new((A[k], B[k], B[(k + 1) % SEG], A[(k + 1) % SEG]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk(name, bm)

def tube(name, ro, ri, z0, z1): return lathe(name, [(ri, z0), (ro, z0), (ro, z1), (ri, z1)])

def box(name, sx, sy, sz, loc, rot_z=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts); return mk(name, bm)

def sector(name, r0, r1, z0, z1, a0, a1, n=16):
    """Solid annular sector (r0..r1, z0..z1, angles a0..a1): used to cut the bayonet channels through the tube wall."""
    bm = bmesh.new(); vs = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; c, s_ = math.cos(a), math.sin(a)
        vs.append([bm.verts.new((r * c, r * s_, z)) for (r, z) in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    for i in range(n):
        A, B = vs[i], vs[i + 1]
        for k in range(4): bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mk(name, bm)

def nonmanifold(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); n = sum(1 for e in bm.edges if not e.is_manifold); bm.free(); return n

def boolean(target, other, op='UNION', keep=False):
    if nonmanifold(other): print(f'  WARN input {other.name} has {nonmanifold(other)} non-manifold edges')
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = other; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier='b')
    n = nonmanifold(target)
    if n: print(f'  WARN {target.name} after {op} {other.name}: {n} non-manifold edges')
    if not keep: bpy.data.objects.remove(other, do_unlink=True)
    return target

def fin_mesh(name, ang):
    """Trapezoidal fin (in the x-z plane before rotation) with a rounded leading edge and tapered trailing edge."""
    a, b, S, m, t = FIN['root'], FIN['tip'], FIN['span'], FIN['sweep'], FIN['t']
    r0 = RI + 0.6                                  # root sits inside the wall for a solid bond
    outline = [(r0, 0.0), (R + S, 0.0), (R + S, b), (R, a), (r0, a)]  # tip TE at z=0, tip LE at z=b... (sweep = a-b)
    bm = bmesh.new(); top, bot = [], []
    for (x, z) in outline: top.append(bm.verts.new((x, t / 2, z))); bot.append(bm.verts.new((x, -t / 2, z)))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(len(outline)):
        j = (i + 1) % len(outline); bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mk(name, bm)
    bv = ob.modifiers.new('round', 'BEVEL'); bv.width = 1.2; bv.segments = 4; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(60)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='round')
    ob.rotation_euler = (0, 0, ang); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.transform_apply(rotation=True); ob.select_set(False)
    return ob

assert abs(FIN['sweep'] - (FIN['root'] - FIN['tip'])) < 1e-6  # straight trailing edge

# ---------------- FIN CAN (printed aft end down) ----------------
fincan = tube('FinCan', R, RI, 0, FINCAN_L)
mt = tube('MotorTube', MT_RI + MT_WALL, MT_RI, 0, 74); boolean(fincan, mt)
boolean(fincan, tube('ThrustRing', MT_RI + 0.1, 9.5, 72, 74))                         # motor stops here (forward)
for z0, z1 in ((0, 3), (70, 74)): boolean(fincan, tube('CR', RI + 0.2, MT_RI + MT_WALL - 0.2, z0, z1))  # centering rings
for i in range(FIN['n']): boolean(fincan, fin_mesh(f'Fin{i}', 2 * math.pi * i / FIN['n']))
# root fillets: thin cylinders rounding the fin/body joint on both sides of each fin
for i in range(FIN['n']):
    ang = 2 * math.pi * i / FIN['n']
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=2.2, depth=FIN['root'] - 6, location=(0, 0, 0))
        f = bpy.context.active_object; f.name = 'Fillet'
        off = Vector((R + 0.4, side * (FIN['t'] / 2 + 0.4), FIN['root'] / 2 - 3)); off.rotate(Matrix.Rotation(ang, 3, 'Z'))
        f.location = off; boolean(fincan, f)
# launch lug (1/8" rod) between fins
la = math.pi / FIN['n']
lug = tube('Lug', 3.0, 1.9, 25, 65); lug.location = (math.cos(la) * (R + 2.7), math.sin(la) * (R + 2.7), 0)
bpy.context.view_layer.objects.active = lug; lug.select_set(True); bpy.ops.object.transform_apply(location=True); lug.select_set(False)
boolean(fincan, lug)
# motor retention: flexible tongue cut in the motor tube with an inward catch lip at the aft end
for side in (-1, 1):
    slot = box('Slot', 3.2, 1.0, 26, (MT_RI + MT_WALL / 2, side * 3.4, 13)); boolean(fincan, slot, 'DIFFERENCE')
boolean(fincan, box('Lip', 1.1, 5.4, 1.6, (MT_RI - 0.35, 0, 0.8)))
# embossed lettering (raised 0.6 mm) on two fins: text -> mesh -> voxel remesh (watertight) -> union
def emboss(body, size, fin_index, x_c, z_c):
    bpy.ops.object.text_add(location=(0, 0, 0)); tx = bpy.context.active_object
    tx.data.body = body; tx.data.size = size; tx.data.extrude = 0.4; tx.data.align_x = 'CENTER'; tx.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH'); tx = bpy.context.active_object
    rm = tx.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.06; bpy.ops.object.modifier_apply(modifier='rm')
    # text plane faces -y; push it so 0.2 mm is buried in the fin and 0.6 mm stands proud
    tx.rotation_euler = (math.radians(90), 0, 0); tx.location = (x_c, -(FIN['t'] / 2) - 0.2, z_c)
    bpy.ops.object.transform_apply(location=True, rotation=True)
    tx.rotation_euler = (0, 0, 2 * math.pi * fin_index / FIN['n']); bpy.ops.object.transform_apply(rotation=True)
    boolean(fincan, tx)
emboss('ZG-42', 9.0, 0, R + 34, 11)
emboss('DEFYING GRAVITY', 4.2, 1, R + 36, 8)

# ---------------- COUPLER with stop band (printed upright) ----------------
coupler = tube('Coupler', RI - FIT, RI - FIT - 1.4, Z_BAND - 30, Z_UPPER + 30)
boolean(coupler, tube('Band', R, RI - FIT - 1.0, Z_BAND, Z_UPPER))

# ---------------- UPPER BODY (parachute bay, printed upright) ----------------
upper = tube('UpperBody', R, RI, Z_UPPER, Z_NOSE)
for k in range(3):  # 3 small vent holes (2 mm) so pressure equalises during ascent
    a = 2 * math.pi * k / 3 + 0.3
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=6, location=(math.cos(a) * R, math.sin(a) * R, Z_UPPER + 20), rotation=(0, math.radians(90), a))
    boolean(upper, bpy.context.active_object, 'DIFFERENCE')

# ---------------- BAYONET JOINTS (no glue: push, twist 18 deg, click) ----------------
# The coupler carries 3 lugs at each end; the fin can (top) and the upper body (bottom) have L-shaped channels cut
# through their 0.8 mm wall. A 1 mm neck (1.8 mm wide vs the 2.0 mm lug) is a snap detent the wall flexes over,
# so the joint locks with a click and cannot rotate back by itself.
LUG = 2.0; SLOT_W = 2.4; NECK_W = 1.8; TWIST = math.radians(18); LUG_DEPTH = 4.0
LUG_ANG = [math.radians(30) + 2 * math.pi * k / 3 for k in range(3)]
def lug(z, a):
    r_in, r_out = RI - FIT - 0.2, R - 0.15
    return box('Lug', r_out - r_in, LUG, LUG, (math.cos(a) * (r_in + r_out) / 2, math.sin(a) * (r_in + r_out) / 2, z), rot_z=a)
def channel(body, z_lug, entry_dir):
    """entry_dir = +1: the channel opens upwards (fin can top); -1: downwards (upper body bottom)."""
    r0, r1 = RI - 0.4, R + 0.4
    da = lambda mm: mm / R
    z_edge = Z_BAND if entry_dir > 0 else Z_UPPER
    for a in LUG_ANG:
        a_entry = a - TWIST
        za, zb = sorted((z_lug - entry_dir * SLOT_W / 2, z_edge + entry_dir * 1.0))
        boolean(body, sector('Entry', r0, r1, za, zb, a_entry - da(SLOT_W / 2), a_entry + da(SLOT_W / 2)), 'DIFFERENCE')
        boolean(body, sector('Run', r0, r1, z_lug - SLOT_W / 2, z_lug + SLOT_W / 2, a_entry, a - da(3.2)), 'DIFFERENCE')
        boolean(body, sector('Neck', r0, r1, z_lug - NECK_W / 2, z_lug + NECK_W / 2, a - da(3.25), a - da(2.15)), 'DIFFERENCE')
        boolean(body, sector('Pocket', r0, r1, z_lug - SLOT_W / 2, z_lug + SLOT_W / 2, a - da(2.2), a + da(1.3)), 'DIFFERENCE')
for a in LUG_ANG:
    boolean(coupler, lug(Z_BAND - LUG_DEPTH, a)); boolean(coupler, lug(Z_UPPER + LUG_DEPTH, a))
channel(fincan, Z_BAND - LUG_DEPTH, +1)
channel(upper, Z_UPPER + LUG_DEPTH, -1)

# ---------------- NOSE CONE (tangent ogive 3:1, hollow, printed tip up) ----------------
rho = (R ** 2 + NOSE_L ** 2) / (2 * R)
def ogive_r(x):  # x = distance from the tip
    return max(0.0, math.sqrt(max(0.0, rho ** 2 - (NOSE_L - x) ** 2)) + R - rho)
N = 60
outer = [(ogive_r(NOSE_L * (i / N) ** 1.6), Z_NOSE + NOSE_L - NOSE_L * (i / N) ** 1.6) for i in range(N + 1)]   # tip -> base
inner_wall = 0.8
def build_nose(solid_tip):
    """Ballast is printed, not added: the front `solid_tip` mm of the nose is solid PLA (sliced at 100 % infill)."""
    inner = [(max(0.0, r - inner_wall), z) for (r, z) in outer if r - inner_wall > 0.4 and z < Z_NOSE + NOSE_L - solid_tip]
    prof = [(0.0, Z_NOSE + NOSE_L)] + outer[1:] + [(RI - FIT, Z_NOSE), (RI - FIT, Z_NOSE - SHOULDER_L), (RI - FIT - 1.4, Z_NOSE - SHOULDER_L), (RI - FIT - 1.4, Z_NOSE - 2.0), (inner[-1][0], Z_NOSE - 2.0)] \
        + list(reversed(inner)) + [(0.0, inner[0][1])]
    nose = lathe('NoseCone', prof)
    # shock-cord eyelet under the bulkhead (inside the shoulder)
    bpy.ops.mesh.primitive_torus_add(major_radius=5, minor_radius=1.6, location=(0, 0, Z_NOSE - 2.0), rotation=(math.radians(90), 0, 0), major_segments=48, minor_segments=16)
    boolean(nose, bpy.context.active_object)
    return nose

def props(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    bmesh.ops.triangulate(bm, faces=bm.faces); V = Cz = 0.0
    for f in bm.faces:
        p, q, r = (v.co for v in f.verts); v = p.dot(q.cross(r)) / 6.0; V += v; Cz += v * (p.z + q.z + r.z) / 4.0
    bm.free(); bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]; vol = abs(V) / 1000.0
    return {'volume_cm3': round(vol, 2), 'mass_g': round(vol * PLA, 1), 'non_manifold_edges': nonman,
            'size_mm': [round(max(pt[i] for pt in bb) - min(pt[i] for pt in bb), 1) for i in range(3)], 'z_min': round(min(pt.z for pt in bb), 1)}, Cz / V

fixed = {'upper_body': upper, 'coupler': coupler, 'fin_can': fincan}
report, cz = {}, {}
for key, ob in fixed.items(): report[key], cz[key] = props(ob)
hardware = [(MOTOR['name'] + ' (loaded)', MOTOR['mass_g'], 2 + MOTOR['len'] / 2), ('parachute 30 cm', 8.0, Z_UPPER + 110), ('shock cord', 4.0, Z_UPPER + 150), ('wadding', 2.0, Z_UPPER + 40)]
fin = dict(FIN, xb=L_TOTAL - FIN['root'])
cp = barrowman(D, NOSE_L, fin, L_TOTAL); Xcp = cp['Xcp']
def stability(nose):
    rn, czn = props(nose)
    items = [(k, report[k]['mass_g'], cz[k]) for k in fixed] + [('nose_cone (solid tip)', rn['mass_g'], czn)] + hardware
    M = sum(m for _, m, _ in items); zcg = sum(m * z for _, m, z in items) / M
    return (Xcp - (L_TOTAL - zcg)) / D, M, L_TOTAL - zcg, rn, items
# solid nose-tip length for the target margin (bisection; the margin grows with the solid tip)
lo, hi = 18.0, NOSE_L - 12.0
for _ in range(14):
    mid = (lo + hi) / 2; nose = build_nose(mid); m_mid = stability(nose)[0]; bpy.data.objects.remove(nose, do_unlink=True)
    lo, hi = (mid, hi) if m_mid < TARGET_MARGIN else (lo, mid)
SOLID_TIP = round(hi + 0.05, 1)
nose = build_nose(SOLID_TIP)
margin, M, Xcg, report['nose_cone'], items = stability(nose)
for k, v in report.items(): print('PART', k, v)
parts = {'nose_cone': nose, 'upper_body': upper, 'coupler': coupler, 'fin_can': fincan}
tw = MOTOR['avg_thrust_N'] / (M / 1000 * 9.81); tw_peak = MOTOR['peak_thrust_N'] / (M / 1000 * 9.81)
summary = {'length_mm': round(L_TOTAL, 1), 'diameter_mm': D, 'mass_liftoff_g': round(M, 1), 'Xcg_mm_from_tip': round(Xcg, 1), 'Xcp_mm_from_tip': round(Xcp, 1),
           'nose_solid_tip_mm': SOLID_TIP, 'nose_ballast_g': 0.0, 'mass_with_ballast_g': round(M, 1), 'Xcg_with_ballast_mm': round(Xcg, 1),
           'stability_margin_calibers': round(margin, 2), 'joints': 'bayonet (3 lugs, 18 deg twist, snap detent), no glue', 'motor': MOTOR,
           'thrust_to_weight_avg': round(tw, 2), 'thrust_to_weight_peak': round(tw_peak, 2), 'barrowman': {k: round(v, 3) for k, v in cp.items()}, 'parts': report,
           'mass_items': [{'item': n, 'mass_g': m, 'z_from_aft_mm': round(z, 1)} for n, m, z in items]}
json.dump(summary, open(os.path.join(OUT, 'rocket_summary.json'), 'w'), indent=1)
print(f'ROCKET L {L_TOTAL:.0f} mm | mass {M:.1f} g, CG {Xcg:.1f}, CP {Xcp:.1f} mm from tip, margin {margin:.2f} cal | solid nose tip {SOLID_TIP} mm | T/W avg {tw:.1f} peak {tw_peak:.1f}')

# ---------------- export STLs (each part placed on z = 0, in its print orientation) ----------------
os.makedirs(os.path.join(OUT, 'stl'), exist_ok=True)
for key, ob in parts.items():
    cp_ob = ob.copy(); cp_ob.data = ob.data.copy(); bpy.context.collection.objects.link(cp_ob)
    zmin = min((cp_ob.matrix_world @ Vector(c)).z for c in cp_ob.bound_box); cp_ob.location.z -= zmin
    bpy.ops.object.select_all(action='DESELECT'); cp_ob.select_set(True); bpy.context.view_layer.objects.active = cp_ob
    path = os.path.join(OUT, 'stl', f'zg42_{key}.stl')
    try: bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0)
    except Exception: bpy.ops.export_mesh.stl(filepath=path, use_selection=True)
    bpy.data.objects.remove(cp_ob, do_unlink=True); print('STL', path)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'zg42_rocket.blend'))
