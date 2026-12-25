"""
Leg Exercises (腿 · 5) — Blender 3.6 / 4.x Rig & Animation Builders
====================================================================
  18. 深蹲     (Ex18_Squat)
  19. 腿屈伸   (Ex19_LegExtension)
  20. 腿弯举   (Ex20_LegCurl)
  21. 臀桥     (Ex21_GluteBridge)
  22. 站姿提踵 (Ex22_StandingCalfRaise)
"""

import math
from mathutils import Vector
from blender_core import (
    lerp, eval_rep_curve, solve_ik_2bone, make_collection,
    add_box, add_sphere, add_segment_cyl, place_segment, keyframe_transform,
    animate_muscle, add_trajectory_curve, add_alignment_bar,
    create_humanoid_parts, pose_and_keyframe_humanoid,
    add_barbell_parts, place_and_keyframe_barbell,
)


def _frames(total_frames=96, step=4):
    return list(range(1, total_frames + 1, step)) + [total_frames]


def build_squat(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex18_Squat", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    parts = create_humanoid_parts(col, "Ex18", mats)
    bb = add_barbell_parts(col, "Ex18_Barbell", mats, half_len=0.88, plate_r=0.19)
    quad_l = add_sphere(col, "Ex18_Quad_L", ox(0, 0, 0), (0.068, 0.068, 0.16), mats["leg_quad"])
    quad_r = add_sphere(col, "Ex18_Quad_R", ox(0, 0, 0), (0.068, 0.068, 0.16), mats["leg_quad"])
    glute = add_sphere(col, "Ex18_Glute", ox(0, 0, 0), (0.145, 0.095, 0.095), mats["leg_post"])
    # Vertical mid-foot plumb reference for clean bar path balance
    add_segment_cyl(col, "Ex18_MidfootPlumb", ox(0, -0.05, 0.04), ox(0, -0.05, 1.50), 0.004, mats["guide_cyan"])

    ft_l, ft_r = ox(-0.22, 0.0, 0.05), ox(0.22, 0.0, 0.05)

    traj_pts = []
    for f in _frames(total_frames):
        # p=0 standing -> p=1 parallel squat bottom -> back to standing
        p, _ = eval_rep_curve(f, total_frames)
        pel_y = lerp(0.0, -0.22, p)
        pel_z = lerp(0.95, 0.56, p)
        lean = lerp(math.radians(4), math.radians(28), p)
        pelvis = ox(0, pel_y, pel_z)
        chest = pelvis + Vector((0, math.sin(lean) * 0.46, math.cos(lean) * 0.46))
        head = chest + Vector((0, math.sin(lean) * 0.16 + 0.02, 0.22))

        hip_l, hip_r = pelvis + Vector((-0.12, 0, 0)), pelvis + Vector((0.12, 0, 0))
        kn_l, _ = solve_ik_2bone(hip_l, ft_l, 0.44, 0.43, Vector((-0.28, 0.96, 0.0)))
        kn_r, _ = solve_ik_2bone(hip_r, ft_r, 0.44, 0.43, Vector(( 0.28, 0.96, 0.0)))

        sh_l, sh_r = chest + Vector((-0.20, 0, 0.02)), chest + Vector((0.20, 0, 0.02))
        bar_c = chest + Vector((0, -0.07, 0.06))
        el_l, hd_l = solve_ik_2bone(sh_l, bar_c + Vector((-0.38, 0, 0)), 0.30, 0.28, Vector((-0.35, -0.45, -0.82)))
        el_r, hd_r = solve_ik_2bone(sh_r, bar_c + Vector(( 0.38, 0, 0)), 0.30, 0.28, Vector(( 0.35, -0.45, -0.82)))

        basis = pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 1.0, -0.10)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": hip_l, "kn_L": kn_l, "ft_L": ft_l,
            "hip_R": hip_r, "kn_R": kn_r, "ft_R": ft_r,
        }, f)
        place_and_keyframe_barbell(bb, bar_c, f)
        # Align quadriceps dynamically along the rotating femur axis!
        q_l = (kn_l - hip_l).normalized().to_track_quat("Z", "Y")
        q_r = (kn_r - hip_r).normalized().to_track_quat("Z", "Y")
        animate_muscle(quad_l, (0.068, 0.068, 0.155), hip_l.lerp(kn_l, 0.50) + Vector((0, 0.036, 0.02)), p, f, q_l)
        animate_muscle(quad_r, (0.068, 0.068, 0.155), hip_r.lerp(kn_r, 0.50) + Vector((0, 0.036, 0.02)), p, f, q_r)
        animate_muscle(glute, (0.145, 0.095, 0.095), pelvis + Vector((0, -0.09, -0.02)), p, f, basis["torso_q"])
        if f <= total_frames // 2:
            traj_pts.append(pelvis)
    add_trajectory_curve(col, "Ex18_Trajectory", traj_pts, mats)


