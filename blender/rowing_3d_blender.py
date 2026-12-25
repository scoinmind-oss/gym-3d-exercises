"""
Blender 3.6 / 4.x Python Script — Back Rowing Exercises 3D Rig & Animation
=========================================================================
Generates 3 complete, side-by-side animated 3D demonstrations in Blender:
  Collection 1: Ex2_CloseGripRow   (坐姿窄距划船 — 三角把, 手肘贴身拉向肚子, 中背厚度发光)
  Collection 2: Ex3_WideGripRow    (坐姿宽距划船 — 直杠宽把, 手肘外展 ~70° 拉向上胸, 上背+后肩发光)
  Collection 3: Ex4_DumbbellRow    (单臂哑铃划船 — 卧推凳+5kg哑铃, 左膝左手撑凳, 右脚踩地, 肘顶天花板向裤兜拉, 右背外侧发光)

How to run in Blender:
  1. Open Blender (3.6 or 4.x)
  2. Go to the "Scripting" workspace -> Open this file -> Click "Run Script"
     (or run from terminal: blender --python rowing_3d_blender.py)
  3. Switch Viewport Shading to "Material Preview" or "Rendered" (EEVEE) and press Space to play!
"""

import math
import bpy
from mathutils import Vector, Matrix


# =============================================================================
# 1. MATH & 2-BONE ANALYTIC IK HELPERS (Blender is Z-Up, +Y Forward, -X Left?
#    Standard Blender convention: +X Right, +Y Forward, +Z Up.
#    For character facing +Y: Left = -X, Right = +X, Up = +Z.)
# =============================================================================
def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def smoothstep(t):
    x = clamp(t, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def eval_rep_curve(frame, total_frames=96):
    """Pull -> 0.5s peak squeeze hold -> controlled slow lower -> bottom stretch."""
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


# =============================================================================
# 2. SCENE, MATERIALS & PRIMITIVE BUILDERS
# =============================================================================
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def make_material(name, base_color, metallic=0.0, roughness=0.45, emission_color=None, emission_strength=0.0, coat=0.0, alpha=1.0):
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


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def add_box(col, name, center, size, mat, rot_euler=(0.0, 0.0, 0.0), bevel=True):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center, rotation=rot_euler)
    obj = bpy.context.active_object
    obj.name = name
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
    if bevel and hasattr(obj, "modifiers"):
        width = clamp(min(abs(size[0]), abs(size[1]), abs(size[2])) * 0.08, 0.003, 0.016)
        mod = obj.modifiers.new(name="Bevel", type="BEVEL")
        mod.width = width
        mod.segments = 3
        mod.use_clamp_overlap = True
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(30.0)
        bpy.ops.object.shade_smooth()
        angle = math.radians(35.0)
        if hasattr(bpy.ops.object, "shade_auto_smooth"):
            try:
                bpy.ops.object.shade_auto_smooth(angle=angle)
            except Exception:
                pass
        elif hasattr(obj.data, "use_auto_smooth"):
            obj.data.use_auto_smooth = True
            if hasattr(obj.data, "auto_smooth_angle"):
                obj.data.auto_smooth_angle = angle
    link_obj(obj, col)
    return obj


def add_sphere(col, name, center, radii, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1.0, location=center)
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


def add_trajectory_curve(col, name, points, mats):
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


def place_segment(obj, a: Vector, b: Vector, radius: float):
    dv = b - a
    length = max(dv.length, 1e-4)
    mid = (a + b) * 0.5
    quat = dv.normalized().to_track_quat("Z", "Y")
    obj.location = mid
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = quat
    obj.scale = (radius, radius, length)


def keyframe_transform(obj, frame):
    obj.keyframe_insert(data_path="location", frame=frame)
    if obj.rotation_mode == "QUATERNION":
        obj.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    else:
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    obj.keyframe_insert(data_path="scale", frame=frame)


