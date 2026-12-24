import bpy
import bmesh
import json
import math
import os
from mathutils import Vector, Matrix, Euler

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB_PATH = os.path.join(REPO_ROOT, "assets", "raw", "jester_raw.glb")
F_ANM_JSON = os.path.join(REPO_ROOT, "scripts", "f_anm_bones.json")
QC_DIR = os.path.join(REPO_ROOT, "source", "qc")
TEX_DIR = os.path.join(REPO_ROOT, "source", "textures")
BLEND_OUT = os.path.join(REPO_ROOT, "blender", "jester_rigged.blend")

os.makedirs(QC_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)

SCALE = 58.0  # 1.148 * 58 = ~66.6 Hammer units (stylized jester height)

with open(F_ANM_JSON, "r", encoding="utf-8") as f:
    f_anm_all = json.load(f)

CORE_NAMES = [
    "ValveBiped.Bip01_Pelvis",
    "ValveBiped.Bip01_Spine",
    "ValveBiped.Bip01_Spine1",
    "ValveBiped.Bip01_Spine2",
    "ValveBiped.Bip01_Spine4",
    "ValveBiped.Bip01_Neck1",
    "ValveBiped.Bip01_Head1",
    "ValveBiped.forward",
    "ValveBiped.Bip01_L_Clavicle",
    "ValveBiped.Bip01_L_UpperArm",
    "ValveBiped.Bip01_L_Forearm",
    "ValveBiped.Bip01_L_Hand",
    "ValveBiped.Anim_Attachment_LH",
    "ValveBiped.Bip01_R_Clavicle",
    "ValveBiped.Bip01_R_UpperArm",
    "ValveBiped.Bip01_R_Forearm",
    "ValveBiped.Bip01_R_Hand",
    "ValveBiped.Anim_Attachment_RH",
    "ValveBiped.Bip01_L_Thigh",
    "ValveBiped.Bip01_L_Calf",
    "ValveBiped.Bip01_L_Foot",
    "ValveBiped.Bip01_L_Toe0",
    "ValveBiped.Bip01_R_Thigh",
    "ValveBiped.Bip01_R_Calf",
    "ValveBiped.Bip01_R_Foot",
    "ValveBiped.Bip01_R_Toe0",
]

f_by_name = {b["name"]: b for b in f_anm_all}
f_by_idx = {b["index"]: b for b in f_anm_all}

core_bones = []
core_idx = {name: i for i, name in enumerate(CORE_NAMES)}
for i, name in enumerate(CORE_NAMES):
    fb = f_by_name[name]
    p_orig = fb["parent"]
    p_name = f_by_idx[p_orig]["name"] if p_orig >= 0 else None
    p_new = core_idx[p_name] if p_name in core_idx else -1
    core_bones.append({
        "index": i,
        "name": name,
        "parent": p_new,
        "f_pos": Vector(fb["pos"]),
        "f_rot": Euler(fb["rot"], 'XYZ'),
    })

f_world_mat = {}
for b in core_bones:
    ml = Matrix.Translation(b["f_pos"]) @ b["f_rot"].to_matrix().to_4x4()
    f_world_mat[b["index"]] = ml if b["parent"] == -1 else (f_world_mat[b["parent"]] @ ml)

def arm_lift_rot(upper_name, forearm_name, target_dir):
    p_up = f_world_mat[core_idx[upper_name]].to_translation()
    p_fo = f_world_mat[core_idx[forearm_name]].to_translation()
    v_anm = (p_fo - p_up).normalized()
    return v_anm.rotation_difference(target_dir.normalized()).to_matrix().to_4x4()

R_lift_L = arm_lift_rot("ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Forearm", Vector((1.0, 0.0, 0.0)))
R_lift_R = arm_lift_rot("ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Forearm", Vector((-1.0, 0.0, 0.0)))

def jpt(x, y, z):
    return Vector((x * SCALE, y * SCALE, z * SCALE))