def build_leg_extension(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex19_LegExtension", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # Seated Leg Extension Machine
    add_box(col, "Ex19_Seat", ox(0, 0.0, 0.56), (0.40, 0.48, 0.08), mats["pad"])
    add_box(col, "Ex19_BackPad", ox(0, -0.26, 0.94), (0.36, 0.08, 0.68), mats["pad"], (math.radians(-12), 0, 0))
    add_box(col, "Ex19_Frame", ox(0, -0.10, 0.28), (0.44, 0.68, 0.50), mats["steel"])
    add_box(col, "Ex19_Stack", ox(0, -0.68, 0.78), (0.34, 0.22, 1.48), mats["steel"])
    pivot = ox(0, 0.24, 0.56)
    add_sphere(col, "Ex19_Pivot", pivot, (0.055, 0.055, 0.055), mats["chrome"])

    parts = create_humanoid_parts(col, "Ex19", mats)
    lever = add_segment_cyl(col, "Ex19_LeverArm", pivot, ox(0, 0.24, 0.14), 0.025, mats["chrome"])
    roller = add_segment_cyl(col, "Ex19_AnklePad", ox(-0.24, 0.28, 0.16), ox(0.24, 0.28, 0.16), 0.055, mats["pad"])
    quad_l = add_sphere(col, "Ex19_Quad_L", ox(-0.13, 0.05, 0.66), (0.068, 0.16, 0.060), mats["leg_quad"])
    quad_r = add_sphere(col, "Ex19_Quad_R", ox( 0.13, 0.05, 0.66), (0.068, 0.16, 0.060), mats["leg_quad"])

    pelvis = ox(0, -0.06, 0.64)
    chest = ox(0, -0.15, 1.07)
    head = ox(0, -0.16, 1.31)
    sh_l, sh_r = chest + Vector((-0.20, 0, 0)), chest + Vector((0.20, 0, 0))
    hip_l, hip_r = pelvis + Vector((-0.12, 0, 0)), pelvis + Vector((0.12, 0, 0))
    kn_l, kn_r = ox(-0.14, 0.24, 0.60), ox(0.14, 0.24, 0.60)
    el_l, hd_l = solve_ik_2bone(sh_l, ox(-0.26, 0.08, 0.58), 0.30, 0.28, Vector((-0.2, -0.8, -0.4)))
    el_r, hd_r = solve_ik_2bone(sh_r, ox( 0.26, 0.08, 0.58), 0.30, 0.28, Vector(( 0.2, -0.8, -0.4)))

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Knee extension from -88 deg (bent down) -> -2 deg (straight horizontal!)
        ang = lerp(math.radians(-88), math.radians(-2), p)
        shin = 0.43
        dy = math.cos(ang) * shin
        dz = math.sin(ang) * shin
        ft_l = kn_l + Vector((0, dy, dz))
        ft_r = kn_r + Vector((0, dy, dz))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 1.0, 0.0)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": hip_l, "kn_L": kn_l, "ft_L": ft_l,
            "hip_R": hip_r, "kn_R": kn_r, "ft_R": ft_r,
        }, f)
        pad_c = pivot + Vector((0, dy * 0.88 + 0.04, dz * 0.88))
        place_segment(lever, pivot, pad_c, 0.022)
        place_segment(roller, pad_c + Vector((-0.24, 0, 0)), pad_c + Vector((0.24, 0, 0)), 0.055)
        keyframe_transform(lever, f)
        keyframe_transform(roller, f)
        animate_muscle(quad_l, (0.068, 0.16, 0.060), ox(-0.13, 0.05, 0.66), p, f)
        animate_muscle(quad_r, (0.068, 0.16, 0.060), ox( 0.13, 0.05, 0.66), p, f)
        if f <= total_frames // 2:
            traj_pts.append(ft_l)
    add_trajectory_curve(col, "Ex19_Trajectory", traj_pts, mats)


