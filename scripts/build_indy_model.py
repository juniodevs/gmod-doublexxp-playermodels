import bpy
import bmesh
import json
import math
import os
from mathutils import Vector, Matrix, Euler

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB_PATH = os.path.join(REPO_ROOT, "assets", "raw", "indy_raw.glb")
F_ANM_JSON = os.path.join(REPO_ROOT, "scripts", "f_anm_bones.json")
QC_DIR = os.path.join(REPO_ROOT, "source", "qc")
TEX_DIR = os.path.join(REPO_ROOT, "source", "textures")
BLEND_OUT = os.path.join(REPO_ROOT, "blender", "indy_rigged.blend")

os.makedirs(QC_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)

SCALE = 60.0  # 1.1487 * 60 = ~68.9 Hammer units (clean GMod playermodel height)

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

def ipt(x, y, z):
    return Vector((x * SCALE, y * SCALE, z * SCALE))

# Exact Indy joint coordinates (native GLB already faces -Y, Left=+X, A-pose!)
indy_world_pos = {
    "ValveBiped.Bip01_Pelvis":        ipt(0.0,   0.015, 0.540),
    "ValveBiped.Bip01_Spine":         ipt(0.0,   0.015, 0.600),
    "ValveBiped.Bip01_Spine1":        ipt(0.0,   0.015, 0.660),
    "ValveBiped.Bip01_Spine2":        ipt(0.0,   0.015, 0.720),
    "ValveBiped.Bip01_Spine4":        ipt(0.0,   0.015, 0.790),
    "ValveBiped.Bip01_Neck1":         ipt(0.0,   0.015, 0.835),
    "ValveBiped.Bip01_Head1":         ipt(0.0,   0.015, 0.885),
    "ValveBiped.forward":             ipt(0.0,   0.015, 0.885),

    "ValveBiped.Bip01_L_Clavicle":    ipt(0.035, 0.015, 0.800),
    "ValveBiped.Bip01_L_UpperArm":    ipt(0.132, 0.015, 0.785),
    "ValveBiped.Bip01_L_Forearm":     ipt(0.222, 0.020, 0.685),
    "ValveBiped.Bip01_L_Hand":        ipt(0.305, 0.010, 0.595),
    "ValveBiped.Anim_Attachment_LH":  ipt(0.345, 0.008, 0.550),

    "ValveBiped.Bip01_R_Clavicle":    ipt(-0.035, 0.015, 0.800),
    "ValveBiped.Bip01_R_UpperArm":    ipt(-0.132, 0.015, 0.785),
    "ValveBiped.Bip01_R_Forearm":     ipt(-0.222, 0.020, 0.685),
    "ValveBiped.Bip01_R_Hand":        ipt(-0.305, 0.010, 0.595),
    "ValveBiped.Anim_Attachment_RH":  ipt(-0.345, 0.008, 0.550),

    "ValveBiped.Bip01_L_Thigh":       ipt(0.078, 0.015, 0.485),
    "ValveBiped.Bip01_L_Calf":        ipt(0.076, 0.012, 0.275),
    "ValveBiped.Bip01_L_Foot":        ipt(0.078, 0.020, 0.095),
    "ValveBiped.Bip01_L_Toe0":        ipt(0.078, -0.095, 0.025),

    "ValveBiped.Bip01_R_Thigh":       ipt(-0.078, 0.015, 0.485),
    "ValveBiped.Bip01_R_Calf":        ipt(-0.076, 0.012, 0.275),
    "ValveBiped.Bip01_R_Foot":        ipt(-0.078, 0.020, 0.095),
    "ValveBiped.Bip01_R_Toe0":        ipt(-0.078, -0.095, 0.025),
}

# Align f_anm arm direction to Indy's exact A-pose arm vector (minimal ~10 deg correction!)
def arm_align_rot(upper_name, forearm_name):
    p_up_f = f_world_mat[core_idx[upper_name]].to_translation()
    p_fo_f = f_world_mat[core_idx[forearm_name]].to_translation()
    v_anm = (p_fo_f - p_up_f).normalized()
    v_indy = (indy_world_pos[forearm_name] - indy_world_pos[upper_name]).normalized()
    return v_anm.rotation_difference(v_indy).to_matrix().to_4x4()

R_arm_L = arm_align_rot("ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Forearm")
R_arm_R = arm_align_rot("ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Forearm")