jester_world_pos = {
    "ValveBiped.Bip01_Pelvis":        jpt(0.0,   0.005, 0.425),
    "ValveBiped.Bip01_Spine":         jpt(0.0,   0.005, 0.485),
    "ValveBiped.Bip01_Spine1":        jpt(0.0,   0.005, 0.555),
    "ValveBiped.Bip01_Spine2":        jpt(0.0,   0.005, 0.625),
    "ValveBiped.Bip01_Spine4":        jpt(0.0,   0.005, 0.715),
    "ValveBiped.Bip01_Neck1":         jpt(0.0,   0.005, 0.785),
    "ValveBiped.Bip01_Head1":         jpt(0.0,   0.005, 0.855),
    "ValveBiped.forward":             jpt(0.0,   0.005, 0.855),

    "ValveBiped.Bip01_L_Clavicle":    jpt(0.045, 0.005, 0.745),
    "ValveBiped.Bip01_L_UpperArm":    jpt(0.175, 0.005, 0.745),
    "ValveBiped.Bip01_L_Forearm":     jpt(0.300, 0.010, 0.742),
    "ValveBiped.Bip01_L_Hand":        jpt(0.410, 0.005, 0.740),
    "ValveBiped.Anim_Attachment_LH":  jpt(0.460, 0.005, 0.738),

    "ValveBiped.Bip01_R_Clavicle":    jpt(-0.045, 0.005, 0.745),
    "ValveBiped.Bip01_R_UpperArm":    jpt(-0.175, 0.005, 0.745),
    "ValveBiped.Bip01_R_Forearm":     jpt(-0.300, 0.010, 0.742),
    "ValveBiped.Bip01_R_Hand":        jpt(-0.410, 0.005, 0.740),
    "ValveBiped.Anim_Attachment_RH":  jpt(-0.460, 0.005, 0.738),

    "ValveBiped.Bip01_L_Thigh":       jpt(0.098, 0.005, 0.385),
    "ValveBiped.Bip01_L_Calf":        jpt(0.098, -0.012, 0.215),
    "ValveBiped.Bip01_L_Foot":        jpt(0.090, 0.005, 0.075),
    "ValveBiped.Bip01_L_Toe0":        jpt(0.090, -0.075, 0.025),

    "ValveBiped.Bip01_R_Thigh":       jpt(-0.098, 0.005, 0.385),
    "ValveBiped.Bip01_R_Calf":        jpt(-0.098, -0.012, 0.215),
    "ValveBiped.Bip01_R_Foot":        jpt(-0.090, 0.005, 0.075),
    "ValveBiped.Bip01_R_Toe0":        jpt(-0.090, -0.075, 0.025),
}

# Add Jigglebones (children of Head1 and Pelvis)
JIGGLE_BONES = [
    ("jester_hat_L",   "ValveBiped.Bip01_Head1",  jpt(0.155, 0.065, 1.045), jpt(0.255, 0.090, 0.955)),
    ("jester_hat_R",   "ValveBiped.Bip01_Head1",  jpt(-0.155, 0.065, 1.045), jpt(-0.255, 0.090, 0.955)),
    ("jester_skirt_L", "ValveBiped.Bip01_Pelvis", jpt(0.185, 0.000, 0.480), jpt(0.265, 0.000, 0.390)),
    ("jester_skirt_R", "ValveBiped.Bip01_Pelvis", jpt(-0.185, 0.000, 0.480), jpt(-0.265, 0.000, 0.390)),
]

L_ARM_SET = {"ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Forearm", "ValveBiped.Bip01_L_Hand", "ValveBiped.Anim_Attachment_LH"}
R_ARM_SET = {"ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Forearm", "ValveBiped.Bip01_R_Hand", "ValveBiped.Anim_Attachment_RH"}

j_world_mat = {}
for b in core_bones:
    name = b["name"]
    f_rot_mat = f_world_mat[b["index"]].to_3x3().to_4x4()
    if name in L_ARM_SET:
        rot_mat = R_lift_L @ f_rot_mat
    elif name in R_ARM_SET:
        rot_mat = R_lift_R @ f_rot_mat
    else:
        rot_mat = f_rot_mat
    j_world_mat[b["index"]] = Matrix.Translation(jester_world_pos[name]) @ rot_mat

# Append jigglebones to core_bones list
for jname, pname, jhead, jtail in JIGGLE_BONES:
    idx = len(core_bones)
    p_idx = core_idx[pname]
    core_idx[jname] = idx
    # Orient jigglebone so its local +X points along the horn/skirt direction
    direction = (jtail - jhead).normalized()
    q = Vector((1.0, 0.0, 0.0)).rotation_difference(direction)
    j_world_mat[idx] = Matrix.Translation(jhead) @ q.to_matrix().to_4x4()
    core_bones.append({
        "index": idx,
        "name": jname,
        "parent": p_idx,
        "f_pos": Vector((0, 0, 0)),
        "f_rot": Euler((0, 0, 0), 'XYZ'),
        "is_jiggle": True,
    })

