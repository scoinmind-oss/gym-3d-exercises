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
from mathutils import Vector, Matrix, Euler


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


# Fixed shoulder-to-hand radius for a consistent 155-degree soft elbow on fly movements (0.31/0.29 m limbs).
FLY_REACH = math.sqrt(0.31 ** 2 + 0.29 ** 2 - 2.0 * 0.31 * 0.29 * math.cos(math.radians(155.0)))


def fly_point(shoulder: Vector, direction: Vector, reach: float = FLY_REACH) -> Vector:
    d = direction.normalized() if direction.length > 1e-5 else Vector((0.0, 1.0, 0.0))
    return shoulder + d * reach


def basis_quat(side_x: Vector, fwd_y: Vector, up_z: Vector):
    """Build an orthonormal rotation quaternion from local (X=right, Y=forward, Z=up) axes."""
    z = up_z.normalized() if up_z.length > 1e-5 else Vector((0.0, 0.0, 1.0))
    x = side_x - z * side_x.dot(z)
    if x.length < 1e-5:
        x = Vector((1.0, 0.0, 0.0)) if abs(z.x) < 0.9 else Vector((0.0, 1.0, 0.0))
        x = x - z * x.dot(z)
    x.normalize()
    y = z.cross(x).normalized()
    if fwd_y.length > 1e-5 and y.dot(fwd_y) < 0.0:
        x = -x
        y = -y
    mat = Matrix((
        (x.x, y.x, z.x),
        (x.y, y.y, z.y),
        (x.z, y.z, z.z),
    ))
    return mat.to_quaternion()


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


def make_material(
    name,
    base_color,
    metallic=0.0,
    roughness=0.45,
    emission_color=None,
    emission_strength=0.0,
    coat=0.0,
    alpha=1.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat > 0.0:
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        elif "Clearcoat" in bsdf.inputs:
            bsdf.inputs["Clearcoat"].default_value = coat
    if alpha < 1.0 and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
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
        "body":         make_material("BodyClay", (0.74, 0.77, 0.82), roughness=0.48, coat=0.08),
        "vest":         make_material("BodyVest", (0.85, 0.88, 0.93), roughness=0.44, coat=0.10),
        "joint":        make_material("JointCap", (0.50, 0.56, 0.65), roughness=0.40, metallic=0.12),
        "body_dark":    make_material("BodyDark", (0.40, 0.44, 0.52), roughness=0.46),
        "shorts":       make_material("Shorts", (0.21, 0.25, 0.33), roughness=0.68),
        "shoe":         make_material("Shoe", (0.15, 0.17, 0.21), roughness=0.52, coat=0.12),
        "sole":         make_material("ShoeSole", (0.46, 0.50, 0.57), roughness=0.65),
        "visor":        make_material("HeadVisor", (0.18, 0.34, 0.52), metallic=0.28, roughness=0.18, coat=0.45),
        "steel":        make_material("GymSteel", (0.28, 0.31, 0.37), metallic=0.72, roughness=0.34),
        "chrome":       make_material("ChromeBar", (0.84, 0.87, 0.92), metallic=0.95, roughness=0.14),
        "pad":          make_material("BenchPad", (0.13, 0.15, 0.19), roughness=0.58, coat=0.06),
        "mat":          make_material("FloorMat", (0.17, 0.22, 0.29), roughness=0.78),
        "rubber":       make_material("RubberWeight", (0.10, 0.11, 0.13), roughness=0.72),
        "accent":       make_material("PlateAccent", (0.86, 0.21, 0.24), roughness=0.34, metallic=0.15),
        "studio_floor": make_material("StudioFloor", (0.10, 0.115, 0.145), roughness=0.86),
        # Target Muscle Emission Materials by Body Part
        "chest":        make_material("Muscle_Chest", (0.95, 0.26, 0.26), roughness=0.34, emission_color=(0.95, 0.26, 0.26), emission_strength=1.55),
        "back_lat":     make_material("Muscle_BackLat", (0.06, 0.74, 0.66), roughness=0.34, emission_color=(0.06, 0.74, 0.66), emission_strength=1.55),
        "shoulder":     make_material("Muscle_Shoulder", (0.98, 0.48, 0.12), roughness=0.34, emission_color=(0.98, 0.48, 0.12), emission_strength=1.55),
        "arm":          make_material("Muscle_Arm", (0.66, 0.33, 0.96), roughness=0.34, emission_color=(0.66, 0.33, 0.96), emission_strength=1.55),
        "leg_quad":     make_material("Muscle_LegQuad", (0.10, 0.78, 0.48), roughness=0.34, emission_color=(0.10, 0.78, 0.48), emission_strength=1.55),
        "leg_post":     make_material("Muscle_LegPost", (0.94, 0.24, 0.54), roughness=0.34, emission_color=(0.94, 0.24, 0.54), emission_strength=1.55),
        # Beginner Visual Teaching Guides (3D trajectories & stability anchors)
        "guide_cyan":   make_material("Guide_Trajectory", (0.16, 0.78, 0.95), roughness=0.25, emission_color=(0.16, 0.78, 0.95), emission_strength=1.8),
        "guide_green":  make_material("Guide_Anchor", (0.20, 0.84, 0.50), roughness=0.25, emission_color=(0.20, 0.84, 0.50), emission_strength=1.5, alpha=0.45),
    }