# =============================================================================
# 3. BUILD SEATED CABLE ROW (#2 CLOSE-GRIP & #3 WIDE-GRIP)
# =============================================================================
def build_seated_row(col, offset_x: float, variant: str, mats: dict, total_frames=96):
    is_close = variant == "close"
    tag = "Ex2" if is_close else "Ex3"
    ox = lambda x, y, z: Vector((x + offset_x, y, z))

    # --- Static Cable Machine ---
    add_box(col, f"{tag}_SeatPad", ox(0, 0.05, 0.43), (0.32, 0.92, 0.07), mats["pad"])
    add_box(col, f"{tag}_SeatBeam", ox(0, 0.05, 0.37), (0.10, 0.84, 0.06), mats["steel"])
    add_box(col, f"{tag}_LegBack", ox(0, -0.32, 0.19), (0.07, 0.07, 0.38), mats["steel"])
    add_box(col, f"{tag}_LegFront", ox(0, 0.42, 0.19), (0.07, 0.07, 0.38), mats["steel"])
    add_box(col, f"{tag}_BaseRail", ox(0, 0.90, 0.06), (0.08, 1.05, 0.06), mats["steel"])
    add_box(col, f"{tag}_FootPlateL", ox(-0.15, 0.88, 0.34), (0.15, 0.04, 0.28), mats["steel"], (0.32, 0, 0))
    add_box(col, f"{tag}_FootPlateR", ox( 0.15, 0.88, 0.34), (0.15, 0.04, 0.28), mats["steel"], (0.32, 0, 0))
    add_box(col, f"{tag}_TowerL", ox(-0.20, 1.42, 0.88), (0.06, 0.06, 1.74), mats["steel"])
    add_box(col, f"{tag}_TowerR", ox( 0.20, 1.42, 0.88), (0.06, 0.06, 1.74), mats["steel"])
    add_box(col, f"{tag}_TowerTop", ox(0, 1.42, 1.74), (0.48, 0.08, 0.06), mats["steel"])

    pulley_z = 0.78 if is_close else 0.96
    pulley_pos = ox(0, 1.32, pulley_z)
    add_sphere(col, f"{tag}_Pulley", pulley_pos, (0.03, 0.065, 0.065), mats["chrome"])

    # Static seated legs
    pelvis = ox(0, -0.08, 0.54)
    add_sphere(col, f"{tag}_Pelvis", pelvis, (0.155, 0.125, 0.105), mats["shorts"])
    for side, sx in (("L", -1.0), ("R", 1.0)):
        hip = ox(sx * 0.105, -0.05, 0.53)
        knee = ox(sx * 0.14, 0.42, 0.50)
        foot = ox(sx * 0.14, 0.83, 0.33)
        add_segment_cyl(col, f"{tag}_Thigh_{side}", hip, knee, 0.072, mats["shorts"])
        add_segment_cyl(col, f"{tag}_Shin_{side}", knee, foot, 0.052, mats["body"])
        add_sphere(col, f"{tag}_Knee_{side}", knee, (0.058, 0.058, 0.058), mats["body"])
        add_box(col, f"{tag}_Shoe_{side}", foot + Vector((0, 0.05, 0.01)), (0.095, 0.21, 0.08), mats["shoe"], (0.95, 0, 0))

    # Static upright torso + head + orientation details + active target muscle pads
    torso_mid = ox(0, -0.08, 0.88)
    add_sphere(col, f"{tag}_Waistband", ox(0, -0.08, 0.60), (0.144, 0.114, 0.032), mats["shoe"])
    add_sphere(col, f"{tag}_Waist", ox(0, -0.08, 0.69), (0.135, 0.105, 0.14), mats["body"])
    add_sphere(col, f"{tag}_Ribcage", torso_mid, (0.175, 0.125, 0.185), mats["body"])
    add_sphere(col, f"{tag}_ChestVest", ox(0, -0.052, 0.88), (0.140, 0.104, 0.142), mats["vest"])
    add_segment_cyl(col, f"{tag}_Neck", ox(0, -0.08, 1.03), ox(0, -0.06, 1.14), 0.050, mats["body"])
    add_sphere(col, f"{tag}_Head", ox(0, -0.05, 1.22), (0.095, 0.105, 0.112), mats["body"])
    add_box(col, f"{tag}_Visor", ox(0, 0.036, 1.22), (0.112, 0.042, 0.036), mats["visor"])

    if is_close:
        m_mat = mats["mid_back"]
        m_l = add_sphere(col, f"{tag}_MidBack_L", ox(-0.045, -0.20, 0.90), (0.048, 0.026, 0.095), m_mat)
        m_r = add_sphere(col, f"{tag}_MidBack_R", ox( 0.045, -0.20, 0.90), (0.048, 0.026, 0.095), m_mat)
        muscles = (m_l, m_r)
    else:
        m_mat = mats["up_back"]
        m_l = add_sphere(col, f"{tag}_UpBack_L", ox(-0.105, -0.195, 0.99), (0.068, 0.030, 0.055), m_mat)
        m_r = add_sphere(col, f"{tag}_UpBack_R", ox( 0.105, -0.195, 0.99), (0.068, 0.030, 0.055), m_mat)
        rd_l = add_sphere(col, f"{tag}_RearDelt_L", ox(-0.21, -0.11, 1.01), (0.052, 0.042, 0.048), m_mat)
        rd_r = add_sphere(col, f"{tag}_RearDelt_R", ox( 0.21, -0.11, 1.01), (0.052, 0.042, 0.048), m_mat)
        muscles = (m_l, m_r, rd_l, rd_r)

    # Animated parts: clavicles, shoulders, tapered arms, handle, cable, weight stack
    parts = {}
    for side in ("L", "R"):
        parts[f"clav_{side}"] = add_segment_cyl(col, f"{tag}_Clavicle_{side}", ox(0, -0.08, 0.96), ox(0, -0.07, 1.01), 0.052, mats["body"])
        parts[f"sh_{side}"] = add_sphere(col, f"{tag}_Shoulder_{side}", ox(0, -0.07, 1.01), (0.060, 0.060, 0.062), mats["body"])
        parts[f"uarm_{side}"] = add_taper_limb(col, f"{tag}_UpperArm_{side}", ox(0, 0, 1), ox(0, 0.3, 1), 0.050, 0.040, mats["body"])
        parts[f"farm_{side}"] = add_taper_limb(col, f"{tag}_Forearm_{side}", ox(0, 0.3, 1), ox(0, 0.6, 1), 0.041, 0.032, mats["body"])
        parts[f"elbow_{side}"] = add_sphere(col, f"{tag}_Elbow_{side}", ox(0, 0.3, 1), (0.044, 0.044, 0.044), mats["joint"])
        parts[f"hand_{side}"] = add_sphere(col, f"{tag}_Hand_{side}", ox(0, 0.6, 1), (0.040, 0.040, 0.040), mats["body_dark"])

    parts["cable"] = add_segment_cyl(col, f"{tag}_Cable", ox(0, 0.4, pulley_z), pulley_pos, 0.005, mats["chrome"])
    parts["stack"] = add_box(col, f"{tag}_WeightStack", ox(0, 1.42, 0.35), (0.30, 0.14, 0.28), mats["rubber"])
    parts["handle"] = (
        add_box(col, f"{tag}_VBar", ox(0, 0.45, 0.78), (0.14, 0.12, 0.11), mats["chrome"])
        if is_close else
        add_segment_cyl(col, f"{tag}_WideBar", ox(-0.44, 0.45, 0.96), ox(0.44, 0.45, 0.96), 0.016, mats["chrome"])
    )

    # Keyframe animation across cycle
    step = 4
    frames = list(range(1, total_frames + 1, step)) + [total_frames]
    traj_pts = []
    for f in frames:
        p, bs = eval_rep_curve(f, total_frames)
        protract = (0.048 + bs * 0.015) * (1 - p) + (-0.042) * p
        sh_l = ox(-0.20, -0.07 + protract, 1.01)
        sh_r = ox( 0.20, -0.07 + protract, 1.01)

        if is_close:
            grip_w = 0.068
            hy = 0.47 * (1 - p) + 0.085 * p
            hz = 0.82 * (1 - p) + 0.76 * p
            pole_l = Vector((-0.14, -0.55, -0.82))
            pole_r = Vector(( 0.14, -0.55, -0.82))
        else:
            grip_w = 0.34
            hy = 0.45 * (1 - p) + 0.125 * p
            hz = 0.96 * (1 - p) + 0.94 * p
            pole_l = Vector((-0.90, -0.24, -0.34))
            pole_r = Vector(( 0.90, -0.24, -0.34))

        tgt_l = ox(-grip_w, hy, hz)
        tgt_r = ox( grip_w, hy, hz)
        el_l, hd_l = solve_ik_2bone(sh_l, tgt_l, 0.31, 0.29, pole_l)
        el_r, hd_r = solve_ik_2bone(sh_r, tgt_r, 0.31, 0.29, pole_r)

        for side, sx, sh, el, hd in (("L", -1.0, sh_l, el_l, hd_l), ("R", 1.0, sh_r, el_r, hd_r)):
            place_segment(parts[f"clav_{side}"], ox(sx * 0.08, -0.08, 0.98), sh, 0.052)
            parts[f"sh_{side}"].location = sh
            place_segment(parts[f"uarm_{side}"], sh, el, 0.050)
            place_segment(parts[f"farm_{side}"], el, hd, 0.041)
            parts[f"elbow_{side}"].location = el
            parts[f"hand_{side}"].location = hd
            for k in (f"clav_{side}", f"sh_{side}", f"uarm_{side}", f"farm_{side}", f"elbow_{side}", f"hand_{side}"):
                keyframe_transform(parts[k], f)

        if is_close:
            parts["handle"].location = ox(0, hy + 0.04, hz)
            attach = ox(0, hy + 0.10, hz)
        else:
            place_segment(parts["handle"], ox(-0.44, hy, hz), ox(0.44, hy, hz), 0.016)
            attach = ox(0, hy + 0.02, hz)
        keyframe_transform(parts["handle"], f)

        place_segment(parts["cable"], attach, pulley_pos, 0.005)
        keyframe_transform(parts["cable"], f)

        parts["stack"].location = ox(0, 1.42, 0.35 + p * 0.26)
        keyframe_transform(parts["stack"], f)

        # Pinch & swell target back pads dynamically with contraction p
        swell = 1.0 + 0.12 * p
        if is_close:
            mw = 0.052 * (1 - p) + 0.036 * p
            muscles[0].location = ox(-mw, -0.20, 0.90)
            muscles[1].location = ox( mw, -0.20, 0.90)
            for m in muscles:
                m.scale = (0.048 * swell, 0.026 * swell, 0.095 * (1.0 + 0.05 * p))
                keyframe_transform(m, f)
        else:
            for idx, (m, base_s) in enumerate(zip(muscles, ((0.068, 0.030, 0.055), (0.068, 0.030, 0.055), (0.052, 0.042, 0.048), (0.052, 0.042, 0.048)))):
                m.scale = (base_s[0] * swell, base_s[1] * swell, base_s[2] * swell)
                keyframe_transform(m, f)
        if f <= total_frames // 2:
            traj_pts.append(hd_l)
    add_trajectory_curve(col, f"{tag}_Trajectory", traj_pts, mats)


