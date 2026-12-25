"""
Chest Exercises (胸 · 5) — Blender 3.6 / 4.x Rig & Animation Builders
====================================================================
  1. 跪姿俯卧撑   (Ex01_KneelingPushUp)
  2. 史密斯卧推   (Ex02_SmithBenchPress)
  3. 上斜哑铃卧推 (Ex03_InclineDumbbellPress)
  4. 夹胸（蝴蝶机）(Ex04_PecDeckFly)
  5. 低位绳索夹胸 (Ex05_LowCableFly)
"""

import math
from mathutils import Vector
from blender_core import (
    lerp, eval_rep_curve, solve_ik_2bone, fly_point, make_collection,
    add_box, add_sphere, add_segment_cyl, place_segment, keyframe_transform,
    animate_muscle, add_trajectory_curve, add_alignment_bar,
    create_humanoid_parts, pose_and_keyframe_humanoid,
    add_dumbbell_parts, place_and_keyframe_dumbbell,
    add_barbell_parts, place_and_keyframe_barbell, add_smith_frame,
)


def _frames(total_frames=96, step=4):
    return list(range(1, total_frames + 1, step)) + [total_frames]


def build_kneeling_pushup(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex01_KneelingPushUp", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))
    add_box(col, "Ex01_Mat", ox(0, 0.0, 0.01), (0.76, 1.65, 0.02), mats["mat"])

    parts = create_humanoid_parts(col, "Ex01", mats)
    pec_l = add_sphere(col, "Ex01_Pec_L", ox(0, 0, 0), (0.082, 0.036, 0.070), mats["chest"])
    pec_r = add_sphere(col, "Ex01_Pec_R", ox(0, 0, 0), (0.082, 0.036, 0.070), mats["chest"])
    align_bar = add_alignment_bar(col, "Ex01_BodyLineGuide", ox(0, -0.35, 0.16), ox(0, 0.50, 0.55), mats)

    knee_y, knee_z = -0.35, 0.06
    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Straight-line plank angle pivoting at knees (bottom ~10 deg -> top ~35 deg)
        ang = lerp(math.radians(10.3), math.radians(35.5), p)
        ca, sa = math.cos(ang), math.sin(ang)
        pelvis = ox(0, knee_y + 0.42 * ca, knee_z + 0.42 * sa + 0.04)
        chest = ox(0, knee_y + 0.86 * ca, knee_z + 0.86 * sa + 0.04)
        head = ox(0, knee_y + 1.06 * ca, knee_z + 1.06 * sa + 0.03)

        sh_l = chest + Vector((-0.20, 0, 0))
        sh_r = chest + Vector(( 0.20, 0, 0))
        hd_l = ox(-0.29, 0.44, 0.04)
        hd_r = ox( 0.29, 0.44, 0.04)
        # 45-degree tucked elbows (NOT 90-degree T-flare)
        el_l, hd_l_ik = solve_ik_2bone(sh_l, hd_l, 0.30, 0.28, Vector((-0.62, -0.75, 0.22)))
        el_r, hd_r_ik = solve_ik_2bone(sh_r, hd_r, 0.30, 0.28, Vector(( 0.62, -0.75, 0.22)))

        basis = pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 0.5, -0.85)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l_ik,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r_ik,
            "hip_L": pelvis + Vector((-0.10, 0, 0)), "kn_L": ox(-0.11, knee_y, knee_z), "ft_L": ox(-0.08, -0.68, 0.24),
            "hip_R": pelvis + Vector(( 0.10, 0, 0)), "kn_R": ox( 0.11, knee_y, knee_z), "ft_R": ox( 0.08, -0.68, 0.24),
        }, f)
        animate_muscle(pec_l, (0.082, 0.036, 0.070), chest + Vector((-0.085, 0.02, -0.085)), p, f, basis["torso_q"])
        animate_muscle(pec_r, (0.082, 0.036, 0.070), chest + Vector(( 0.085, 0.02, -0.085)), p, f, basis["torso_q"])
        place_segment(align_bar, ox(0, knee_y, knee_z + 0.12), chest + Vector((0, 0, 0.14)), 0.006)
        keyframe_transform(align_bar, f)
        if f <= total_frames // 2:
            traj_pts.append(chest)
    add_trajectory_curve(col, "Ex01_Trajectory", traj_pts, mats)