# Compute Jester's proportion-trick local SMD transforms:
# Same exact Jester bone POSITIONS (short & chubby!), but exact f_anm ROTATIONS
# so `delta autoplay` after `$includemodel "f_anm.mdl"` preserves 100% of her short/chubby
# proportions without lifting her arms back up to T-pose!
j_prop_world_mat = {}
for b in core_bones:
    i = b["index"]
    if b.get("is_jiggle"):
        j_prop_world_mat[i] = j_world_mat[i]
    else:
        f_rot_mat = f_world_mat[i].to_3x3().to_4x4()
        j_prop_world_mat[i] = Matrix.Translation(jester_world_pos[b["name"]]) @ f_rot_mat

j_prop_local_smd = {}
for b in core_bones:
    i, p = b["index"], b["parent"]
    ml = j_prop_world_mat[i] if p == -1 else (j_prop_world_mat[p].inverted() @ j_prop_world_mat[i])
    j_prop_local_smd[i] = (ml.to_translation(), ml.to_euler('XYZ'))

j_local_smd = {}
for b in core_bones:
    i, p = b["index"], b["parent"]
    ml = j_world_mat[i] if p == -1 else (j_world_mat[p].inverted() @ j_world_mat[i])
    j_local_smd[i] = (ml.to_translation(), ml.to_euler('XYZ'))

# === LOAD & CLEAN MESH ===
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)

mesh_obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh_obj.name = "Jester_Mesh"

bpy.context.view_layer.objects.active = mesh_obj
mesh_obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Merge duplicate vertices along UV seams BEFORE any deformation/decimation
# (Preserves UV coordinates on loops while eliminating UV-island tears!)
bm = bmesh.new()
bm.from_mesh(mesh_obj.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(mesh_obj.data)
bm.free()
mesh_obj.data.update()

# === CHUBBY PROPORTIONS SCULPT (in raw GLB meters before scaling) ===
def gauss(val, center, width):
    d = (val - center) / width
    return math.exp(-0.5 * d * d)

for v in mesh_obj.data.vertices:
    x, y, z = v.co.x, v.co.y, v.co.z

    # 1. Belly, waist, hips & shorts fullness (Z=0.32..0.72, central body)
    w_torso = gauss(z, 0.50, 0.14) * gauss(x, 0.0, 0.24)
    if w_torso > 0.01:
        x_boost = 1.0 + 0.18 * w_torso
        # Slightly extra front belly (-Y) and hips (+Y)
        y_boost = 1.0 + (0.26 if y < 0 else 0.20) * w_torso
        v.co.x = x * x_boost
        v.co.y = y * y_boost

    # 2. Chubby thighs & calves (Z=0.14..0.42)
    if 0.12 < z < 0.43 and abs(x) > 0.01:
        leg_cx = 0.095 if x > 0 else -0.095
        leg_cy = 0.002
        w_leg = gauss(z, 0.30, 0.10)
        dx = v.co.x - leg_cx
        dy = v.co.y - leg_cy
        v.co.x = leg_cx + dx * (1.0 + 0.15 * w_leg)
        v.co.y = leg_cy + dy * (1.0 + 0.15 * w_leg)

    # 3. Fuller upper arms (Z=0.66..0.80, |X|=0.13..0.30)
    if 0.64 < z < 0.82 and 0.12 < abs(x) < 0.32:
        w_arm = gauss(abs(x), 0.21, 0.07) * gauss(z, 0.74, 0.05)
        v.co.y = v.co.y * (1.0 + 0.12 * w_arm)
        v.co.z = 0.74 + (v.co.z - 0.74) * (1.0 + 0.10 * w_arm)

    # 4. Slightly rounder cheeks (Z=0.79..0.89, |X|<0.11)
    if 0.79 < z < 0.90 and abs(x) < 0.12:
        w_face = gauss(z, 0.84, 0.04) * gauss(x, 0.0, 0.08)
        v.co.x *= (1.0 + 0.06 * w_face)
        if v.co.y < 0:
            v.co.y *= (1.0 + 0.06 * w_face)

mesh_obj.data.update()

# Scale to Hammer units and rest on Z=0
mesh_obj.scale = (SCALE, SCALE, SCALE)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
verts_z = [v.co.z for v in mesh_obj.data.vertices]
mesh_obj.location.z = -min(verts_z)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Gentle decimate ONLY if needed (~34k tris is super clean and prevents any shin tearing)
dec = mesh_obj.modifiers.new(name="Decimate", type='DECIMATE')
dec.decimate_type = 'COLLAPSE'
dec.ratio = 0.72
dec.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="Decimate")