# Jigglebones: 4 pleated skirt panels + hoodie hood + 2 cross earrings!
JIGGLE_BONES = [
    ("indy_skirt_F",   "ValveBiped.Bip01_Pelvis", ipt(0.000, -0.065, 0.565), ipt(0.000, -0.105, 0.435)),
    ("indy_skirt_B",   "ValveBiped.Bip01_Pelvis", ipt(0.000,  0.075, 0.565), ipt(0.000,  0.115, 0.435)),
    ("indy_skirt_L",   "ValveBiped.Bip01_Pelvis", ipt(0.090,  0.005, 0.565), ipt(0.135,  0.005, 0.435)),
    ("indy_skirt_R",   "ValveBiped.Bip01_Pelvis", ipt(-0.090, 0.005, 0.565), ipt(-0.135, 0.005, 0.435)),
    ("indy_hood",      "ValveBiped.Bip01_Spine4", ipt(0.000,  0.065, 0.805), ipt(0.000,  0.145, 0.745)),
    ("indy_earring_L", "ValveBiped.Bip01_Head1",  ipt(0.088,  0.005, 0.900), ipt(0.088,  0.005, 0.835)),
    ("indy_earring_R", "ValveBiped.Bip01_Head1",  ipt(-0.088, 0.005, 0.900), ipt(-0.088, 0.005, 0.835)),
]

L_ARM_SET = {"ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Forearm", "ValveBiped.Bip01_L_Hand", "ValveBiped.Anim_Attachment_LH"}
R_ARM_SET = {"ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Forearm", "ValveBiped.Bip01_R_Hand", "ValveBiped.Anim_Attachment_RH"}

i_world_mat = {}
for b in core_bones:
    name = b["name"]
    f_rot_mat = f_world_mat[b["index"]].to_3x3().to_4x4()
    if name in L_ARM_SET:
        rot_mat = R_arm_L @ f_rot_mat
    elif name in R_ARM_SET:
        rot_mat = R_arm_R @ f_rot_mat
    else:
        rot_mat = f_rot_mat
    i_world_mat[b["index"]] = Matrix.Translation(indy_world_pos[name]) @ rot_mat

for jname, pname, jhead, jtail in JIGGLE_BONES:
    idx = len(core_bones)
    p_idx = core_idx[pname]
    core_idx[jname] = idx
    direction = (jtail - jhead).normalized()
    q = Vector((1.0, 0.0, 0.0)).rotation_difference(direction)
    i_world_mat[idx] = Matrix.Translation(jhead) @ q.to_matrix().to_4x4()
    core_bones.append({
        "index": idx,
        "name": jname,
        "parent": p_idx,
        "f_pos": Vector((0, 0, 0)),
        "f_rot": Euler((0, 0, 0), 'XYZ'),
        "is_jiggle": True,
    })

i_local_smd = {}
for b in core_bones:
    idx, p = b["index"], b["parent"]
    ml = i_world_mat[idx] if p == -1 else (i_world_mat[p].inverted() @ i_world_mat[idx])
    i_local_smd[idx] = (ml.to_translation(), ml.to_euler('XYZ'))

# === LOAD & CLEAN INDY MESH ===
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)

mesh_obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh_obj.name = "Indy_Mesh"

bpy.context.view_layer.objects.active = mesh_obj
mesh_obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Export textures (BaseColor + DirectX-flipped Normal) as TGA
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
        diff_out = os.path.join(TEX_DIR, "indy_diffuse.tga")
        if not os.path.exists(diff_out):
            save_tga(img, diff_out, invert_green=False)
    elif img.name == "Image_2":
        norm_out = os.path.join(TEX_DIR, "indy_normal.tga")
        if not os.path.exists(norm_out):
            save_tga(img, norm_out, invert_green=True)

# Merge UV-seam duplicate vertices & fix normals BEFORE decimation (prevents shin/skirt tears!)
bm = bmesh.new()
bm.from_mesh(mesh_obj.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(mesh_obj.data)
bm.free()
mesh_obj.data.update()

# Restore fuller, less-skinny PS1 proportions (widen X/Y cleanly across body, slightly gentler on head)
for v in mesh_obj.data.vertices:
    z_m = v.co.z
    if z_m < 0.84:
        v.co.x *= 1.18
        v.co.y *= 1.16
    else:
        # Smoothly transition from 1.18 body to 1.08 head so face stays natural and cute
        t_h = min(1.0, (z_m - 0.84) / 0.10)
        sx = 1.18 * (1.0 - t_h) + 1.08 * t_h
        sy = 1.16 * (1.0 - t_h) + 1.08 * t_h
        v.co.x *= sx
        v.co.y *= sy
mesh_obj.data.update()

mesh_obj.scale = (SCALE, SCALE, SCALE)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
verts_z = [v.co.z for v in mesh_obj.data.vertices]
mesh_obj.location.z = -min(verts_z)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

dec = mesh_obj.modifiers.new(name="Decimate", type='DECIMATE')
dec.decimate_type = 'COLLAPSE'
dec.ratio = 0.72
dec.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="Decimate")