# =============================================================================
# 4. BUILD SINGLE-ARM DUMBBELL ROW (#4 ON FLAT BENCH)
# =============================================================================
def build_dumbbell_row(col, offset_x: float, mats: dict, total_frames=96):
    tag = "Ex4"
    ox = lambda x, y, z: Vector((x + offset_x, y, z))
    # Bench under LEFT side (-X) so RIGHT arm (+X) hangs free
    bx = -0.11

    # Flat Bench
    add_box(col, f"{tag}_BenchPad", ox(bx, 0.08, 0.425), (0.30, 1.24, 0.07), mats["pad"])
    add_box(col, f"{tag}_BenchFrame", ox(bx, 0.08, 0.36), (0.09, 1.08, 0.06), mats["steel"])
    add_box(col, f"{tag}_BenchLegF", ox(bx, 0.54, 0.19), (0.07, 0.07, 0.36), mats["steel"])
    add_box(col, f"{tag}_BenchLegB", ox(bx, -0.38, 0.19), (0.07, 0.07, 0.36), mats["steel"])

    # Flat Tabletop Torso + Left Knee/Hand on Bench + Right Foot on Floor
    pelvis = ox(-0.02, -0.24, 0.90)
    chest = ox(-0.02, 0.30, 0.95)
    add_sphere(col, f"{tag}_Pelvis", pelvis, (0.155, 0.125, 0.115), mats["shorts"])
    add_sphere(col, f"{tag}_Waistband", ox(-0.02, -0.14, 0.915), (0.144, 0.034, 0.114), mats["shoe"])
    add_sphere(col, f"{tag}_MidTorso", ox(-0.02, 0.03, 0.935), (0.150, 0.145, 0.112), mats["body"])
    add_sphere(col, f"{tag}_Chest", chest, (0.172, 0.155, 0.122), mats["body"])
    add_sphere(col, f"{tag}_Head", ox(-0.02, 0.54, 0.945), (0.095, 0.112, 0.105), mats["body"])
    add_box(col, f"{tag}_Visor", ox(-0.02, 0.59, 0.875), (0.112, 0.036, 0.042), mats["visor"], (math.radians(55), 0, 0))
    # Green flat-tabletop spine alignment reference above the back
    add_segment_cyl(col, f"{tag}_BackAlignGuide", ox(-0.02, -0.26, 1.09), ox(-0.02, 0.34, 1.12), 0.006, mats["guide_green"])

    # Left kneeling leg on bench
    hip_l = ox(-0.12, -0.22, 0.88)
    knee_l = ox(bx, -0.22, 0.505)
    foot_l = ox(bx, -0.60, 0.505)
    add_taper_limb(col, f"{tag}_Thigh_L", hip_l, knee_l, 0.076, 0.058, mats["shorts"])
    add_taper_limb(col, f"{tag}_Shin_L", knee_l, foot_l, 0.054, 0.040, mats["body"])
    add_sphere(col, f"{tag}_Knee_L", knee_l, (0.060, 0.060, 0.060), mats["joint"])

    # Right standing leg on floor
    hip_r = ox(0.09, -0.24, 0.88)
    foot_r = ox(0.30, -0.34, 0.055)
    knee_r, _ = solve_ik_2bone(hip_r, foot_r, 0.44, 0.43, Vector((0.20, 0.95, 0.05)))
    add_taper_limb(col, f"{tag}_Thigh_R", hip_r, knee_r, 0.078, 0.060, mats["shorts"])
    add_taper_limb(col, f"{tag}_Shin_R", knee_r, foot_r, 0.054, 0.040, mats["body"])
    add_sphere(col, f"{tag}_Knee_R", knee_r, (0.062, 0.062, 0.062), mats["joint"])
    add_box(col, f"{tag}_Shoe_R", foot_r + Vector((0, 0.04, -0.015)), (0.10, 0.22, 0.07), mats["shoe"])

    # Left supporting arm braced on front of bench
    sh_l = ox(-0.21, 0.30, 0.95)
    hand_l = ox(bx, 0.46, 0.475)
    el_l, _ = solve_ik_2bone(sh_l, hand_l, 0.31, 0.29, Vector((-0.15, -0.95, 0.10)))
    add_sphere(col, f"{tag}_Shoulder_L", sh_l, (0.060, 0.060, 0.062), mats["body"])
    add_taper_limb(col, f"{tag}_UpperArm_L", sh_l, el_l, 0.048, 0.039, mats["body"])
    add_taper_limb(col, f"{tag}_Forearm_L", el_l, hand_l, 0.040, 0.032, mats["body"])
    add_sphere(col, f"{tag}_Elbow_L", el_l, (0.044, 0.044, 0.044), mats["joint"])

    # Right Outer Lat muscle pad (axilla / outer back)
    lat_r1 = add_sphere(col, f"{tag}_OuterLat_R1", ox(0.115, 0.18, 0.99), (0.045, 0.125, 0.068), mats["outer_lat"])
    lat_r2 = add_sphere(col, f"{tag}_OuterLat_R2", ox(0.105, 0.03, 0.98), (0.038, 0.115, 0.056), mats["outer_lat"])

    # Animated right working arm + 5kg dumbbell with red accent end caps
    sh_obj_r = add_sphere(col, f"{tag}_Shoulder_R", ox(0.175, 0.30, 0.95), (0.060, 0.060, 0.062), mats["body"])
    uarm_r = add_taper_limb(col, f"{tag}_UpperArm_R", ox(0.18, 0.30, 0.95), ox(0.24, 0.32, 0.65), 0.050, 0.040, mats["body"])
    farm_r = add_taper_limb(col, f"{tag}_Forearm_R", ox(0.24, 0.32, 0.65), ox(0.26, 0.34, 0.36), 0.041, 0.032, mats["body"])
    elbow_r = add_sphere(col, f"{tag}_Elbow_R", ox(0.24, 0.32, 0.65), (0.044, 0.044, 0.044), mats["joint"])
    hand_r = add_sphere(col, f"{tag}_Hand_R", ox(0.26, 0.34, 0.36), (0.042, 0.042, 0.042), mats["body_dark"])

    db_shaft = add_segment_cyl(col, f"{tag}_Dumbbell_5kg_Shaft", ox(0.26, 0.22, 0.36), ox(0.26, 0.46, 0.36), 0.016, mats["chrome"])
    db_plate_f = add_segment_cyl(col, f"{tag}_Dumbbell_5kg_PlateF", ox(0.26, 0.41, 0.36), ox(0.26, 0.46, 0.36), 0.062, mats["rubber"])
    db_plate_b = add_segment_cyl(col, f"{tag}_Dumbbell_5kg_PlateB", ox(0.26, 0.22, 0.36), ox(0.26, 0.27, 0.36), 0.062, mats["rubber"])
    db_acc_f = add_segment_cyl(col, f"{tag}_Dumbbell_5kg_AccentF", ox(0.26, 0.46, 0.36), ox(0.26, 0.468, 0.36), 0.032, mats["accent"])
    db_acc_b = add_segment_cyl(col, f"{tag}_Dumbbell_5kg_AccentB", ox(0.26, 0.212, 0.36), ox(0.26, 0.22, 0.36), 0.032, mats["accent"])

    step = 4
    frames = list(range(1, total_frames + 1, step)) + [total_frames]
    traj_pts = []
    for f in frames:
        p, bs = eval_rep_curve(f, total_frames)
        drop_z = -0.035 * (1 - p) - 0.025 * bs + 0.028 * p
        sh_r = ox(0.175, 0.30 - 0.025 * p, 0.95 + drop_z)

        # J-curve sweep toward hip pocket (+X outer clearance, Y from +0.34 back to -0.01)
        arc_dip = -0.055 * math.sin(p * math.pi)
        tgt_r = ox(
            0.26 * (1 - p) + 0.305 * p,
            0.34 * (1 - p) + (-0.01) * p,
            (0.36 - bs * 0.02) * (1 - p) + 0.77 * p + arc_dip,
        )
        pole_r = Vector((0.14, -0.24, 0.96))  # Elbow drives toward ceiling!
        el_r, hd_r = solve_ik_2bone(sh_r, tgt_r, 0.31, 0.29, pole_r)

        sh_obj_r.location = sh_r
        place_segment(uarm_r, sh_r, el_r, 0.050)
        place_segment(farm_r, el_r, hd_r, 0.041)
        elbow_r.location = el_r
        hand_r.location = hd_r

        place_segment(db_shaft, hd_r + Vector((0, -0.125, 0)), hd_r + Vector((0, 0.125, 0)), 0.016)
        place_segment(db_plate_f, hd_r + Vector((0, 0.072, 0)), hd_r + Vector((0, 0.124, 0)), 0.062)
        place_segment(db_plate_b, hd_r + Vector((0, -0.124, 0)), hd_r + Vector((0, -0.072, 0)), 0.062)
        place_segment(db_acc_f, hd_r + Vector((0, 0.124, 0)), hd_r + Vector((0, 0.132, 0)), 0.032)
        place_segment(db_acc_b, hd_r + Vector((0, -0.132, 0)), hd_r + Vector((0, -0.124, 0)), 0.032)

        swell = 1.0 + 0.12 * p
        lat_r1.scale = (0.045 * swell, 0.125 * swell, 0.068 * swell)
        lat_r2.scale = (0.038 * swell, 0.115 * swell, 0.056 * swell)

        for obj in (sh_obj_r, uarm_r, farm_r, elbow_r, hand_r, db_shaft, db_plate_f, db_plate_b, db_acc_f, db_acc_b, lat_r1, lat_r2):
            keyframe_transform(obj, f)
        if f <= total_frames // 2:
            traj_pts.append(hd_r)
    add_trajectory_curve(col, f"{tag}_Trajectory", traj_pts, mats)