if len(mesh_obj.data.materials) > 0 and mesh_obj.data.materials[0]:
    mesh_obj.data.materials[0].name = "jester_mat"
else:
    mesh_obj.data.materials.append(bpy.data.materials.new("jester_mat"))

# === BUILD BLENDER SKINNING ARMATURE ===
DEFORM_SPECS = [
    ("ValveBiped.Bip01_Pelvis",    None,                         jpt(0.0,   0.005, 0.425), jpt(0.0,   0.005, 0.485)),
    ("ValveBiped.Bip01_Spine",     "ValveBiped.Bip01_Pelvis",    jpt(0.0,   0.005, 0.485), jpt(0.0,   0.005, 0.555)),
    ("ValveBiped.Bip01_Spine1",    "ValveBiped.Bip01_Spine",     jpt(0.0,   0.005, 0.555), jpt(0.0,   0.005, 0.625)),
    ("ValveBiped.Bip01_Spine2",    "ValveBiped.Bip01_Spine1",    jpt(0.0,   0.005, 0.625), jpt(0.0,   0.005, 0.715)),
    ("ValveBiped.Bip01_Spine4",    "ValveBiped.Bip01_Spine2",    jpt(0.0,   0.005, 0.715), jpt(0.0,   0.005, 0.785)),
    ("ValveBiped.Bip01_Neck1",     "ValveBiped.Bip01_Spine4",    jpt(0.0,   0.005, 0.785), jpt(0.0,   0.005, 0.855)),
    ("ValveBiped.Bip01_Head1",     "ValveBiped.Bip01_Neck1",     jpt(0.0,   0.005, 0.855), jpt(0.0,   0.005, 1.050)),

    ("ValveBiped.Bip01_L_Clavicle", "ValveBiped.Bip01_Spine4",     jpt(0.045, 0.005, 0.745), jpt(0.175, 0.005, 0.745)),
    ("ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Clavicle", jpt(0.175, 0.005, 0.745), jpt(0.300, 0.010, 0.742)),
    ("ValveBiped.Bip01_L_Forearm",  "ValveBiped.Bip01_L_UpperArm", jpt(0.300, 0.010, 0.742), jpt(0.410, 0.005, 0.740)),
    ("ValveBiped.Bip01_L_Hand",     "ValveBiped.Bip01_L_Forearm",  jpt(0.410, 0.005, 0.740), jpt(0.515, 0.000, 0.735)),

    ("ValveBiped.Bip01_R_Clavicle", "ValveBiped.Bip01_Spine4",     jpt(-0.045, 0.005, 0.745), jpt(-0.175, 0.005, 0.745)),
    ("ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Clavicle", jpt(-0.175, 0.005, 0.745), jpt(-0.300, 0.010, 0.742)),
    ("ValveBiped.Bip01_R_Forearm",  "ValveBiped.Bip01_R_UpperArm", jpt(-0.300, 0.010, 0.742), jpt(-0.410, 0.005, 0.740)),
    ("ValveBiped.Bip01_R_Hand",     "ValveBiped.Bip01_R_Forearm",  jpt(-0.410, 0.005, 0.740), jpt(-0.515, 0.000, 0.735)),

    ("ValveBiped.Bip01_L_Thigh", "ValveBiped.Bip01_Pelvis",  jpt(0.098, 0.005, 0.385), jpt(0.098, -0.012, 0.215)),
    ("ValveBiped.Bip01_L_Calf",  "ValveBiped.Bip01_L_Thigh", jpt(0.098, -0.012, 0.215), jpt(0.090, 0.005, 0.075)),
    ("ValveBiped.Bip01_L_Foot",  "ValveBiped.Bip01_L_Calf",  jpt(0.090, 0.005, 0.075), jpt(0.090, -0.075, 0.025)),
    ("ValveBiped.Bip01_L_Toe0",  "ValveBiped.Bip01_L_Foot",  jpt(0.090, -0.075, 0.025), jpt(0.090, -0.115, 0.020)),

    ("ValveBiped.Bip01_R_Thigh", "ValveBiped.Bip01_Pelvis",  jpt(-0.098, 0.005, 0.385), jpt(-0.098, -0.012, 0.215)),
    ("ValveBiped.Bip01_R_Calf",  "ValveBiped.Bip01_R_Thigh", jpt(-0.098, -0.012, 0.215), jpt(-0.090, 0.005, 0.075)),
    ("ValveBiped.Bip01_R_Foot",  "ValveBiped.Bip01_R_Calf",  jpt(-0.090, 0.005, 0.075), jpt(-0.090, -0.075, 0.025)),
    ("ValveBiped.Bip01_R_Toe0",  "ValveBiped.Bip01_R_Foot",  jpt(-0.090, -0.075, 0.025), jpt(-0.090, -0.115, 0.020)),
]