if len(mesh_obj.data.materials) > 0 and mesh_obj.data.materials[0]:
    mesh_obj.data.materials[0].name = "indy_mat"
else:
    mesh_obj.data.materials.append(bpy.data.materials.new("indy_mat"))

# === BUILD BLENDER SKINNING ARMATURE ===
DEFORM_SPECS = [
    ("ValveBiped.Bip01_Pelvis",    None,                         ipt(0.0,   0.015, 0.540), ipt(0.0,   0.015, 0.600)),
    ("ValveBiped.Bip01_Spine",     "ValveBiped.Bip01_Pelvis",    ipt(0.0,   0.015, 0.600), ipt(0.0,   0.015, 0.660)),
    ("ValveBiped.Bip01_Spine1",    "ValveBiped.Bip01_Spine",     ipt(0.0,   0.015, 0.660), ipt(0.0,   0.015, 0.720)),
    ("ValveBiped.Bip01_Spine2",    "ValveBiped.Bip01_Spine1",    ipt(0.0,   0.015, 0.720), ipt(0.0,   0.015, 0.790)),
    ("ValveBiped.Bip01_Spine4",    "ValveBiped.Bip01_Spine2",    ipt(0.0,   0.015, 0.790), ipt(0.0,   0.015, 0.835)),
    ("ValveBiped.Bip01_Neck1",     "ValveBiped.Bip01_Spine4",    ipt(0.0,   0.015, 0.835), ipt(0.0,   0.015, 0.885)),
    ("ValveBiped.Bip01_Head1",     "ValveBiped.Bip01_Neck1",     ipt(0.0,   0.015, 0.885), ipt(0.0,   0.015, 1.120)),

    ("ValveBiped.Bip01_L_Clavicle", "ValveBiped.Bip01_Spine4",     ipt(0.035, 0.015, 0.800), ipt(0.132, 0.015, 0.785)),
    ("ValveBiped.Bip01_L_UpperArm", "ValveBiped.Bip01_L_Clavicle", ipt(0.132, 0.015, 0.785), ipt(0.222, 0.020, 0.685)),
    ("ValveBiped.Bip01_L_Forearm",  "ValveBiped.Bip01_L_UpperArm", ipt(0.222, 0.020, 0.685), ipt(0.305, 0.010, 0.595)),
    ("ValveBiped.Bip01_L_Hand",     "ValveBiped.Bip01_L_Forearm",  ipt(0.305, 0.010, 0.595), ipt(0.385, 0.005, 0.515)),

    ("ValveBiped.Bip01_R_Clavicle", "ValveBiped.Bip01_Spine4",     ipt(-0.035, 0.015, 0.800), ipt(-0.132, 0.015, 0.785)),
    ("ValveBiped.Bip01_R_UpperArm", "ValveBiped.Bip01_R_Clavicle", ipt(-0.132, 0.015, 0.785), ipt(-0.222, 0.020, 0.685)),
    ("ValveBiped.Bip01_R_Forearm",  "ValveBiped.Bip01_R_UpperArm", ipt(-0.222, 0.020, 0.685), ipt(-0.305, 0.010, 0.595)),
    ("ValveBiped.Bip01_R_Hand",     "ValveBiped.Bip01_R_Forearm",  ipt(-0.305, 0.010, 0.595), ipt(-0.385, 0.005, 0.515)),

    ("ValveBiped.Bip01_L_Thigh", "ValveBiped.Bip01_Pelvis",  ipt(0.078, 0.015, 0.485), ipt(0.076, 0.012, 0.275)),
    ("ValveBiped.Bip01_L_Calf",  "ValveBiped.Bip01_L_Thigh", ipt(0.076, 0.012, 0.275), ipt(0.078, 0.020, 0.095)),
    ("ValveBiped.Bip01_L_Foot",  "ValveBiped.Bip01_L_Calf",  ipt(0.078, 0.020, 0.095), ipt(0.078, -0.095, 0.025)),
    ("ValveBiped.Bip01_L_Toe0",  "ValveBiped.Bip01_L_Foot",  ipt(0.078, -0.095, 0.025), ipt(0.078, -0.145, 0.020)),

    ("ValveBiped.Bip01_R_Thigh", "ValveBiped.Bip01_Pelvis",  ipt(-0.078, 0.015, 0.485), ipt(-0.076, 0.012, 0.275)),
    ("ValveBiped.Bip01_R_Calf",  "ValveBiped.Bip01_R_Thigh", ipt(-0.076, 0.012, 0.275), ipt(-0.078, 0.020, 0.095)),
    ("ValveBiped.Bip01_R_Foot",  "ValveBiped.Bip01_R_Calf",  ipt(-0.078, 0.020, 0.095), ipt(-0.078, -0.095, 0.025)),
    ("ValveBiped.Bip01_R_Toe0",  "ValveBiped.Bip01_R_Foot",  ipt(-0.078, -0.095, 0.025), ipt(-0.078, -0.145, 0.020)),
]