def build_smith_bench_press(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex02_SmithBenchPress", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    bar_y = 0.065  # Aligned over mid-lower chest (NOT collarbone/neck)
    add_smith_frame(col, "Ex02", ox, mats, y_rail=bar_y)
    add_box(col, "Ex02_BenchPad", ox(0, 0.05, 0.42), (0.30, 1.22, 0.07), mats["pad"])
    add_box(col, "Ex02_BenchLegF", ox(0, 0.50, 0.19), (0.07, 0.07, 0.38), mats["steel"])
    add_box(col, "Ex02_BenchLegB", ox(0, -0.40, 0.19), (0.07, 0.07, 0.38), mats["steel"])
    add_box(col, "Ex02_BenchSpine", ox(0, 0.05, 0.36), (0.06, 0.94, 0.05), mats["steel"])

    parts = create_humanoid_parts(col, "Ex02", mats)
    bb = add_barbell_parts(col, "Ex02_SmithBar", mats, half_len=0.80, plate_r=0.17)
    pec_l = add_sphere(col, "Ex02_Pec_L", ox(-0.09, 0.18, 0.66), (0.088, 0.072, 0.032), mats["chest"])
    pec_r = add_sphere(col, "Ex02_Pec_R", ox( 0.09, 0.18, 0.66), (0.088, 0.072, 0.032), mats["chest"])

    pelvis = ox(0, -0.24, 0.54)
    chest = ox(0, 0.22, 0.56)
    head = ox(0, 0.45, 0.56)
    sh_l = chest + Vector((-0.20, 0, 0.02))
    sh_r = chest + Vector(( 0.20, 0, 0.02))

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        bar_z = lerp(0.79, 1.09, p)
        bar_c = ox(0, bar_y, bar_z)
        grip = 0.445
        hd_l = ox(-grip, bar_y, bar_z)
        hd_r = ox( grip, bar_y, bar_z)
        el_l, hd_l_ik = solve_ik_2bone(sh_l, hd_l, 0.31, 0.29, Vector((-0.245, -0.155, -0.08)))
        el_r, hd_r_ik = solve_ik_2bone(sh_r, hd_r, 0.31, 0.29, Vector(( 0.245, -0.155, -0.08)))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 0.0, 1.0)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l_ik,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r_ik,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.18, -0.58, 0.46), "ft_L": ox(-0.20, -0.60, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.18, -0.58, 0.46), "ft_R": ox( 0.20, -0.60, 0.05),
        }, f)
        place_and_keyframe_barbell(bb, bar_c, f)
        animate_muscle(pec_l, (0.088, 0.072, 0.032), ox(-0.09, 0.18, 0.66), p, f)
        animate_muscle(pec_r, (0.088, 0.072, 0.032), ox( 0.09, 0.18, 0.66), p, f)
        if f <= total_frames // 2:
            traj_pts.append(hd_l_ik)
    add_trajectory_curve(col, "Ex02_Trajectory", traj_pts, mats)


def build_incline_db_press(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex03_InclineDumbbellPress", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # 30-degree incline bench
    inc = math.radians(30)
    add_box(col, "Ex03_Seat", ox(0, -0.26, 0.42), (0.30, 0.42, 0.07), mats["pad"], (math.radians(-10), 0, 0))
    add_box(col, "Ex03_Backrest", ox(0, 0.18, 0.64), (0.30, 0.80, 0.07), mats["pad"], (inc, 0, 0))
    add_box(col, "Ex03_LegF", ox(0, -0.36, 0.20), (0.08, 0.08, 0.38), mats["steel"])
    add_box(col, "Ex03_LegB", ox(0,  0.42, 0.24), (0.08, 0.08, 0.48), mats["steel"])
    add_segment_cyl(col, "Ex03_InclineStrut", ox(0, 0.42, 0.44), ox(0, 0.22, 0.60), 0.018, mats["chrome"])

    parts = create_humanoid_parts(col, "Ex03", mats)
    db_l = add_dumbbell_parts(col, "Ex03_DB_L", mats)
    db_r = add_dumbbell_parts(col, "Ex03_DB_R", mats)
    upec_l = add_sphere(col, "Ex03_UpperPec_L", ox(-0.085, 0.10, 0.86), (0.082, 0.044, 0.052), mats["chest"])
    upec_r = add_sphere(col, "Ex03_UpperPec_R", ox( 0.085, 0.10, 0.86), (0.082, 0.044, 0.052), mats["chest"])

    pelvis = ox(0, -0.22, 0.52)
    chest = ox(0, 0.18, 0.78)
    head = ox(0, 0.36, 0.93)
    sh_l = chest + Vector((-0.20, 0, 0.02))
    sh_r = chest + Vector(( 0.20, 0, 0.02))

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        hx = lerp(0.46, 0.20, p)
        hy = 0.04
        hz = lerp(1.01, 1.37, p)
        el_l, hd_l = solve_ik_2bone(sh_l, ox(-hx, hy, hz), 0.31, 0.29, Vector((-0.70, -0.46, -0.52)))
        el_r, hd_r = solve_ik_2bone(sh_r, ox( hx, hy, hz), 0.31, 0.29, Vector(( 0.70, -0.46, -0.52)))

        basis = pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, -0.55, 0.82)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.18, -0.56, 0.44), "ft_L": ox(-0.18, -0.60, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.18, -0.56, 0.44), "ft_R": ox( 0.18, -0.60, 0.05),
        }, f)
        place_and_keyframe_dumbbell(db_l, hd_l, Vector((1, 0, 0)), f)
        place_and_keyframe_dumbbell(db_r, hd_r, Vector((1, 0, 0)), f)
        animate_muscle(upec_l, (0.082, 0.044, 0.052), ox(-0.085, 0.10, 0.86), p, f, basis["torso_q"])
        animate_muscle(upec_r, (0.082, 0.044, 0.052), ox( 0.085, 0.10, 0.86), p, f, basis["torso_q"])
        if f <= total_frames // 2:
            traj_pts.append(hd_l)
    add_trajectory_curve(col, "Ex03_Trajectory", traj_pts, mats)