arm_data = bpy.data.armatures.new("ValveBiped_Rig")
arm_obj = bpy.data.objects.new("ValveBiped_Rig", arm_data)
bpy.context.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
arm_obj.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')

jiggle_names = {j[0] for j in JIGGLE_BONES}
ebones = {}
for name, parent_name, head, tail in DEFORM_SPECS + JIGGLE_BONES:
    eb = arm_data.edit_bones.new(name)
    eb.head = head
    eb.tail = tail
    if parent_name:
        eb.parent = ebones[parent_name]
    # Keep jigglebones out of Bone Heat so they NEVER steal weights from arms/wrist cuffs!
    if name in jiggle_names:
        eb.use_deform = False
    ebones[name] = eb
bpy.ops.object.mode_set(mode='OBJECT')

# Voxel-Remeshed Watertight Proxy -> Bone Heat -> Data Transfer
proxy_obj = mesh_obj.copy()
proxy_obj.data = mesh_obj.data.copy()
proxy_obj.name = "WeightProxy"
bpy.context.collection.objects.link(proxy_obj)

bpy.ops.object.select_all(action='DESELECT')
proxy_obj.select_set(True)
bpy.context.view_layer.objects.active = proxy_obj
remesh = proxy_obj.modifiers.new(name="VoxelRemesh", type='REMESH')
remesh.mode = 'VOXEL'
remesh.voxel_size = 0.015 * SCALE
remesh.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier="VoxelRemesh")

bpy.ops.object.select_all(action='DESELECT')
proxy_obj.select_set(True)
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.parent_set(type='ARMATURE_NAME')

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
dt = mesh_obj.modifiers.new(name="TransferWeights", type='DATA_TRANSFER')
dt.object = proxy_obj
dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}
dt.vert_mapping = 'POLYINTERP_NEAREST'
bpy.ops.object.modifier_apply(modifier="TransferWeights")
bpy.data.objects.remove(proxy_obj, do_unlink=True)

# === STRICT ANATOMICAL WEIGHT CLEANUP & JIGGLEBONE ASSIGNMENT ===
vg_by_name = {vg.name: vg for vg in mesh_obj.vertex_groups}
for bname, _, _, _ in DEFORM_SPECS + JIGGLE_BONES:
    if bname not in vg_by_name:
        vg_by_name[bname] = mesh_obj.vertex_groups.new(name=bname)

vg_names = [vg.name for vg in mesh_obj.vertex_groups]

def point_to_segment_dist(p, a, b):
    ab = b - a
    len_sq = ab.length_squared
    if len_sq < 1e-8:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / len_sq))
    return (p - (a + ab * t)).length

bone_segs = [(b.name, b.head_local.copy(), b.tail_local.copy()) for b in arm_data.bones if b.name not in jiggle_names]

fixed_hat = 0
fixed_arm = 0
fixed_unweighted = 0

