import bpy
import bmesh
import json
import math
import os
from mathutils import Vector, Matrix, Euler

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB_PATH = os.path.join(REPO_ROOT, "assets", "raw", "luis_raw.glb")
F_ANM_JSON = os.path.join(REPO_ROOT, "scripts", "f_anm_bones.json")
QC_DIR = os.path.join(REPO_ROOT, "source", "qc")
TEX_DIR = os.path.join(REPO_ROOT, "source", "textures")
BLEND_OUT = os.path.join(REPO_ROOT, "blender", "luis_rigged.blend")

os.makedirs(QC_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)

SCALE = 60.0  # 1.1337 * 60 = ~68.0 Hammer units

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

def lpt(x, y, z):
    return Vector((x * SCALE, y * SCALE, z * SCALE))

# Exact Luis joint coordinates (matching 1.12x baggy hoodie width, T-pose!)
luis_world_pos = {
    "ValveBiped.Bip01_Pelvis":        lpt(0.0,   0.010, 0.540),
    "ValveBiped.Bip01_Spine":         lpt(0.0,   0.010, 0.600),
    "ValveBiped.Bip01_Spine1":        lpt(0.0,   0.010, 0.660),
    "ValveBiped.Bip01_Spine2":        lpt(0.0,   0.010, 0.725),
    "ValveBiped.Bip01_Spine4":        lpt(0.0,   0.010, 0.795),
    "ValveBiped.Bip01_Neck1":         lpt(0.0,   0.010, 0.855),
    "ValveBiped.Bip01_Head1":         lpt(0.0,   0.010, 0.910),
    "ValveBiped.forward":             lpt(0.0,   0.010, 0.910),

    "ValveBiped.Bip01_L_Clavicle":    lpt(0.040, 0.010, 0.810),
    "ValveBiped.Bip01_L_UpperArm":    lpt(0.140, 0.010, 0.808),
    "ValveBiped.Bip01_L_Forearm":     lpt(0.270, 0.012, 0.805),
    "ValveBiped.Bip01_L_Hand":        lpt(0.395, 0.008, 0.802),
    "ValveBiped.Anim_Attachment_LH":  lpt(0.450, 0.005, 0.800),

    "ValveBiped.Bip01_R_Clavicle":    lpt(-0.040, 0.010, 0.810),
    "ValveBiped.Bip01_R_UpperArm":    lpt(-0.140, 0.010, 0.808),
    "ValveBiped.Bip01_R_Forearm":     lpt(-0.270, 0.012, 0.805),
    "ValveBiped.Bip01_R_Hand":        lpt(-0.395, 0.008, 0.802),
    "ValveBiped.Anim_Attachment_RH":  lpt(-0.450, 0.005, 0.800),

    "ValveBiped.Bip01_L_Thigh":       lpt(0.082, 0.010, 0.485),
    "ValveBiped.Bip01_L_Calf":        lpt(0.092, 0.010, 0.275),
    "ValveBiped.Bip01_L_Foot":        lpt(0.100, 0.015, 0.075),
    "ValveBiped.Bip01_L_Toe0":        lpt(0.100, -0.090, 0.020),

    "ValveBiped.Bip01_R_Thigh":       lpt(-0.082, 0.010, 0.485),
    "ValveBiped.Bip01_R_Calf":        lpt(-0.092, 0.010, 0.275),
    "ValveBiped.Bip01_R_Foot":        lpt(-0.100, 0.015, 0.075),
    "ValveBiped.Bip01_R_Toe0":        lpt(-0.100, -0.090, 0.020),
}

def arm_align_rot(upper_name, forearm_name):
    p_up_f = f_world_mat[core_idx[upper_name]].to_translation()
    p_fo_f = f_world_mat[core_idx[forearm_name]].to_translation()
    v_anm = (p_fo_f - p_up_f).normalized()
    v_luis = (luis_world_pos[forearm_name] - luis_world_pos[upper_name]).normalized()
    return v_anm.rotation_difference(v_luis).to_matrix().to_4x4()

R_arm_L = arm_align_rot("ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Forearm")
R_arm_R = arm_align_rot("ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Forearm")