def build_pec_deck_fly(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex04_PecDeckFly", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # Pec Deck Machine
    add_box(col, "Ex04_Seat", ox(0, 0.0, 0.45), (0.34, 0.40, 0.07), mats["pad"])
    add_box(col, "Ex04_BackPad", ox(0, -0.18, 0.88), (0.28, 0.08, 0.74), mats["pad"])
    add_box(col, "Ex04_Tower", ox(0, -0.55, 0.92), (0.42, 0.24, 1.80), mats["steel"])
    add_box(col, "Ex04_TopArm", ox(0, -0.25, 1.65), (0.76, 0.65, 0.07), mats["steel"])
    add_sphere(col, "Ex04_PivotL", ox(-0.34, -0.05, 1.62), (0.042, 0.042, 0.042), mats["chrome"])
    add_sphere(col, "Ex04_PivotR", ox( 0.34, -0.05, 1.62), (0.042, 0.042, 0.042), mats["chrome"])

    parts = create_humanoid_parts(col, "Ex04", mats)
    arm_l = add_segment_cyl(col, "Ex04_MachineArmL", ox(-0.34, -0.05, 1.60), ox(-0.55, 0.10, 0.98), 0.020, mats["chrome"])
    arm_r = add_segment_cyl(col, "Ex04_MachineArmR", ox( 0.34, -0.05, 1.60), ox( 0.55, 0.10, 0.98), 0.020, mats["chrome"])
    pec_l = add_sphere(col, "Ex04_Pec_L", ox(-0.085, 0.07, 0.96), (0.085, 0.036, 0.072), mats["chest"])
    pec_r = add_sphere(col, "Ex04_Pec_R", ox( 0.085, 0.07, 0.96), (0.085, 0.036, 0.072), mats["chest"])

    pelvis = ox(0, 0.0, 0.54)
    chest = ox(0, -0.04, 1.00)
    head = ox(0, -0.02, 1.24)
    sh_l = chest + Vector((-0.20, 0.02, 0.01))
    sh_r = chest + Vector(( 0.20, 0.02, 0.01))

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Constant 155-deg soft-elbow hugging arc
        a = lerp(1.40, -0.26, p)
        hd_l = fly_point(sh_l, Vector((-math.sin(a), math.cos(a), -0.03)))
        hd_r = fly_point(sh_r, Vector(( math.sin(a), math.cos(a), -0.03)))
        el_l, hd_l_ik = solve_ik_2bone(sh_l, hd_l, 0.31, 0.29, Vector((-0.92, -0.25, -0.20)))
        el_r, hd_r_ik = solve_ik_2bone(sh_r, hd_r, 0.31, 0.29, Vector(( 0.92, -0.25, -0.20)))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 1.0, 0.0)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l_ik,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r_ik,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.15, 0.42, 0.48), "ft_L": ox(-0.15, 0.44, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.15, 0.42, 0.48), "ft_R": ox( 0.15, 0.44, 0.05),
        }, f)
        place_segment(arm_l, ox(-0.34, -0.05, 1.60), hd_l_ik, 0.018)
        place_segment(arm_r, ox( 0.34, -0.05, 1.60), hd_r_ik, 0.018)
        keyframe_transform(arm_l, f)
        keyframe_transform(arm_r, f)
        animate_muscle(pec_l, (0.085, 0.036, 0.072), ox(-0.085, 0.07, 0.96), p, f)
        animate_muscle(pec_r, (0.085, 0.036, 0.072), ox( 0.085, 0.07, 0.96), p, f)
        if f <= total_frames // 2:
            traj_pts.append(hd_l_ik)
    add_trajectory_curve(col, "Ex04_Trajectory", traj_pts, mats)