def _set_auto_smooth(obj, angle_deg=35.0):
    bpy.ops.object.shade_smooth()
    angle = math.radians(angle_deg)
    if hasattr(bpy.ops.object, "shade_auto_smooth"):
        try:
            bpy.ops.object.shade_auto_smooth(angle=angle)
            return
        except Exception:
            pass
    if hasattr(obj.data, "use_auto_smooth"):
        obj.data.use_auto_smooth = True
        if hasattr(obj.data, "auto_smooth_angle"):
            obj.data.auto_smooth_angle = angle


def _apply_bevel(obj, size, bevel_ratio=0.08, segments=3):
    min_dim = min(abs(size[0]), abs(size[1]), abs(size[2]))
    width = clamp(min_dim * bevel_ratio, 0.003, 0.016)
    if width <= 0.0 or not hasattr(obj, "modifiers"):
        return
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.use_clamp_overlap = True
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30.0)


def add_box(col, name, center, size, mat, rot_euler=(0.0, 0.0, 0.0), bevel=True):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center, rotation=rot_euler)
    obj = bpy.context.active_object
    obj.name = name
    # Bake dimensions into vertices so Bevel operates at true 1:1 world scale (no stretched chamfers).
    if hasattr(obj.data, "vertices") and obj.data.vertices:
        sx, sy, sz = size
        for v in obj.data.vertices:
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
        obj.scale = (1.0, 1.0, 1.0)
    else:
        obj.scale = size
    obj.data.materials.append(mat)
    if bevel:
        _apply_bevel(obj, size)
        _set_auto_smooth(obj, 35.0)
    link_obj(obj, col)
    return obj


def add_sphere(col, name, center, radii, mat, rot_euler=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1.0, location=center, rotation=rot_euler)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = radii
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_obj(obj, col)
    return obj