def build_leg_curl(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex20_LegCurl", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # Prone Lying Leg Curl Bench
    add_box(col, "Ex20_UpperPad", ox(0,  0.22, 0.52), (0.38, 0.72, 0.08), mats["pad"], (math.radians(-8), 0, 0))
    add_box(col, "Ex20_LowerPad", ox(0, -0.22, 0.50), (0.38, 0.42, 0.08), mats["pad"], (math.radians(10), 0, 0))
    add_box(col, "Ex20_Base", ox(0, 0.0, 0.24), (0.42, 1.15, 0.44), mats["steel"])
    pivot = ox(0, -0.40, 0.48)
    add_sphere(col, "Ex20_Pivot", pivot, (0.055, 0.055, 0.055), mats["chrome"])

    parts = create_humanoid_parts(col, "Ex20", mats)
    lever = add_segment_cyl(col, "Ex20_Lever", pivot, ox(0, -0.82, 0.48), 0.022, mats["chrome"])
    roller = add_segment_cyl(col, "Ex20_AnklePad", ox(-0.24, -0.78, 0.54), ox(0.24, -0.78, 0.54), 0.055, mats["pad"])
    ham_l = add_sphere(col, "Ex20_Ham_L", ox(-0.12, -0.20, 0.62), (0.064, 0.16, 0.052), mats["leg_post"])
    ham_r = add_sphere(col, "Ex20_Ham_R", ox( 0.12, -0.20, 0.62), (0.064, 0.16, 0.052), mats["leg_post"])

    pelvis = ox(0, 0.0, 0.60)
    chest = ox(0, 0.44, 0.66)
    head = ox(0, 0.66, 0.68)
    sh_l, sh_r = chest + Vector((-0.19, 0, 0)), chest + Vector((0.19, 0, 0))
    el_l, hd_l = solve_ik_2bone(sh_l, ox(-0.24, 0.64, 0.44), 0.30, 0.28, Vector((-0.4, 0.2, -0.8)))
    el_r, hd_r = solve_ik_2bone(sh_r, ox( 0.24, 0.64, 0.44), 0.30, 0.28, Vector(( 0.4, 0.2, -0.8)))
    hip_l, hip_r = pelvis + Vector((-0.11, 0, 0)), pelvis + Vector((0.11, 0, 0))
    kn_l, kn_r = ox(-0.12, -0.40, 0.52), ox(0.12, -0.40, 0.52)

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Curl from straight back (176 deg) -> curled up toward glutes (66 deg)!
        ang = lerp(math.radians(176), math.radians(66), p)
        shin = 0.43
        dy = math.cos(ang) * shin
        dz = math.sin(ang) * shin
        ft_l = kn_l + Vector((0, dy, dz))
        ft_r = kn_r + Vector((0, dy, dz))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 0.80, -0.60)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": hip_l, "kn_L": kn_l, "ft_L": ft_l,
            "hip_R": hip_r, "kn_R": kn_r, "ft_R": ft_r,
        }, f)
        pad_c = pivot + Vector((0, dy * 0.86, dz * 0.86 + 0.05))
        place_segment(lever, pivot, pad_c, 0.022)
        place_segment(roller, pad_c + Vector((-0.24, 0, 0)), pad_c + Vector((0.24, 0, 0)), 0.055)
        keyframe_transform(lever, f)
        keyframe_transform(roller, f)
        animate_muscle(ham_l, (0.064, 0.16, 0.052), ox(-0.12, -0.20, 0.62), p, f)
        animate_muscle(ham_r, (0.064, 0.16, 0.052), ox( 0.12, -0.20, 0.62), p, f)
        if f <= total_frames // 2:
            traj_pts.append(ft_l)
    add_trajectory_curve(col, "Ex20_Trajectory", traj_pts, mats)


def build_glute_bridge(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex21_GluteBridge", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    add_box(col, "Ex21_Mat", ox(0, 0.0, 0.01), (0.78, 1.82, 0.02), mats["mat"])
    parts = create_humanoid_parts(col, "Ex21", mats)
    glute = add_sphere(col, "Ex21_Glute", ox(0, 0, 0), (0.155, 0.095, 0.088), mats["leg_post"])
    bridge_line = add_alignment_bar(col, "Ex21_BridgeLineGuide", ox(0, -0.34, 0.22), ox(0, 0.45, 0.52), mats)

    chest = ox(0, -0.34, 0.13)
    head = ox(0, -0.56, 0.13)
    sh_l, sh_r = chest + Vector((-0.19, 0, 0)), chest + Vector((0.19, 0, 0))
    ft_l, ft_r = ox(-0.15, 0.56, 0.05), ox(0.15, 0.56, 0.05)

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Pelvis drives cleanly up until chest -> pelvis -> knees form a straight diagonal bridge!
        pel_z = lerp(0.12, 0.40, p)
        pel_y = lerp(0.10, 0.13, p)
        pelvis = ox(0, pel_y, pel_z)
        hip_l, hip_r = pelvis + Vector((-0.12, 0, 0)), pelvis + Vector((0.12, 0, 0))
        kn_l, _ = solve_ik_2bone(hip_l, ft_l, 0.43, 0.42, Vector((0, 0.15, 0.98)))
        kn_r, _ = solve_ik_2bone(hip_r, ft_r, 0.43, 0.42, Vector((0, 0.15, 0.98)))

        basis = pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 0.0, 1.0)),
            "sh_L": sh_l, "el_L": ox(-0.24, -0.06, 0.06), "hd_L": ox(-0.25, 0.22, 0.05),
            "sh_R": sh_r, "el_R": ox( 0.24, -0.06, 0.06), "hd_R": ox( 0.25, 0.22, 0.05),
            "hip_L": hip_l, "kn_L": kn_l, "ft_L": ft_l,
            "hip_R": hip_r, "kn_R": kn_r, "ft_R": ft_r,
        }, f)
        animate_muscle(glute, (0.155, 0.095, 0.088), pelvis + Vector((0, 0.02, -0.06)), p, f, basis["torso_q"])
        place_segment(bridge_line, chest + Vector((0, 0, 0.09)), Vector((offset[0], kn_l.y, kn_l.z + 0.08)), 0.006)
        keyframe_transform(bridge_line, f)
        if f <= total_frames // 2:
            traj_pts.append(pelvis)
    add_trajectory_curve(col, "Ex21_Trajectory", traj_pts, mats)