for v in mesh_obj.data.vertices:
    x, y, z = v.co.x, v.co.y, v.co.z

    # 1. Head & Hat region (Z > 0.805 * SCALE): NEVER allow Arm/Clavicle/Spine weights!
    if z > 0.805 * SCALE:
        for g in list(v.groups):
            bn = vg_names[g.group]
            if bn not in ("ValveBiped.Bip01_Head1", "ValveBiped.Bip01_Neck1", "jester_hat_L", "jester_hat_R"):
                vg_by_name[bn].remove([v.index])
                fixed_hat += 1

        # Smoothly blend hat horn tips + hat bells onto jester_hat_L / jester_hat_R
        if z > 0.875 * SCALE and abs(x) > 0.145 * SCALE:
            t_horn = min(1.0, (abs(x) - 0.145 * SCALE) / (0.06 * SCALE))
            jbone = "jester_hat_L" if x > 0 else "jester_hat_R"
            vg_by_name[jbone].add([v.index], t_horn, 'REPLACE')
            vg_by_name["ValveBiped.Bip01_Head1"].add([v.index], 1.0 - t_horn, 'REPLACE')
            if "ValveBiped.Bip01_Neck1" in vg_by_name:
                vg_by_name["ValveBiped.Bip01_Neck1"].remove([v.index])
        elif sum(g.weight for g in v.groups) < 1e-5:
            vg_by_name["ValveBiped.Bip01_Head1"].add([v.index], 1.0, 'REPLACE')
        continue

    # 2. Arms, wrist cuffs & hands (|X| > 0.215 * SCALE and 0.62 < Z/SCALE < 0.82): ONLY matching-side arm bones!
    if abs(x) > 0.215 * SCALE and 0.62 * SCALE < z < 0.82 * SCALE:
        side = "_L_" if x > 0 else "_R_"
        allowed_arm = {
            f"ValveBiped.Bip01{side}Clavicle",
            f"ValveBiped.Bip01{side}UpperArm",
            f"ValveBiped.Bip01{side}Forearm",
            f"ValveBiped.Bip01{side}Hand",
        }
        for g in list(v.groups):
            bn = vg_names[g.group]
            if bn not in allowed_arm:
                vg_by_name[bn].remove([v.index])
                fixed_arm += 1
        if sum(g.weight for g in v.groups) < 1e-5:
            arm_segs = [bs for bs in bone_segs if bs[0] in allowed_arm]
            best_bone = min(arm_segs, key=lambda bs: point_to_segment_dist(v.co, bs[1], bs[2]))[0]
            vg_by_name[best_bone].add([v.index], 1.0, 'REPLACE')
            fixed_unweighted += 1
        continue

    # 3. Skirt points & bells (Z between 0.35 and 0.51 * SCALE, |X| > 0.20 * SCALE)
    if 0.35 * SCALE < z < 0.51 * SCALE and abs(x) > 0.20 * SCALE:
        t_skirt = min(1.0, (abs(x) - 0.20 * SCALE) / (0.05 * SCALE))
        jbone = "jester_skirt_L" if x > 0 else "jester_skirt_R"
        for g in list(v.groups):
            bn = vg_names[g.group]
            if "Arm" in bn or "Hand" in bn:
                vg_by_name[bn].remove([v.index])
        vg_by_name[jbone].add([v.index], t_skirt * 0.85, 'REPLACE')
        vg_by_name["ValveBiped.Bip01_Pelvis"].add([v.index], 1.0 - t_skirt * 0.85, 'REPLACE')

    # 4. Legs strict left/right separation (Z < 0.38 * SCALE)
    if z < 0.38 * SCALE and abs(x) > 0.015 * SCALE:
        bad_prefix = "_R_" if x > 0 else "_L_"
        for g in list(v.groups):
            bn = vg_names[g.group]
            if bad_prefix in bn:
                vg_by_name[bn].remove([v.index])

    # 5. Fallback for any unweighted vertex (e.g. floating bells)
    if sum(g.weight for g in v.groups) < 1e-5:
        best_bone = min(bone_segs, key=lambda bs: point_to_segment_dist(v.co, bs[1], bs[2]))[0]
        vg_by_name[best_bone].add([v.index], 1.0, 'REPLACE')
        fixed_unweighted += 1

# Re-enable deform on jigglebones for Blender preview/saving
bpy.ops.object.select_all(action='DESELECT')
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='EDIT')
for jn in jiggle_names:
    arm_data.edit_bones[jn].use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.25, repeat=1)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=3)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)

arm_obj.show_in_front = True
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print(f"Saved {BLEND_OUT} (verts={len(mesh_obj.data.vertices)}, tris={len(mesh_obj.data.polygons)}, fixed_hat={fixed_hat}, fixed_unweighted={fixed_unweighted})")

# === EXPORT SMDs ===
def write_smd_nodes_and_skeleton(f, mode="jester"):
    f.write("version 1\n")
    f.write("nodes\n")
    for b in core_bones:
        f.write(f'{b["index"]} "{b["name"]}" {b["parent"]}\n')
    f.write("end\n")
    f.write("skeleton\n")
    f.write("time 0\n")
    for b in core_bones:
        if mode == "f_anm" and not b.get("is_jiggle"):
            pos, rot = b["f_pos"], b["f_rot"]
        elif mode == "proportions":
            pos, rot = j_prop_local_smd[b["index"]]
        else:
            pos, rot = j_local_smd[b["index"]]
        f.write(f"{b['index']} {pos.x:.6f} {pos.y:.6f} {pos.z:.6f} {rot.x:.6f} {rot.y:.6f} {rot.z:.6f}\n")
    f.write("end\n")