# =============================================================================
# 5. STUDIO LIGHTING, CAMERA & MAIN ENTRY
# =============================================================================
def setup_studio(mats, total_frames=96):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.fps = 24

    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        try:
            scene.view_settings.view_transform = "Filmic"
        except Exception:
            pass
    try:
        scene.view_settings.look = "Medium High Contrast"
    except Exception:
        pass

    world = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.045, 0.055, 0.075, 1.0)
        bg.inputs[1].default_value = 0.65

    if hasattr(scene, "eevee"):
        for attr, val in (("use_gtao", True), ("use_bloom", True), ("bloom_intensity", 0.04)):
            if hasattr(scene.eevee, attr):
                setattr(scene.eevee, attr, val)

    studio_col = make_collection("Studio")

    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.4, -0.002))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(mats["studio_floor"])
    link_obj(floor, studio_col)

    # 3-Point Studio Lighting: warm Key, cool Fill, crisp Rim
    bpy.ops.object.light_add(type="AREA", location=(2.6, -2.6, 4.4))
    key = bpy.context.active_object
    key.name = "KeyLight"
    key.data.energy = 750
    key.data.size = 2.8
    key.data.color = (1.0, 0.96, 0.91)
    key.rotation_euler = (math.radians(45), 0, math.radians(35))
    link_obj(key, studio_col)

    bpy.ops.object.light_add(type="AREA", location=(-3.2, 2.2, 3.2))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 320
    fill.data.size = 3.2
    fill.data.color = (0.82, 0.90, 1.0)
    fill.rotation_euler = (math.radians(55), 0, math.radians(-135))
    link_obj(fill, studio_col)

    bpy.ops.object.light_add(type="AREA", location=(0.0, 4.5, 3.4))
    rim = bpy.context.active_object
    rim.name = "RimLight"
    rim.data.energy = 420
    rim.data.size = 4.5
    rim.data.color = (0.78, 0.88, 1.0)
    rim.rotation_euler = (math.radians(-58), 0, 0)
    link_obj(rim, studio_col)

    # Camera framing all 3 exercises from elevated 3/4 rear angle
    bpy.ops.object.camera_add(location=(0.0, -4.6, 2.7))
    cam = bpy.context.active_object
    cam.name = "MainCamera"
    cam.rotation_euler = (math.radians(66), 0, 0)
    cam.data.lens = 42.0
    scene.camera = cam
    link_obj(cam, studio_col)