# Jigglebone on back tip of oversized hood
JIGGLE_BONES = [
    ("luis_hood_back", "ValveBiped.Bip01_Head1", lpt(0.000, 0.090, 1.000), lpt(0.000, 0.175, 1.035)),
]

L_ARM_SET = {"ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Forearm", "ValveBiped.Bip01_L_Hand", "ValveBiped.Anim_Attachment_LH"}
R_ARM_SET = {"ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Forearm", "ValveBiped.Bip01_R_Hand", "ValveBiped.Anim_Attachment_RH"}

l_world_mat = {}
for b in core_bones:
    name = b["name"]
    f_rot_mat = f_world_mat[b["index"]].to_3x3().to_4x4()
    if name in L_ARM_SET:
        rot_mat = R_arm_L @ f_rot_mat
    elif name in R_ARM_SET:
        rot_mat = R_arm_R @ f_rot_mat
    else:
        rot_mat = f_rot_mat
    l_world_mat[b["index"]] = Matrix.Translation(luis_world_pos[name]) @ rot_mat

for jname, pname, jhead, jtail in JIGGLE_BONES:
    idx = len(core_bones)
    p_idx = core_idx[pname]
    core_idx[jname] = idx
    direction = (jtail - jhead).normalized()
    q = Vector((1.0, 0.0, 0.0)).rotation_difference(direction)
    l_world_mat[idx] = Matrix.Translation(jhead) @ q.to_matrix().to_4x4()
    core_bones.append({
        "index": idx,
        "name": jname,
        "parent": p_idx,
        "f_pos": Vector((0, 0, 0)),
        "f_rot": Euler((0, 0, 0), 'XYZ'),
        "is_jiggle": True,
    })

l_local_smd = {}
for b in core_bones:
    idx, p = b["index"], b["parent"]
    ml = l_world_mat[idx] if p == -1 else (l_world_mat[p].inverted() @ l_world_mat[idx])
    l_local_smd[idx] = (ml.to_translation(), ml.to_euler('XYZ'))

# === LOAD & CLEAN LUIS MESH ===
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)

mesh_obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh_obj.name = "Luis_Mesh"

bpy.context.view_layer.objects.active = mesh_obj
mesh_obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def save_tga(img, out_path, invert_green=False):
    w, h = img.size
    px = list(img.pixels[:])
    if invert_green:
        for k in range(1, len(px), 4):
            px[k] = 1.0 - px[k]
    tmp = bpy.data.images.new(name="tmp_export", width=w, height=h, alpha=False)
    tmp.pixels[:] = px
    tmp.filepath_raw = out_path
    tmp.file_format = 'TARGA_RAW'
    tmp.save()
    bpy.data.images.remove(tmp)
    print(f"Saved texture: {out_path} ({w}x{h})")

for img in bpy.data.images:
    if img.name == "Image_0":
        diff_out = os.path.join(TEX_DIR, "luis_diffuse.tga")
        if not os.path.exists(diff_out):
            save_tga(img, diff_out, invert_green=False)
    elif img.name == "Image_2":
        norm_out = os.path.join(TEX_DIR, "luis_normal.tga")
        if not os.path.exists(norm_out):
            save_tga(img, norm_out, invert_green=True)

# Merge UV-seam duplicate verts & fix normals
bm = bmesh.new()
bm.from_mesh(mesh_obj.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(mesh_obj.data)
bm.free()
mesh_obj.data.update()

# Fuller baggy hoodie/pants proportions
for v in mesh_obj.data.vertices:
    z_m = v.co.z
    if z_m < 0.86:
        v.co.x *= 1.12
        v.co.y *= 1.12
    else:
        t_h = min(1.0, (z_m - 0.86) / 0.10)
        s = 1.12 * (1.0 - t_h) + 1.05 * t_h
        v.co.x *= s
        v.co.y *= s
mesh_obj.data.update()

mesh_obj.scale = (SCALE, SCALE, SCALE)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
verts_z = [v.co.z for v in mesh_obj.data.vertices]
mesh_obj.location.z = -min(verts_z)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

dec = mesh_obj.modifiers.new(name="Decimate", type='DECIMATE')
dec.decimate_type = 'COLLAPSE'
dec.ratio = 0.68
dec.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="Decimate")