arm_data = bpy.data.armatures.new("Indy_ValveBiped_Rig")
arm_obj = bpy.data.objects.new("Indy_ValveBiped_Rig", arm_data)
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

# === STRICT ANATOMICAL WEIGHT CLEANUP + SKIRT / HOOD / EARRING JIGGLEBONES ===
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
skirt_verts = 0
hood_verts = 0
earring_verts = 0

for v in mesh_obj.data.vertices:
    x, y, z = v.co.x / SCALE, v.co.y / SCALE, v.co.z / SCALE

    # 1. Head, Hair & Cross Earrings (z > 0.845)
    if z > 0.845:
        for g in list(v.groups):
            bn = vg_names[g.group]
            if bn not in ("ValveBiped.Bip01_Head1", "ValveBiped.Bip01_Neck1", "indy_earring_L", "indy_earring_R"):
                vg_by_name[bn].remove([v.index])
        # Cross earrings hanging on sides of face (z in 0.845..0.905, |x| in 0.068..0.115, y in -0.03..0.04)
        if z < 0.902 and 0.068 < abs(x) < 0.118 and -0.035 < y < 0.045:
            t_ear = min(1.0, (0.902 - z) / 0.035)
            jbone = "indy_earring_L" if x > 0 else "indy_earring_R"
            vg_by_name[jbone].add([v.index], t_ear * 0.85, 'REPLACE')
            vg_by_name["ValveBiped.Bip01_Head1"].add([v.index], 1.0 - t_ear * 0.85, 'REPLACE')
            earring_verts += 1
        elif sum(g.weight for g in v.groups) < 1e-5:
            vg_by_name["ValveBiped.Bip01_Head1"].add([v.index], 1.0, 'REPLACE')
        continue

    # 2. Hoodie hood on the back (z in 0.72..0.85, y > 0.072, |x| < 0.12)
    if 0.715 < z < 0.850 and y > 0.072 and abs(x) < 0.125:
        t_hood = min(1.0, (y - 0.072) / 0.045)
        for g in list(v.groups):
            bn = vg_names[g.group]
            if "Arm" in bn or "Head" in bn:
                vg_by_name[bn].remove([v.index])
        vg_by_name["indy_hood"].add([v.index], t_hood * 0.85, 'REPLACE')
        vg_by_name["ValveBiped.Bip01_Spine4"].add([v.index], 1.0 - t_hood * 0.85, 'REPLACE')
        hood_verts += 1
        continue

    # 3. Pleated Skirt (z in 0.43..0.57, outer flare away from thighs, |x| < 0.165 so arms/hands are untouched!)
    if 0.425 < z < 0.568 and abs(x) < 0.160:
        # Outer radius from center (0, 0.015) — skirt hem sits outside the thighs
        rx = x
        ry = y - 0.015
        rad = math.hypot(rx, ry)
        if rad > 0.072:
            # Blend from waistband (z=0.568 -> 0% jiggle) down to hem (z=0.45 -> 75% jiggle)
            t_sk = min(1.0, max(0.0, (0.568 - z) / 0.115)) * 0.78
            if t_sk > 0.05:
                # Choose dominant quadrant bone (F/B/L/R)
                if abs(rx) > abs(ry):
                    jbone = "indy_skirt_L" if rx > 0 else "indy_skirt_R"
                else:
                    jbone = "indy_skirt_F" if ry < 0 else "indy_skirt_B"
                # Remove arm/hand bleed from skirt
                for g in list(v.groups):
                    bn = vg_names[g.group]
                    if "Arm" in bn or "Hand" in bn:
                        vg_by_name[bn].remove([v.index])
                # Blend jigglebone with Pelvis (keeps skirt smooth & prevents leg-clipping stretch)
                vg_by_name[jbone].add([v.index], t_sk, 'REPLACE')
                vg_by_name["ValveBiped.Bip01_Pelvis"].add([v.index], 1.0 - t_sk, 'REPLACE')
                for g in list(v.groups):
                    bn = vg_names[g.group]
                    if bn not in (jbone, "ValveBiped.Bip01_Pelvis"):
                        vg_by_name[bn].remove([v.index])
                skirt_verts += 1
                continue

    # 4. Arms & Hands isolation (|x| > 0.190 and z in 0.47..0.82)
    if abs(x) > 0.190 and 0.47 < z < 0.82:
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

    # 5. Chunky Sneakers rigid Foot lock (z < 0.155): keep sneaker 100% solid on Foot (no Toe0 split!)
    if z < 0.155:
        side = "_L_" if x >= 0 else "_R_"
        foot_b = f"ValveBiped.Bip01{side}Foot"
        calf_b = f"ValveBiped.Bip01{side}Calf"
        for g in list(v.groups):
            vg_by_name[vg_names[g.group]].remove([v.index])
        if z < 0.125:
            vg_by_name[foot_b].add([v.index], 1.0, 'REPLACE')
        else:
            # Smooth ankle cuff blend (0.125..0.155) from Foot to Calf
            t_c = (z - 0.125) / 0.030
            vg_by_name[calf_b].add([v.index], t_c, 'REPLACE')
            vg_by_name[foot_b].add([v.index], 1.0 - t_c, 'REPLACE')
        continue

    # 6. Legs strict L/R separation (z < 0.44)
    if z < 0.44 and abs(x) > 0.012:
        bad_prefix = "_R_" if x > 0 else "_L_"
        for g in list(v.groups):
            bn = vg_names[g.group]
            if bad_prefix in bn:
                vg_by_name[bn].remove([v.index])

    # 6. Fallback for any unweighted vertex
    if sum(g.weight for g in v.groups) < 1e-5:
        best_bone = min(bone_segs, key=lambda bs: point_to_segment_dist(v.co, bs[1], bs[2]))[0]
        vg_by_name[best_bone].add([v.index], 1.0, 'REPLACE')
        fixed_unweighted += 1