def build_low_cable_fly(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex05_LowCableFly", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # Dual low cable columns
    add_box(col, "Ex05_ColL", ox(-1.05, -0.28, 1.0), (0.08, 0.08, 2.0), mats["steel"])
    add_box(col, "Ex05_ColR", ox( 1.05, -0.28, 1.0), (0.08, 0.08, 2.0), mats["steel"])
    pulley_l = ox(-1.00, -0.24, 0.18)
    pulley_r = ox( 1.00, -0.24, 0.18)
    add_sphere(col, "Ex05_PulleyL", pulley_l, (0.05, 0.05, 0.05), mats["chrome"])
    add_sphere(col, "Ex05_PulleyR", pulley_r, (0.05, 0.05, 0.05), mats["chrome"])

    parts = create_humanoid_parts(col, "Ex05", mats)
    cab_l = add_segment_cyl(col, "Ex05_CableL", pulley_l, ox(-0.5, 0.1, 0.8), 0.005, mats["chrome"])
    cab_r = add_segment_cyl(col, "Ex05_CableR", pulley_r, ox( 0.5, 0.1, 0.8), 0.005, mats["chrome"])
    grip_l = add_segment_cyl(col, "Ex05_HandleL", ox(-0.5, 0.1, 0.76), ox(-0.5, 0.1, 0.84), 0.015, mats["rubber"])
    grip_r = add_segment_cyl(col, "Ex05_HandleR", ox( 0.5, 0.1, 0.76), ox( 0.5, 0.1, 0.84), 0.015, mats["rubber"])
    upec_l = add_sphere(col, "Ex05_UpperPec_L", ox(-0.085, 0.13, 1.32), (0.082, 0.036, 0.062), mats["chest"])
    upec_r = add_sphere(col, "Ex05_UpperPec_R", ox( 0.085, 0.13, 1.32), (0.082, 0.036, 0.062), mats["chest"])

    pelvis = ox(0, 0.0, 0.94)
    chest = ox(0, 0.06, 1.38)
    head = ox(0, 0.08, 1.62)
    sh_l = chest + Vector((-0.20, 0, 0.02))
    sh_r = chest + Vector(( 0.20, 0, 0.02))

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Constant 155-deg soft-elbow scoop from low-sides to upper-chest front
        dir_l = Vector((-lerp(0.64, -0.18, p), lerp(0.06, 0.98, p), lerp(-0.76, -0.10, p)))
        dir_r = Vector(( lerp(0.64, -0.18, p), lerp(0.06, 0.98, p), lerp(-0.76, -0.10, p)))
        hd_l = fly_point(sh_l, dir_l)
        hd_r = fly_point(sh_r, dir_r)
        el_l, hd_l_ik = solve_ik_2bone(sh_l, hd_l, 0.31, 0.29, Vector((-0.85, -0.25, -0.45)))
        el_r, hd_r_ik = solve_ik_2bone(sh_r, hd_r, 0.31, 0.29, Vector(( 0.85, -0.25, -0.45)))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 1.0, 0.0)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l_ik,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r_ik,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.14,  0.22, 0.48), "ft_L": ox(-0.14,  0.24, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.14, -0.18, 0.48), "ft_R": ox( 0.14, -0.24, 0.05),
        }, f)
        place_segment(cab_l, pulley_l, hd_l_ik, 0.005)
        place_segment(cab_r, pulley_r, hd_r_ik, 0.005)
        place_segment(grip_l, hd_l_ik + Vector((0, 0, -0.05)), hd_l_ik + Vector((0, 0, 0.05)), 0.015)
        place_segment(grip_r, hd_r_ik + Vector((0, 0, -0.05)), hd_r_ik + Vector((0, 0, 0.05)), 0.015)
        for o in (cab_l, cab_r, grip_l, grip_r):
            keyframe_transform(o, f)
        animate_muscle(upec_l, (0.082, 0.036, 0.062), ox(-0.085, 0.13, 1.32), p, f)
        animate_muscle(upec_r, (0.082, 0.036, 0.062), ox( 0.085, 0.13, 1.32), p, f)
        if f <= total_frames // 2:
            traj_pts.append(hd_l_ik)
    add_trajectory_curve(col, "Ex05_Trajectory", traj_pts, mats)


def build_all_chest(root_col, row_y=0.0, mats=None, total_frames=96):
    col = make_collection("01_Chest", root_col)
    build_kneeling_pushup(col,   (-4.4, row_y, 0.0), mats, total_frames)
    build_smith_bench_press(col, (-2.2, row_y, 0.0), mats, total_frames)
    build_incline_db_press(col,  ( 0.0, row_y, 0.0), mats, total_frames)
    build_pec_deck_fly(col,      ( 2.2, row_y, 0.0), mats, total_frames)
    build_low_cable_fly(col,     ( 4.6, row_y, 0.0), mats, total_frames)
    return col