if len(mesh_obj.data.materials) > 0 and mesh_obj.data.materials[0]:
    mesh_obj.data.materials[0].name = "luis_mat"
else:
    mesh_obj.data.materials.append(bpy.data.materials.new("luis_mat"))

# === BUILD BLENDER SKINNING ARMATURE ===
DEFORM_SPECS = [
    ("ValveBiped.Bip01_Pelvis",    None,                         lpt(0.0,   0.010, 0.540), lpt(0.0,   0.010, 0.600)),
    ("ValveBiped.Bip01_Spine",     "ValveBiped.Bip01_Pelvis",    lpt(0.0,   0.010, 0.600), lpt(0.0,   0.010, 0.660)),
    ("ValveBiped.Bip01_Spine1",    "ValveBiped.Bip01_Spine",     lpt(0.0,   0.010, 0.660), lpt(0.0,   0.010, 0.725)),
    ("ValveBiped.Bip01_Spine2",    "ValveBiped.Bip01_Spine1",    lpt(0.0,   0.010, 0.725), lpt(0.0,   0.010, 0.795)),
    ("ValveBiped.Bip01_Spine4",    "ValveBiped.Bip01_Spine2",    lpt(0.0,   0.010, 0.795), lpt(0.0,   0.010, 0.855)),
    ("ValveBiped.Bip01_Neck1",     "ValveBiped.Bip01_Spine4",    lpt(0.0,   0.010, 0.855), lpt(0.0,   0.010, 0.910)),
    ("ValveBiped.Bip01_Head1",     "ValveBiped.Bip01_Neck1",     lpt(0.0,   0.010, 0.910), lpt(0.0,   0.010, 1.130)),

    ("ValveBiped.Bip01_L_Clavicle", "ValveBiped.Bip01_Spine4",     lpt(0.040, 0.010, 0.810), lpt(0.140, 0.010, 0.808)),
    ("ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Clavicle", lpt(0.140, 0.010, 0.808), lpt(0.270, 0.012, 0.805)),
    ("ValveBiped.Bip01_L_Forearm",  "ValveBiped.Bip01_L_UpperArm", lpt(0.270, 0.012, 0.805), lpt(0.395, 0.008, 0.802)),
    ("ValveBiped.Bip01_L_Hand",     "ValveBiped.Bip01_L_Forearm",  lpt(0.395, 0.008, 0.802), lpt(0.505, 0.005, 0.798)),

    ("ValveBiped.Bip01_R_Clavicle", "ValveBiped.Bip01_Spine4",     lpt(-0.040, 0.010, 0.810), lpt(-0.140, 0.010, 0.808)),
    ("ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Clavicle", lpt(-0.140, 0.010, 0.808), lpt(-0.270, 0.012, 0.805)),
    ("ValveBiped.Bip01_R_Forearm",  "ValveBiped.Bip01_R_UpperArm", lpt(-0.270, 0.012, 0.805), lpt(-0.395, 0.008, 0.802)),
    ("ValveBiped.Bip01_R_Hand",     "ValveBiped.Bip01_R_Forearm",  lpt(-0.395, 0.008, 0.802), lpt(-0.505, 0.005, 0.798)),

    ("ValveBiped.Bip01_L_Thigh", "ValveBiped.Bip01_Pelvis",  lpt(0.082, 0.010, 0.485), lpt(0.092, 0.010, 0.275)),
    ("ValveBiped.Bip01_L_Calf",  "ValveBiped.Bip01_L_Thigh", lpt(0.092, 0.010, 0.275), lpt(0.100, 0.015, 0.075)),
    ("ValveBiped.Bip01_L_Foot",  "ValveBiped.Bip01_L_Calf",  lpt(0.100, 0.015, 0.075), lpt(0.100, -0.090, 0.020)),
    ("ValveBiped.Bip01_L_Toe0",  "ValveBiped.Bip01_L_Foot",  lpt(0.100, -0.090, 0.020), lpt(0.100, -0.140, 0.015)),

    ("ValveBiped.Bip01_R_Thigh", "ValveBiped.Bip01_Pelvis",  lpt(-0.082, 0.010, 0.485), lpt(-0.092, 0.010, 0.275)),
    ("ValveBiped.Bip01_R_Calf",  "ValveBiped.Bip01_R_Thigh", lpt(-0.092, 0.010, 0.275), lpt(-0.100, 0.015, 0.075)),
    ("ValveBiped.Bip01_R_Foot",  "ValveBiped.Bip01_R_Calf",  lpt(-0.100, 0.015, 0.075), lpt(-0.100, -0.090, 0.020)),
    ("ValveBiped.Bip01_R_Toe0",  "ValveBiped.Bip01_R_Foot",  lpt(-0.100, -0.090, 0.020), lpt(-0.100, -0.140, 0.015)),
]