def smooth_action_keyframes():
    for action in getattr(bpy.data, "actions", []):
        for fcurve in getattr(action, "fcurves", []):
            for kp in getattr(fcurve, "keyframe_points", []):
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def main():
    clear_scene()
    total_frames = 96

    mats = {
        "body":         make_material("BodyClay", (0.74, 0.77, 0.82), roughness=0.48, coat=0.08),
        "vest":         make_material("BodyVest", (0.85, 0.88, 0.93), roughness=0.44, coat=0.10),
        "joint":        make_material("JointCap", (0.50, 0.56, 0.65), roughness=0.40, metallic=0.12),
        "body_dark":    make_material("BodyDark", (0.40, 0.44, 0.52), roughness=0.46),
        "shorts":       make_material("Shorts", (0.21, 0.25, 0.33), roughness=0.68),
        "shoe":         make_material("Shoe", (0.15, 0.17, 0.21), roughness=0.52, coat=0.12),
        "visor":        make_material("HeadVisor", (0.18, 0.34, 0.52), metallic=0.28, roughness=0.18, coat=0.45),
        "steel":        make_material("GymSteel", (0.28, 0.31, 0.37), metallic=0.72, roughness=0.34),
        "chrome":       make_material("ChromeBar", (0.84, 0.87, 0.92), metallic=0.95, roughness=0.14),
        "pad":          make_material("BenchPad", (0.13, 0.15, 0.19), roughness=0.58, coat=0.06),
        "rubber":       make_material("RubberWeight", (0.10, 0.11, 0.13), roughness=0.72),
        "accent":       make_material("PlateAccent", (0.86, 0.21, 0.24), roughness=0.34, metallic=0.15),
        "studio_floor": make_material("StudioFloor", (0.10, 0.115, 0.145), roughness=0.86),
        "mid_back":     make_material("Muscle_MidBack", (0.95, 0.24, 0.24), roughness=0.34, emission_color=(0.95, 0.24, 0.24), emission_strength=1.55),
        "up_back":      make_material("Muscle_UpBack", (0.98, 0.46, 0.12), roughness=0.34, emission_color=(0.98, 0.46, 0.12), emission_strength=1.55),
        "outer_lat":    make_material("Muscle_OuterLat", (0.94, 0.24, 0.54), roughness=0.34, emission_color=(0.94, 0.24, 0.54), emission_strength=1.55),
        "guide_cyan":   make_material("Guide_Trajectory", (0.16, 0.78, 0.95), roughness=0.25, emission_color=(0.16, 0.78, 0.95), emission_strength=1.8),
        "guide_green":  make_material("Guide_Anchor", (0.20, 0.84, 0.50), roughness=0.25, emission_color=(0.20, 0.84, 0.50), emission_strength=1.5, alpha=0.45),
    }

    col2 = make_collection("Ex2_CloseGripRow")
    col3 = make_collection("Ex3_WideGripRow")
    col4 = make_collection("Ex4_DumbbellRow")

    build_seated_row(col2, offset_x=-1.65, variant="close", mats=mats, total_frames=total_frames)
    build_seated_row(col3, offset_x= 0.00, variant="wide",  mats=mats, total_frames=total_frames)
    build_dumbbell_row(col4, offset_x= 1.65, mats=mats, total_frames=total_frames)

    setup_studio(mats, total_frames)
    smooth_action_keyframes()
    print("Created all 3 studio-grade animated 3D back rowing exercises! Press Space in Blender to play.")


if __name__ == "__main__":
    main()