with open(os.path.join(QC_DIR, "f_anm_ref.smd"), "w", encoding="utf-8") as f:
    write_smd_nodes_and_skeleton(f, mode="f_anm")

with open(os.path.join(QC_DIR, "jester_idle.smd"), "w", encoding="utf-8") as f:
    write_smd_nodes_and_skeleton(f, mode="jester")

with open(os.path.join(QC_DIR, "jester_proportions.smd"), "w", encoding="utf-8") as f:
    write_smd_nodes_and_skeleton(f, mode="proportions")

def export_mesh_smd(obj_to_export, out_path, mat_override=None):
    m = obj_to_export.data
    m.calc_loop_triangles()
    uv_l = m.uv_layers.active.data if m.uv_layers.active else None
    vgn = [vg.name for vg in obj_to_export.vertex_groups]
    mat_n = mat_override if mat_override else (m.materials[0].name if m.materials else "jester_mat")
    with open(out_path, "w", encoding="utf-8") as f:
        write_smd_nodes_and_skeleton(f, mode="jester")
        f.write("triangles\n")
        for tri in m.loop_triangles:
            f.write(f"{mat_n}\n")
            for loop_idx in tri.loops:
                loop = m.loops[loop_idx]
                v = m.vertices[loop.vertex_index]
                co, no = v.co, v.normal
                u, v_coord = (uv_l[loop_idx].uv.x, uv_l[loop_idx].uv.y) if uv_l else (0.0, 0.0)
                links = [(core_idx[vgn[g.group]], g.weight) for g in v.groups if vgn[g.group] in core_idx and g.weight > 1e-4]
                if not links:
                    links = [(0, 1.0)]
                s = sum(w for _, w in links)
                links = [(bi, w / s) for bi, w in links]
                primary_bone = max(links, key=lambda x: x[1])[0]
                link_str = " ".join(f"{bi} {w:.6f}" for bi, w in links)
                f.write(f"{primary_bone} {co.x:.6f} {co.y:.6f} {co.z:.6f} {no.x:.6f} {no.y:.6f} {no.z:.6f} {u:.6f} {v_coord:.6f} {len(links)} {link_str}\n")
        f.write("end\n")

export_mesh_smd(mesh_obj, os.path.join(QC_DIR, "jester_ref.smd"), mat_override="jester_mat")

# === INVERTED-HULL BLACK OUTLINE MESH ===
outline_obj = mesh_obj.copy()
outline_obj.data = mesh_obj.data.copy()
outline_obj.name = "Jester_Outline"
bpy.context.collection.objects.link(outline_obj)

bpy.ops.object.select_all(action='DESELECT')
outline_obj.select_set(True)
bpy.context.view_layer.objects.active = outline_obj

# Light decimate on outline to keep total vertex count lean in Source Engine
odec = outline_obj.modifiers.new(name="OutlineDecimate", type='DECIMATE')
odec.decimate_type = 'COLLAPSE'
odec.ratio = 0.68
odec.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="OutlineDecimate")

# Push vertices outward along smooth normals and flip faces (inverted hull)
OUTLINE_THICKNESS = 0.22  # Hammer units (~crisp comic silhouette)
bm_out = bmesh.new()
bm_out.from_mesh(outline_obj.data)
bm_out.verts.ensure_lookup_table()
bm_out.normal_update()
for v in bm_out.verts:
    v.co += v.normal * OUTLINE_THICKNESS
bmesh.ops.reverse_faces(bm_out, faces=bm_out.faces)
bm_out.to_mesh(outline_obj.data)
bm_out.free()
outline_obj.data.update()

export_mesh_smd(outline_obj, os.path.join(QC_DIR, "jester_outline.smd"), mat_override="jester_outline")
print(f"Exported outline SMD (verts={len(outline_obj.data.vertices)}, tris={len(outline_obj.data.polygons)})")
bpy.data.objects.remove(outline_obj, do_unlink=True)