arm_data = bpy.data.armatures.new("Luis_ValveBiped_Rig")
arm_obj = bpy.data.objects.new("Luis_ValveBiped_Rig", arm_data)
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
    if name in jiggle_names:
        eb.use_deform = False
    ebones[name] = eb
bpy.ops.object.mode_set(mode='OBJECT')

# Watertight Voxel Proxy -> Bone Heat -> Data Transfer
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

# === STRICT ANATOMICAL WEIGHT CLEANUP + HOOD JIGGLEBONE ===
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

fixed_unweighted = 0
hood_verts = 0

for v in mesh_obj.data.vertices:
    x, y, z = v.co.x / SCALE, v.co.y / SCALE, v.co.z / SCALE

    # 1. Head & Hood (z > 0.875)
    if z > 0.875:
        for g in list(v.groups):
            bn = vg_names[g.group]
            if bn not in ("ValveBiped.Bip01_Head1", "ValveBiped.Bip01_Neck1", "luis_hood_back"):
                vg_by_name[bn].remove([v.index])
        if y > 0.095 and 0.90 < z < 1.11:
            t_hb = min(1.0, (y - 0.095) / 0.065)
            vg_by_name["luis_hood_back"].add([v.index], t_hb * 0.75, 'REPLACE')
            vg_by_name["ValveBiped.Bip01_Head1"].add([v.index], 1.0 - t_hb * 0.75, 'REPLACE')
            hood_verts += 1
        elif sum(g.weight for g in v.groups) < 1e-5:
            vg_by_name["ValveBiped.Bip01_Head1"].add([v.index], 1.0, 'REPLACE')
        continue

    # 2. Arms & Hands isolation (|x| > 0.185 and z in 0.72..0.88)
    if abs(x) > 0.185 and 0.72 < z < 0.88:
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
        if sum(g.weight for g in v.groups) < 1e-5:
            arm_segs = [bs for bs in bone_segs if bs[0] in allowed_arm]
            best_bone = min(arm_segs, key=lambda bs: point_to_segment_dist(v.co, bs[1], bs[2]))[0]
            vg_by_name[best_bone].add([v.index], 1.0, 'REPLACE')
            fixed_unweighted += 1
        continue

    # 3. Rigid Shoes lock (z < 0.125)
    if z < 0.125:
        side = "_L_" if x >= 0 else "_R_"
        foot_b = f"ValveBiped.Bip01{side}Foot"
        calf_b = f"ValveBiped.Bip01{side}Calf"
        for g in list(v.groups):
            vg_by_name[vg_names[g.group]].remove([v.index])
        if z < 0.095:
            vg_by_name[foot_b].add([v.index], 1.0, 'REPLACE')
        else:
            t_c = (z - 0.095) / 0.030
            vg_by_name[calf_b].add([v.index], t_c, 'REPLACE')
            vg_by_name[foot_b].add([v.index], 1.0 - t_c, 'REPLACE')
        continue

    # 4. Legs strict L/R separation (z < 0.46)
    if z < 0.46 and abs(x) > 0.015:
        bad_prefix = "_R_" if x > 0 else "_L_"
        for g in list(v.groups):
            bn = vg_names[g.group]
            if bad_prefix in bn:
                vg_by_name[bn].remove([v.index])

    # 5. Fallback for any unweighted vertex
    if sum(g.weight for g in v.groups) < 1e-5:
        best_bone = min(bone_segs, key=lambda bs: point_to_segment_dist(v.co, bs[1], bs[2]))[0]
        vg_by_name[best_bone].add([v.index], 1.0, 'REPLACE')
        fixed_unweighted += 1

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
print(f"Saved {BLEND_OUT} (verts={len(mesh_obj.data.vertices)}, tris={len(mesh_obj.data.polygons)}, hood={hood_verts}, fixed_unweighted={fixed_unweighted})")