# Re-enable deform on jigglebones for Blender file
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
print(f"Saved {BLEND_OUT} (verts={len(mesh_obj.data.vertices)}, tris={len(mesh_obj.data.polygons)}, skirt={skirt_verts}, hood={hood_verts}, earrings={earring_verts}, fixed_unweighted={fixed_unweighted})")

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
        pos, rot = i_local_smd[b["index"]]
        f.write(f"{b['index']} {pos.x:.6f} {pos.y:.6f} {pos.z:.6f} {rot.x:.6f} {rot.y:.6f} {rot.z:.6f}\n")
    f.write("end\n")

with open(os.path.join(QC_DIR, "indy_idle.smd"), "w", encoding="utf-8") as f:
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

export_mesh_smd(mesh_obj, os.path.join(QC_DIR, "indy_ref.smd"), mat_override="indy_mat")

# Inverted-Hull Outline Mesh (identical weights, crisp 0.22u silhouette)
outline_obj = mesh_obj.copy()
outline_obj.data = mesh_obj.data.copy()
outline_obj.name = "Indy_Outline"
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

export_mesh_smd(outline_obj, os.path.join(QC_DIR, "indy_outline.smd"), mat_override="indy_outline")
print(f"Exported indy_outline.smd (verts={len(outline_obj.data.vertices)}, tris={len(outline_obj.data.polygons)})")
bpy.data.objects.remove(outline_obj, do_unlink=True)

# Ragdoll Physics Collision SMD
phys_bones = [
    ("ValveBiped.Bip01_Pelvis", 6.5),
    ("ValveBiped.Bip01_Spine2", 6.5),
    ("ValveBiped.Bip01_Head1",  6.0),
    ("ValveBiped.Bip01_L_UpperArm", 3.0),
    ("ValveBiped.Bip01_L_Forearm",  2.5),
    ("ValveBiped.Bip01_R_UpperArm", 3.0),
    ("ValveBiped.Bip01_R_Forearm",  2.5),
    ("ValveBiped.Bip01_L_Thigh", 3.8),
    ("ValveBiped.Bip01_L_Calf",  3.0),
    ("ValveBiped.Bip01_R_Thigh", 3.8),
    ("ValveBiped.Bip01_R_Calf",  3.0),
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

with open(os.path.join(QC_DIR, "indy_phys.smd"), "w", encoding="utf-8") as f:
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

print("INDY_SMDS_EXPORTED_OK")