# === GENERATE CEL-SHADING LIGHTWARP & OUTLINE INK TGAs ===
def write_cel_textures():
    # 1. toon_warp.tga (256x16 stepped cel-shading ramp calibrated to Source Engine 2x lightwarp scale: 128 = 1.0x)
    w, h = 256, 16
    img = bpy.data.images.new("toon_warp_tmp", width=w, height=h, alpha=False)
    px = [0.0] * (w * h * 4)
    def lerp(a, b, t): return a + (b - a) * t
    c_shadow = (68/255.0, 60/255.0, 78/255.0)
    c_mid    = (128/255.0, 126/255.0, 125/255.0)
    c_hi     = (148/255.0, 146/255.0, 144/255.0)
    row = []
    for x in range(w):
        if x < 96:
            rgb = c_shadow
        elif x < 108:
            t = (x - 96) / 12.0
            rgb = tuple(lerp(c_shadow[k], c_mid[k], t) for k in range(3))
        elif x < 212:
            rgb = c_mid
        elif x < 224:
            t = (x - 212) / 12.0
            rgb = tuple(lerp(c_mid[k], c_hi[k], t) for k in range(3))
        else:
            rgb = c_hi
        row.extend([rgb[0], rgb[1], rgb[2], 1.0])
    for y in range(h):
        off = y * w * 4
        px[off:off + w * 4] = row
    img.pixels[:] = px
    img.filepath_raw = os.path.join(TEX_DIR, "toon_warp.tga")
    img.file_format = 'TARGA_RAW'
    img.save()
    bpy.data.images.remove(img)

    # 2. outline_black.tga (16x16 dark comic ink)
    img2 = bpy.data.images.new("outline_ink_tmp", width=16, height=16, alpha=False)
    img2.pixels[:] = [18/255.0, 12/255.0, 22/255.0, 1.0] * (16 * 16)
    img2.filepath_raw = os.path.join(TEX_DIR, "outline_black.tga")
    img2.file_format = 'TARGA_RAW'
    img2.save()
    bpy.data.images.remove(img2)

write_cel_textures()

phys_bones = [
    ("ValveBiped.Bip01_Pelvis", 8.5),
    ("ValveBiped.Bip01_Spine2", 8.5),
    ("ValveBiped.Bip01_Head1",  6.8),
    ("ValveBiped.Bip01_L_UpperArm", 3.8),
    ("ValveBiped.Bip01_L_Forearm",  2.8),
    ("ValveBiped.Bip01_R_UpperArm", 3.8),
    ("ValveBiped.Bip01_R_Forearm",  2.8),
    ("ValveBiped.Bip01_L_Thigh", 5.0),
    ("ValveBiped.Bip01_L_Calf",  3.8),
    ("ValveBiped.Bip01_R_Thigh", 5.0),
    ("ValveBiped.Bip01_R_Calf",  3.8),
]

def box_tris(p0, p1, r):
    axis = (p1 - p0)
    length = axis.length
    if length < 1e-3:
        axis, length = Vector((0, 0, 1)), r * 2
    z_dir = axis.normalized()
    up = Vector((1, 0, 0)) if abs(z_dir.z) > 0.9 else Vector((0, 0, 1))
    x_dir = up.cross(z_dir).normalized()
    y_dir = z_dir.cross(x_dir).normalized()
    c = [p0 + z_dir * dz + x_dir * sx + y_dir * sy for dz in (0.0, length) for sx in (-r, r) for sy in (-r, r)]
    faces = [
        (0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6),
        (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3),
        (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5),
    ]
    return [(c[a], c[b], c[d], (c[b] - c[a]).cross(c[d] - c[a]).normalized()) for a, b, d in faces]

with open(os.path.join(QC_DIR, "jester_phys.smd"), "w", encoding="utf-8") as f:
    write_smd_nodes_and_skeleton(f, mode="jester")
    f.write("triangles\n")
    for bname, rad in phys_bones:
        b = arm_data.bones[bname]
        bi = core_idx[bname]
        for v0, v1, v2, n in box_tris(b.head_local, b.tail_local, rad):
            f.write("phys\n")
            for v in (v0, v1, v2):
                f.write(f"{bi} {v.x:.6f} {v.y:.6f} {v.z:.6f} {n.x:.6f} {n.y:.6f} {n.z:.6f} 0.000000 0.000000 1 {bi} 1.000000\n")
    f.write("end\n")

print("ALL_SMDS_EXPORTED_OK")