def build_standing_calf_raise(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex22_StandingCalfRaise", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # Beveled steel calf block + anti-slip rubber top tread + glowing forefoot fulcrum line
    add_box(col, "Ex22_CalfBlock", ox(0, 0.08, 0.048), (0.50, 0.22, 0.096), mats["steel"])
    add_box(col, "Ex22_CalfBlockTread", ox(0, 0.08, 0.099), (0.49, 0.21, 0.008), mats["rubber"], bevel=False)
    add_segment_cyl(col, "Ex22_ForefootPivotLine", ox(-0.23, 0.115, 0.105), ox(0.23, 0.115, 0.105), 0.0055, mats["guide_cyan"])
    add_box(col, "Ex22_RailPostL", ox(-0.34, 0.36, 0.56), (0.04, 0.04, 1.12), mats["steel"])
    add_box(col, "Ex22_RailPostR", ox( 0.34, 0.36, 0.56), (0.04, 0.04, 1.12), mats["steel"])
    add_segment_cyl(col, "Ex22_HandRail", ox(-0.36, 0.36, 1.10), ox(0.36, 0.36, 1.10), 0.018, mats["chrome"])

    # True forefoot-pivoting shoe mode!
    parts = create_humanoid_parts(col, "Ex22", mats, foot_mode="calf_raise")
    calf_l = add_sphere(col, "Ex22_Calf_L", ox(0, 0, 0), (0.052, 0.058, 0.135), mats["leg_quad"])
    calf_r = add_sphere(col, "Ex22_Calf_R", ox(0, 0, 0), (0.052, 0.058, 0.135), mats["leg_quad"])

    traj_pts = []
    for f in _frames(total_frames):
        p, bs = eval_rep_curve(f, total_frames)
        # Full ROM: bottom deep stretch (-0.035) -> high tiptoe peak (+0.115)!
        lift = lerp(-0.035 - bs * 0.015, 0.115, p)
        pelvis = ox(0, 0.0, 1.02 + lift)
        chest = ox(0, 0.01, 1.46 + lift)
        head = ox(0, 0.02, 1.70 + lift)
        sh_l, sh_r = chest + Vector((-0.20, 0, 0)), chest + Vector((0.20, 0, 0))
        el_l, hd_l = solve_ik_2bone(sh_l, ox(-0.24, 0.36, 1.10), 0.30, 0.28, Vector((-0.3, -0.5, -0.8)))
        el_r, hd_r = solve_ik_2bone(sh_r, ox( 0.24, 0.36, 1.10), 0.30, 0.28, Vector(( 0.3, -0.5, -0.8)))

        ankle_z = 0.13 + lift
        ft_l = ox(-0.12, 0.02, ankle_z)
        ft_r = ox( 0.12, 0.02, ankle_z)
        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 1.0, 0.0)),
            "ball_y": offset[1] + 0.115, "ball_z": offset[2] + 0.13,
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.12, 0.02, 0.56 + lift), "ft_L": ft_l,
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.12, 0.02, 0.56 + lift), "ft_R": ft_r,
        }, f)
        animate_muscle(calf_l, (0.052, 0.058, 0.135), ox(-0.12, -0.04, 0.38 + lift), p, f)
        animate_muscle(calf_r, (0.052, 0.058, 0.135), ox( 0.12, -0.04, 0.38 + lift), p, f)
        if f <= total_frames // 2:
            traj_pts.append(ft_l)
    add_trajectory_curve(col, "Ex22_Trajectory", traj_pts, mats)


def build_all_legs(root_col, row_y=0.0, mats=None, total_frames=96):
    col = make_collection("05_Legs", root_col)
    build_squat(col,               (-4.4, row_y, 0.0), mats, total_frames)
    build_leg_extension(col,       (-2.2, row_y, 0.0), mats, total_frames)
    build_leg_curl(col,            ( 0.0, row_y, 0.0), mats, total_frames)
    build_glute_bridge(col,        ( 2.2, row_y, 0.0), mats, total_frames)
    build_standing_calf_raise(col, ( 4.4, row_y, 0.0), mats, total_frames)
    return col