# === EXPORT SMDs ===
def write_smd_nodes_and_skeleton(f):
    f.write("version 1\n")
    f.write("nodes\n")
    for b in core_bones:
        f.write(f'{b["index"]} "{b["name"]}" {b["parent"]}\n')
    f.write("end\n")
    f.write("skeleton\n")
    f.write("time 0\n")
    for b in core_bones:
        pos, rot = l_local_smd[b["index"]]
        f.write(f"{b['index']} {pos.x:.6f} {pos.y:.6f} {pos.z:.6f} {rot.x:.6f} {rot.y:.6f} {rot.z:.6f}\n")
    f.write("end\n")

with open(os.path.join(QC_DIR, "luis_idle.smd"), "w", encoding="utf-8") as f:
    write_smd_nodes_and_skeleton(f)

def export_mesh_smd(obj_to_export, out_path, mat_override):
    m = obj_to_export.data
    m.calc_loop_triangles()
    uv_l = m.uv_layers.active.data if m.uv_layers.active else None
    vgn = [vg.name for vg in obj_to_export.vertex_groups]
    with open(out_path, "w", encoding="utf-8") as f:
        write_smd_nodes_and_skeleton(f)
        f.write("triangles\n")
        for tri in m.loop_triangles:
            f.write(f"{mat_override}\n")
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

export_mesh_smd(mesh_obj, os.path.join(QC_DIR, "luis_ref.smd"), mat_override="luis_mat")

# Inverted-Hull Black Outline
outline_obj = mesh_obj.copy()
outline_obj.data = mesh_obj.data.copy()
outline_obj.name = "Luis_Outline"
bpy.context.collection.objects.link(outline_obj)

bpy.ops.object.select_all(action='DESELECT')
outline_obj.select_set(True)
bpy.context.view_layer.objects.active = outline_obj

odec = outline_obj.modifiers.new(name="OutlineDecimate", type='DECIMATE')
odec.decimate_type = 'COLLAPSE'
odec.ratio = 0.68
odec.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="OutlineDecimate")

OUTLINE_THICKNESS = 0.22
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

export_mesh_smd(outline_obj, os.path.join(QC_DIR, "luis_outline.smd"), mat_override="luis_outline")
print(f"Exported luis_outline.smd (verts={len(outline_obj.data.vertices)}, tris={len(outline_obj.data.polygons)})")
bpy.data.objects.remove(outline_obj, do_unlink=True)

# Ragdoll Physics Collision SMD
phys_bones = [
    ("ValveBiped.Bip01_Pelvis", 7.2),
    ("ValveBiped.Bip01_Spine2", 7.2),
    ("ValveBiped.Bip01_Head1",  6.5),
    ("ValveBiped.Bip01_L_UpperArm", 3.4),
    ("ValveBiped.Bip01_L_Forearm",  2.8),
    ("ValveBiped.Bip01_R_UpperArm", 3.4),
    ("ValveBiped.Bip01_R_Forearm",  2.8),
    ("ValveBiped.Bip01_L_Thigh", 4.2),
    ("ValveBiped.Bip01_L_Calf",  3.5),
    ("ValveBiped.Bip01_R_Thigh", 4.2),
    ("ValveBiped.Bip01_R_Calf",  3.5),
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

with open(os.path.join(QC_DIR, "luis_phys.smd"), "w", encoding="utf-8") as f:
    write_smd_nodes_and_skeleton(f)
    f.write("triangles\n")
    for bname, rad in phys_bones:
        b = arm_data.bones[bname]
        bi = core_idx[bname]
        for v0, v1, v2, n in box_tris(b.head_local, b.tail_local, rad):
            f.write("phys\n")
            for v in (v0, v1, v2):
                f.write(f"{bi} {v.x:.6f} {v.y:.6f} {v.z:.6f} {n.x:.6f} {n.y:.6f} {n.z:.6f} 0.000000 0.000000 1 {bi} 1.000000\n")
    f.write("end\n")

print("LUIS_SMDS_EXPORTED_OK")
