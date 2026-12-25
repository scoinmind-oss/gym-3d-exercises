"""
Shared Blender 3.6 / 4.x 3D Modeling, 2-Bone IK, Equipment & Animation Core
===========================================================================
Convention (Standard Blender Z-Up):
  +Z = Up
  +Y = Forward (character faces +Y by default)
  -X = Character Left
  +X = Character Right
"""

import math
import bpy
from mathutils import Vector, Euler


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_vec(a: Vector, b: Vector, t: float) -> Vector:
    return a.lerp(b, t)


def smoothstep(t):
    x = clamp(t, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def eval_rep_curve(frame, total_frames=96):
    """Standardized rep tempo: Pull/Push -> 0.5s Peak Hold -> Slow Eccentric -> Bottom Stretch."""
    t = ((frame - 1) % total_frames) / float(total_frames)
    bottom_stretch = 0.0
    if t < 0.28:
        p = smoothstep(t / 0.28)
    elif t < 0.48:
        p = 1.0
    elif t < 0.86:
        p = 1.0 - smoothstep((t - 0.48) / 0.38)
    else:
        p = 0.0
        bottom_stretch = math.sin(((t - 0.86) / 0.14) * math.pi)
    return p, bottom_stretch


def solve_ik_2bone(root: Vector, target: Vector, l1: float, l2: float, pole: Vector):
    dv = target - root
    d = dv.length
    u = dv.normalized() if d > 1e-5 else Vector((0.0, 0.0, -1.0))
    d = clamp(d, abs(l1 - l2) + 0.01, l1 + l2 - 0.01)
    a = (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    p = pole - u * pole.dot(u)
    if p.length < 1e-4:
        p = u.cross(Vector((0.0, 0.0, 1.0)) if abs(u.z) < 0.9 else Vector((1.0, 0.0, 0.0)))
    v = p.normalized()
    joint = root + u * a + v * h
    end = root + u * d
    return joint, end


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_material(name, base_color, metallic=0.0, roughness=0.45, emission_color=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission_color is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (*emission_color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def create_standard_materials():
    return {
        "body":      make_material("BodyClay", (0.74, 0.77, 0.82), roughness=0.55),
        "body_dark": make_material("BodyDark", (0.42, 0.46, 0.53), roughness=0.50),
        "shorts":    make_material("Shorts", (0.22, 0.26, 0.34), roughness=0.70),
        "shoe":      make_material("Shoe", (0.16, 0.18, 0.22), roughness=0.60),
        "visor":     make_material("HeadVisor", (0.20, 0.35, 0.52), metallic=0.2, roughness=0.25),
        "steel":     make_material("GymSteel", (0.30, 0.33, 0.38), metallic=0.65, roughness=0.35),
        "chrome":    make_material("ChromeBar", (0.82, 0.85, 0.90), metallic=0.92, roughness=0.18),
        "pad":       make_material("BenchPad", (0.14, 0.16, 0.20), roughness=0.65),
        "mat":       make_material("FloorMat", (0.18, 0.22, 0.28), roughness=0.80),
        "rubber":    make_material("RubberWeight", (0.11, 0.12, 0.14), roughness=0.75),
        "accent":    make_material("PlateAccent", (0.85, 0.22, 0.24), roughness=0.40),
        # Target Muscle Emission Materials by Body Part
        "chest":     make_material("Muscle_Chest", (0.95, 0.26, 0.26), roughness=0.38, emission_color=(0.95, 0.26, 0.26), emission_strength=1.4),
        "back_lat":  make_material("Muscle_BackLat", (0.06, 0.72, 0.65), roughness=0.38, emission_color=(0.06, 0.72, 0.65), emission_strength=1.4),
        "shoulder":  make_material("Muscle_Shoulder", (0.98, 0.48, 0.12), roughness=0.38, emission_color=(0.98, 0.48, 0.12), emission_strength=1.4),
        "arm":       make_material("Muscle_Arm", (0.66, 0.33, 0.96), roughness=0.38, emission_color=(0.66, 0.33, 0.96), emission_strength=1.4),
        "leg_quad":  make_material("Muscle_LegQuad", (0.10, 0.78, 0.48), roughness=0.38, emission_color=(0.10, 0.78, 0.48), emission_strength=1.4),
        "leg_post":  make_material("Muscle_LegPost", (0.94, 0.24, 0.54), roughness=0.38, emission_color=(0.94, 0.24, 0.54), emission_strength=1.4),
    }


def add_box(col, name, center, size, mat, rot_euler=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center, rotation=rot_euler)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def add_sphere(col, name, center, radii, mat, rot_euler=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=1.0, location=center, rotation=rot_euler)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = radii
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_obj(obj, col)
    return obj


def add_segment_cyl(col, name, a: Vector, b: Vector, radius: float, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.0, depth=1.0, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_obj(obj, col)
    place_segment(obj, a, b, radius)
    return obj


def place_segment(obj, a: Vector, b: Vector, radius: float):
    dv = b - a
    length = max(dv.length, 1e-4)
    mid = (a + b) * 0.5
    quat = dv.normalized().to_track_quat("Z", "Y")
    obj.location = mid
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = quat
    obj.scale = (radius, radius, length)


def place_ellipsoid_between(obj, a: Vector, b: Vector, rx: float, ry: float, rz_scale=0.55):
    dv = b - a
    length = max(dv.length, 1e-4)
    mid = (a + b) * 0.5
    quat = dv.normalized().to_track_quat("Z", "Y")
    obj.location = mid
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = quat
    obj.scale = (rx, ry, length * rz_scale)


def keyframe_transform(obj, frame):
    obj.keyframe_insert(data_path="location", frame=frame)
    if obj.rotation_mode == "QUATERNION":
        obj.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    else:
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    obj.keyframe_insert(data_path="scale", frame=frame)


def create_humanoid_parts(col, tag, mats):
    """Creates reusable articulated mannequin parts positioned via per-frame pose updates."""
    zero = Vector((0, 0, 0))
    up = Vector((0, 0, 0.2))
    p = {
        "pelvis":  add_sphere(col, f"{tag}_Pelvis", zero, (0.155, 0.12, 0.105), mats["shorts"]),
        "waist":   add_sphere(col, f"{tag}_Waist", zero, (0.135, 0.105, 0.14), mats["body"]),
        "ribcage": add_sphere(col, f"{tag}_Ribcage", zero, (0.175, 0.125, 0.185), mats["body"]),
        "neck":    add_segment_cyl(col, f"{tag}_Neck", zero, up, 0.05, mats["body"]),
        "head":    add_sphere(col, f"{tag}_Head", zero, (0.095, 0.105, 0.112), mats["body"]),
    }
    for side in ("L", "R"):
        p[f"uarm_{side}"]  = add_segment_cyl(col, f"{tag}_UpperArm_{side}", zero, up, 0.046, mats["body"])
        p[f"farm_{side}"]  = add_segment_cyl(col, f"{tag}_Forearm_{side}", zero, up, 0.038, mats["body"])
        p[f"elbow_{side}"] = add_sphere(col, f"{tag}_Elbow_{side}", zero, (0.044, 0.044, 0.044), mats["body"])
        p[f"hand_{side}"]  = add_sphere(col, f"{tag}_Hand_{side}", zero, (0.040, 0.040, 0.040), mats["body_dark"])
        p[f"thigh_{side}"] = add_segment_cyl(col, f"{tag}_Thigh_{side}", zero, up, 0.072, mats["shorts"])
        p[f"shin_{side}"]  = add_segment_cyl(col, f"{tag}_Shin_{side}", zero, up, 0.050, mats["body"])
        p[f"knee_{side}"]  = add_sphere(col, f"{tag}_Knee_{side}", zero, (0.056, 0.056, 0.056), mats["body"])
        p[f"foot_{side}"]  = add_sphere(col, f"{tag}_Foot_{side}", zero, (0.050, 0.10, 0.040), mats["shoe"])
    return p


def pose_and_keyframe_humanoid(parts, pose, frame):
    """
    pose dict keys:
      pelvis, chest, head,
      sh_L, el_L, hd_L, sh_R, el_R, hd_R,
      hip_L, kn_L, ft_L, hip_R, kn_R, ft_R
    """
    pelvis = pose["pelvis"]
    chest = pose["chest"]
    head = pose["head"]
    mid = pelvis.lerp(chest, 0.42)
    rib = pelvis.lerp(chest, 0.78)
    neck_top = chest.lerp(head, 0.58)

    parts["pelvis"].location = pelvis
    place_ellipsoid_between(parts["waist"], pelvis, chest, 0.135, 0.105, 0.34)
    parts["waist"].location = mid
    place_ellipsoid_between(parts["ribcage"], pelvis, chest, 0.175, 0.125, 0.42)
    parts["ribcage"].location = rib
    place_segment(parts["neck"], chest, neck_top, 0.050)
    parts["head"].location = head

    for side in ("L", "R"):
        place_segment(parts[f"uarm_{side}"], pose[f"sh_{side}"], pose[f"el_{side}"], 0.046)
        place_segment(parts[f"farm_{side}"], pose[f"el_{side}"], pose[f"hd_{side}"], 0.038)
        parts[f"elbow_{side}"].location = pose[f"el_{side}"]
        parts[f"hand_{side}"].location = pose[f"hd_{side}"]
        place_segment(parts[f"thigh_{side}"], pose[f"hip_{side}"], pose[f"kn_{side}"], 0.072)
        place_segment(parts[f"shin_{side}"], pose[f"kn_{side}"], pose[f"ft_{side}"], 0.050)
        parts[f"knee_{side}"].location = pose[f"kn_{side}"]
        parts[f"foot_{side}"].location = pose[f"ft_{side}"]

    for obj in parts.values():
        keyframe_transform(obj, frame)


def add_dumbbell_parts(col, name, mats):
    z = Vector((0, 0, 0))
    u = Vector((0, 0, 0.2))
    return {
        "shaft":  add_segment_cyl(col, f"{name}_Shaft", z, u, 0.015, mats["chrome"]),
        "plateA": add_segment_cyl(col, f"{name}_PlateA", z, u, 0.062, mats["rubber"]),
        "plateB": add_segment_cyl(col, f"{name}_PlateB", z, u, 0.062, mats["rubber"]),
    }


def place_and_keyframe_dumbbell(db, center: Vector, axis: Vector, frame):
    ax = axis.normalized()
    place_segment(db["shaft"], center - ax * 0.12, center + ax * 0.12, 0.015)
    place_segment(db["plateA"], center + ax * 0.075, center + ax * 0.125, 0.062)
    place_segment(db["plateB"], center - ax * 0.125, center - ax * 0.075, 0.062)
    for o in db.values():
        keyframe_transform(o, frame)


def add_barbell_parts(col, name, mats, half_len=0.82):
    z = Vector((0, 0, 0))
    u = Vector((1, 0, 0))
    return {
        "half_len": half_len,
        "bar":    add_segment_cyl(col, f"{name}_Bar", z, u, 0.016, mats["chrome"]),
        "plateL": add_segment_cyl(col, f"{name}_PlateL", z, u, 0.18, mats["rubber"]),
        "plateR": add_segment_cyl(col, f"{name}_PlateR", z, u, 0.18, mats["rubber"]),
    }


def place_and_keyframe_barbell(bb, center: Vector, frame):
    hl = bb["half_len"]
    ax = Vector((1, 0, 0))
    place_segment(bb["bar"], center - ax * hl, center + ax * hl, 0.016)
    place_segment(bb["plateL"], center - ax * (hl - 0.08), center - ax * (hl - 0.14), 0.18)
    place_segment(bb["plateR"], center + ax * (hl - 0.14), center + ax * (hl - 0.08), 0.18)
    for k in ("bar", "plateL", "plateR"):
        keyframe_transform(bb[k], frame)


def add_smith_frame(col, tag, ox, mats):
    add_box(col, f"{tag}_PostL", ox(-0.68, 0.18, 1.05), (0.06, 0.06, 2.10), mats["steel"])
    add_box(col, f"{tag}_PostR", ox( 0.68, 0.18, 1.05), (0.06, 0.06, 2.10), mats["steel"])
    add_box(col, f"{tag}_RailL", ox(-0.62, 0.18, 1.05), (0.025, 0.025, 2.04), mats["chrome"])
    add_box(col, f"{tag}_RailR", ox( 0.62, 0.18, 1.05), (0.025, 0.025, 2.04), mats["chrome"])
    add_box(col, f"{tag}_TopBeam", ox(0, 0.18, 2.08), (1.44, 0.08, 0.07), mats["steel"])
    add_box(col, f"{tag}_BaseL", ox(-0.68, 0.05, 0.03), (0.08, 1.15, 0.06), mats["steel"])
    add_box(col, f"{tag}_BaseR", ox( 0.68, 0.05, 0.03), (0.08, 1.15, 0.06), mats["steel"])