def add_segment_cyl(col, name, a: Vector, b: Vector, radius: float, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=1.0, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_obj(obj, col)
    place_segment(obj, a, b, radius)
    return obj


def add_taper_limb(col, name, a: Vector, b: Vector, r_start: float, r_end: float, mat):
    """Creates a smooth anatomical tapered frustum from a (r_start) to b (r_end)."""
    base_r = max(r_start, r_end, 1e-4)
    bpy.ops.mesh.primitive_cone_add(
        vertices=24,
        radius1=r_start / base_r,
        radius2=r_end / base_r,
        depth=1.0,
        location=(0, 0, 0),
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_obj(obj, col)
    place_segment(obj, a, b, base_r)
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


def animate_muscle(obj, base_scale, location: Vector, p: float, frame: int, rot_quat=None):
    """Positions and dynamically swells a target muscle mesh with contraction intensity p (0..1)."""
    swell = 1.0 + 0.11 * clamp(p, 0.0, 1.0)
    obj.location = location
    if rot_quat is not None:
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = rot_quat
    obj.scale = (base_scale[0] * swell, base_scale[1] * swell, base_scale[2] * (1.0 + 0.05 * clamp(p, 0.0, 1.0)))
    keyframe_transform(obj, frame)


def add_trajectory_curve(col, name, points, mats):
    """Builds a smooth glowing 3D trajectory ribbon with Start/End anchor beads."""
    if len(points) < 2:
        return None
    curve_data = bpy.data.curves.new(name=f"{name}_Data", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.0065
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new(type="POLY")
    spline.points.add(len(points) - 1)
    for idx, pt in enumerate(points):
        spline.points[idx].co = (pt.x, pt.y, pt.z, 1.0)
    curve_obj = bpy.data.objects.new(name, curve_data)
    curve_data.materials.append(mats["guide_cyan"])
    col.objects.link(curve_obj)
    add_sphere(col, f"{name}_Start", points[0], (0.017, 0.017, 0.017), mats["guide_cyan"])
    add_sphere(col, f"{name}_End", points[-1], (0.020, 0.020, 0.020), mats["guide_green"])
    return curve_obj


def add_alignment_bar(col, name, a: Vector, b: Vector, mats, radius=0.006):
    return add_segment_cyl(col, name, a, b, radius, mats["guide_green"])


def add_pivot_halo(col, name, center: Vector, mats, radius=0.056):
    return add_sphere(col, name, center, (radius, radius, radius), mats["guide_green"])


def create_humanoid_parts(col, tag, mats, foot_mode="standard"):
    """Creates studio-grade articulated mannequin parts with orientation cues & tapered limbs."""
    zero = Vector((0, 0, 0))
    up = Vector((0, 0, 0.2))
    p = {
        "_foot_mode": foot_mode,
        "pelvis":      add_sphere(col, f"{tag}_Pelvis", zero, (0.155, 0.120, 0.105), mats["shorts"]),
        "waistband":   add_sphere(col, f"{tag}_Waistband", zero, (0.144, 0.114, 0.032), mats["shoe"]),
        "waist":       add_sphere(col, f"{tag}_Waist", zero, (0.135, 0.105, 0.140), mats["body"]),
        "ribcage":     add_sphere(col, f"{tag}_Ribcage", zero, (0.175, 0.125, 0.185), mats["body"]),
        "chest_vest":  add_sphere(col, f"{tag}_ChestVest", zero, (0.140, 0.104, 0.142), mats["vest"]),
        "spine_strip": add_segment_cyl(col, f"{tag}_SpineStrip", zero, up, 0.013, mats["body_dark"]),
        "neck":        add_taper_limb(col, f"{tag}_Neck", zero, up, 0.054, 0.046, mats["body"]),
        "head":        add_sphere(col, f"{tag}_Head", zero, (0.095, 0.105, 0.112), mats["body"]),
        "visor":       add_box(col, f"{tag}_Visor", zero, (0.112, 0.042, 0.036), mats["visor"], bevel=True),
    }
    for side in ("L", "R"):
        p[f"clav_{side}"]  = add_segment_cyl(col, f"{tag}_Clavicle_{side}", zero, up, 0.054, mats["body"])
        p[f"sh_{side}"]    = add_sphere(col, f"{tag}_Shoulder_{side}", zero, (0.062, 0.062, 0.064), mats["body"])
        p[f"uarm_{side}"]  = add_taper_limb(col, f"{tag}_UpperArm_{side}", zero, up, 0.050, 0.040, mats["body"])
        p[f"farm_{side}"]  = add_taper_limb(col, f"{tag}_Forearm_{side}", zero, up, 0.041, 0.032, mats["body"])
        p[f"elbow_{side}"] = add_sphere(col, f"{tag}_Elbow_{side}", zero, (0.044, 0.044, 0.044), mats["joint"])
        p[f"hand_{side}"]  = add_sphere(col, f"{tag}_Hand_{side}", zero, (0.040, 0.040, 0.040), mats["body_dark"])
        p[f"thigh_{side}"] = add_taper_limb(col, f"{tag}_Thigh_{side}", zero, up, 0.078, 0.060, mats["shorts"])
        p[f"shin_{side}"]  = add_taper_limb(col, f"{tag}_Shin_{side}", zero, up, 0.054, 0.040, mats["body"])
        p[f"knee_{side}"]  = add_sphere(col, f"{tag}_Knee_{side}", zero, (0.062, 0.062, 0.062), mats["joint"])
        if foot_mode == "calf_raise":
            p[f"foot_arch_{side}"] = add_taper_limb(col, f"{tag}_FootArch_{side}", zero, up, 0.036, 0.040, mats["shoe"])
            p[f"foot_ball_{side}"] = add_sphere(col, f"{tag}_FootBall_{side}", zero, (0.049, 0.046, 0.030), mats["shoe"])
            p[f"sole_{side}"]      = add_sphere(col, f"{tag}_Sole_{side}", zero, (0.050, 0.048, 0.011), mats["sole"])
        else:
            p[f"foot_{side}"] = add_sphere(col, f"{tag}_Foot_{side}", zero, (0.052, 0.095, 0.040), mats["shoe"])
            p[f"sole_{side}"] = add_sphere(col, f"{tag}_Sole_{side}", zero, (0.053, 0.097, 0.016), mats["sole"])
    return p


def pose_and_keyframe_humanoid(parts, pose, frame):
    """
    pose dict keys:
      pelvis, chest, head, (optional gaze_dir),
      sh_L, el_L, hd_L, sh_R, el_R, hd_R,
      hip_L, kn_L, ft_L, hip_R, kn_R, ft_R
    """
    pelvis = pose["pelvis"]
    chest = pose["chest"]
    head = pose["head"]
    sh_l = pose["sh_L"]
    sh_r = pose["sh_R"]

    spine_z = (chest - pelvis).normalized() if (chest - pelvis).length > 1e-5 else Vector((0.0, 0.0, 1.0))
    # Character Right = +X, Left = -X => side_x points from L to R.
    side_x = (sh_r - sh_l).normalized() if (sh_r - sh_l).length > 1e-5 else Vector((1.0, 0.0, 0.0))
    fwd_y = spine_z.cross(side_x)
    if fwd_y.length < 1e-5:
        fwd_y = Vector((0.0, 1.0, 0.0))
    else:
        fwd_y.normalize()
    torso_q = basis_quat(side_x, fwd_y, spine_z)

    band_pos = pelvis.lerp(chest, 0.15)
    mid = pelvis.lerp(chest, 0.38)
    rib = pelvis.lerp(chest, 0.76)
    neck_top = chest.lerp(head, 0.56)

    for key, loc, scl in (
        ("pelvis",     pelvis,                         (0.155, 0.120, 0.105)),
        ("waistband",  band_pos,                       (0.144, 0.114, 0.032)),
        ("waist",      mid,                            (0.135, 0.105, 0.145)),
        ("ribcage",    rib,                            (0.175, 0.125, 0.185)),
        ("chest_vest", rib + fwd_y * 0.028,            (0.140, 0.104, 0.142)),
    ):
        o = parts[key]
        o.location = loc
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = torso_q
        o.scale = scl

    place_segment(
        parts["spine_strip"],
        pelvis.lerp(chest, 0.22) - fwd_y * 0.095,
        pelvis.lerp(chest, 0.86) - fwd_y * 0.105,
        0.013,
    )
    place_segment(parts["neck"], chest, neck_top, 0.054)

    gaze = pose.get("gaze_dir", fwd_y)
    g = gaze.normalized() if gaze.length > 1e-5 else fwd_y
    hx = g.cross(spine_z)
    if hx.length < 1e-4:
        hx = side_x
    else:
        hx.normalize()
    hz = hx.cross(g).normalized()
    head_q = basis_quat(hx, g, hz)
    parts["head"].location = head
    parts["head"].rotation_mode = "QUATERNION"
    parts["head"].rotation_quaternion = head_q
    parts["visor"].location = head + g * 0.086
    parts["visor"].rotation_mode = "QUATERNION"
    parts["visor"].rotation_quaternion = head_q

    foot_mode = parts.get("_foot_mode", "standard")
    for side in ("L", "R"):
        sh = pose[f"sh_{side}"]
        el = pose[f"el_{side}"]
        hd = pose[f"hd_{side}"]
        hip = pose[f"hip_{side}"]
        kn = pose[f"kn_{side}"]
        ft = pose[f"ft_{side}"]

        clav_root = rib.lerp(chest, 0.62) + side_x * ((sh - chest).dot(side_x) * 0.42)
        place_segment(parts[f"clav_{side}"], clav_root, sh, 0.054)
        parts[f"sh_{side}"].location = sh
        parts[f"sh_{side}"].rotation_mode = "QUATERNION"
        parts[f"sh_{side}"].rotation_quaternion = torso_q

        place_segment(parts[f"uarm_{side}"], sh, el, 0.050)
        place_segment(parts[f"farm_{side}"], el, hd, 0.041)
        parts[f"elbow_{side}"].location = el
        parts[f"hand_{side}"].location = hd
        place_segment(parts[f"thigh_{side}"], hip, kn, 0.078)
        place_segment(parts[f"shin_{side}"], kn, ft, 0.054)
        parts[f"knee_{side}"].location = kn

        if foot_mode == "calf_raise":
            # Forefoot stays planted on the step edge while heel pivots around it.
            ball = Vector((ft.x, pose.get("ball_y", ft.y + 0.105), pose.get("ball_z", 0.13)))
            heel = Vector((ft.x, ft.y - 0.045, ft.z))
            place_segment(parts[f"foot_arch_{side}"], heel, ball, 0.040)
            parts[f"foot_ball_{side}"].location = ball
            parts[f"sole_{side}"].location = ball + Vector((0.0, 0.004, -0.018))
        else:
            foot_fwd = Vector((fwd_y.x, fwd_y.y, 0.0))
            if foot_fwd.length < 0.15:
                shin_dir = (ft - kn).normalized() if (ft - kn).length > 1e-5 else Vector((0.0, 1.0, 0.0))
                foot_fwd = shin_dir
            foot_q = basis_quat(side_x, foot_fwd, Vector((0.0, 0.0, 1.0)))
            parts[f"foot_{side}"].location = ft
            parts[f"foot_{side}"].rotation_mode = "QUATERNION"
            parts[f"foot_{side}"].rotation_quaternion = foot_q
            parts[f"sole_{side}"].location = ft + Vector((0.0, 0.004, -0.022))
            parts[f"sole_{side}"].rotation_mode = "QUATERNION"
            parts[f"sole_{side}"].rotation_quaternion = foot_q

    for key, obj in parts.items():
        if key.startswith("_"):
            continue
        keyframe_transform(obj, frame)
    return {"torso_q": torso_q, "side_x": side_x, "fwd_y": fwd_y, "spine_z": spine_z}


def add_dumbbell_parts(col, name, mats):
    z = Vector((0, 0, 0))
    u = Vector((0, 0, 0.2))
    return {
        "shaft":   add_segment_cyl(col, f"{name}_Shaft", z, u, 0.015, mats["chrome"]),
        "plateA":  add_segment_cyl(col, f"{name}_PlateA", z, u, 0.062, mats["rubber"]),
        "plateB":  add_segment_cyl(col, f"{name}_PlateB", z, u, 0.062, mats["rubber"]),
        "accentA": add_segment_cyl(col, f"{name}_AccentA", z, u, 0.032, mats["accent"]),
        "accentB": add_segment_cyl(col, f"{name}_AccentB", z, u, 0.032, mats["accent"]),
    }


def place_and_keyframe_dumbbell(db, center: Vector, axis: Vector, frame):
    ax = axis.normalized()
    place_segment(db["shaft"], center - ax * 0.125, center + ax * 0.125, 0.015)
    place_segment(db["plateA"], center + ax * 0.072, center + ax * 0.124, 0.062)
    place_segment(db["plateB"], center - ax * 0.124, center - ax * 0.072, 0.062)
    place_segment(db["accentA"], center + ax * 0.124, center + ax * 0.132, 0.032)
    place_segment(db["accentB"], center - ax * 0.132, center - ax * 0.124, 0.032)
    for o in db.values():
        keyframe_transform(o, frame)


def add_barbell_parts(col, name, mats, half_len=0.82, plate_r=0.18):
    z = Vector((0, 0, 0))
    u = Vector((1, 0, 0))
    return {
        "half_len": half_len,
        "plate_r":  plate_r,
        "bar":      add_segment_cyl(col, f"{name}_Bar", z, u, 0.016, mats["chrome"]),
        "plateL":   add_segment_cyl(col, f"{name}_PlateL", z, u, plate_r, mats["rubber"]),
        "plateR":   add_segment_cyl(col, f"{name}_PlateR", z, u, plate_r, mats["rubber"]),
        "collarL":  add_segment_cyl(col, f"{name}_CollarL", z, u, plate_r * 0.62, mats["accent"]),
        "collarR":  add_segment_cyl(col, f"{name}_CollarR", z, u, plate_r * 0.62, mats["accent"]),
    }


def place_and_keyframe_barbell(bb, center: Vector, frame):
    hl = bb["half_len"]
    pr = bb["plate_r"]
    ax = Vector((1, 0, 0))
    place_segment(bb["bar"], center - ax * hl, center + ax * hl, 0.016)
    place_segment(bb["plateL"], center - ax * (hl - 0.07), center - ax * (hl - 0.13), pr)
    place_segment(bb["plateR"], center + ax * (hl - 0.13), center + ax * (hl - 0.07), pr)
    place_segment(bb["collarL"], center - ax * (hl - 0.058), center - ax * (hl - 0.07), pr * 0.62)
    place_segment(bb["collarR"], center + ax * (hl - 0.07), center + ax * (hl - 0.058), pr * 0.62)
    for k in ("bar", "plateL", "plateR", "collarL", "collarR"):
        keyframe_transform(bb[k], frame)


def add_smith_frame(col, tag, ox, mats, y_rail=0.18):
    add_box(col, f"{tag}_PostL", ox(-0.68, y_rail, 1.05), (0.06, 0.06, 2.10), mats["steel"])
    add_box(col, f"{tag}_PostR", ox( 0.68, y_rail, 1.05), (0.06, 0.06, 2.10), mats["steel"])
    add_segment_cyl(col, f"{tag}_RailL", ox(-0.61, y_rail, 0.06), ox(-0.61, y_rail, 2.04), 0.014, mats["chrome"])
    add_segment_cyl(col, f"{tag}_RailR", ox( 0.61, y_rail, 0.06), ox( 0.61, y_rail, 2.04), 0.014, mats["chrome"])
    add_box(col, f"{tag}_TopBeam", ox(0, y_rail, 2.08), (1.44, 0.08, 0.07), mats["steel"])
    add_box(col, f"{tag}_BaseL", ox(-0.68, y_rail - 0.12, 0.03), (0.08, 1.15, 0.06), mats["steel"])
    add_box(col, f"{tag}_BaseR", ox( 0.68, y_rail - 0.12, 0.03), (0.08, 1.15, 0.06), mats["steel"])
