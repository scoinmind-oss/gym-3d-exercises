"""
Arm Exercises (手臂 · 3) — Blender 3.6 / 4.x Rig & Animation Builders
====================================================================
  15. 三头下压     (Ex15_TricepsPushdown)
  16. 哑铃二头弯举 (Ex16_DumbbellCurl)
  17. 锤式弯举     (Ex17_HammerCurl)
"""

import math
from mathutils import Vector
from blender_core import (
    lerp, eval_rep_curve, make_collection,
    add_box, add_sphere, add_segment_cyl, place_segment, keyframe_transform,
    animate_muscle, add_trajectory_curve, add_pivot_halo,
    create_humanoid_parts, pose_and_keyframe_humanoid,
    add_dumbbell_parts, place_and_keyframe_dumbbell,
)


def _frames(total_frames=96, step=4):
    return list(range(1, total_frames + 1, step)) + [total_frames]


def build_triceps_pushdown(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex15_TricepsPushdown", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    add_box(col, "Ex15_Tower", ox(0, 0.78, 1.05), (0.36, 0.22, 2.08), mats["steel"])
    pulley = ox(0, 0.62, 1.98)
    add_sphere(col, "Ex15_Pulley", pulley, (0.04, 0.06, 0.06), mats["chrome"])

    parts = create_humanoid_parts(col, "Ex15", mats)
    bar = add_segment_cyl(col, "Ex15_PushdownBar", ox(-0.22, 0.30, 1.1), ox(0.22, 0.30, 1.1), 0.015, mats["chrome"])
    cap_l = add_sphere(col, "Ex15_BarCapL", ox(-0.23, 0.30, 1.1), (0.022, 0.022, 0.022), mats["rubber"])
    cap_r = add_sphere(col, "Ex15_BarCapR", ox( 0.23, 0.30, 1.1), (0.022, 0.022, 0.022), mats["rubber"])
    cable = add_segment_cyl(col, "Ex15_Cable", pulley, ox(0, 0.30, 1.1), 0.005, mats["chrome"])
    # Triceps glow on posterior upper arms
    tri_l = add_sphere(col, "Ex15_Triceps_L", ox(-0.20, 0.00, 1.24), (0.044, 0.048, 0.115), mats["arm"])
    tri_r = add_sphere(col, "Ex15_Triceps_R", ox( 0.20, 0.00, 1.24), (0.044, 0.048, 0.115), mats["arm"])

    pelvis = ox(0, 0.0, 0.94)
    chest = ox(0, 0.07, 1.38)
    head = ox(0, 0.10, 1.62)
    sh_l, sh_r = chest + Vector((-0.20, 0, 0)), chest + Vector((0.20, 0, 0))
    # Elbows strictly pinned beside ribs!
    el_l, el_r = ox(-0.19, 0.08, 1.08), ox(0.19, 0.08, 1.08)
    add_pivot_halo(col, "Ex15_ElbowLock_L", el_l, mats, radius=0.056)
    add_pivot_halo(col, "Ex15_ElbowLock_R", el_r, mats, radius=0.056)

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Pure elbow hinge from flexed (+48 deg above horizontal) -> straight down (-78 deg)
        ang = lerp(math.radians(48), math.radians(-78), p)
        forearm = 0.29
        dy = math.cos(ang) * forearm
        dz = math.sin(ang) * forearm
        hd_l = el_l + Vector((0.03, dy, dz))
        hd_r = el_r + Vector((-0.03, dy, dz))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 0.96, -0.25)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.13, 0.04, 0.48), "ft_L": ox(-0.13, 0.0, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.13, 0.04, 0.48), "ft_R": ox( 0.13, 0.0, 0.05),
        }, f)
        mid = (hd_l + hd_r) * 0.5
        place_segment(bar, mid + Vector((-0.22, 0, 0)), mid + Vector((0.22, 0, 0)), 0.015)
        cap_l.location = mid + Vector((-0.225, 0, 0))
        cap_r.location = mid + Vector(( 0.225, 0, 0))
        place_segment(cable, pulley, mid, 0.005)
        for o in (bar, cap_l, cap_r, cable):
            keyframe_transform(o, f)
        animate_muscle(tri_l, (0.044, 0.048, 0.115), ox(-0.20, 0.00, 1.24), p, f)
        animate_muscle(tri_r, (0.044, 0.048, 0.115), ox( 0.20, 0.00, 1.24), p, f)
        if f <= total_frames // 2:
            traj_pts.append(hd_l)
    add_trajectory_curve(col, "Ex15_Trajectory", traj_pts, mats)


def _build_curl(parent_col, name, offset, hammer: bool, mats, total_frames=96):
    col = make_collection(name, parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    parts = create_humanoid_parts(col, name, mats)
    db_l = add_dumbbell_parts(col, f"{name}_DB_L", mats)
    db_r = add_dumbbell_parts(col, f"{name}_DB_R", mats)
    # Biceps / Brachialis glow on anterior upper arm (+ brachioradialis for hammer curl)
    bi_l = add_sphere(col, f"{name}_Bicep_L", ox(-0.21, 0.04, 1.23), (0.045, 0.052, 0.110), mats["arm"])
    bi_r = add_sphere(col, f"{name}_Bicep_R", ox( 0.21, 0.04, 1.23), (0.045, 0.052, 0.110), mats["arm"])
    brach_l = add_sphere(col, f"{name}_Brachiorad_L", ox(-0.21, 0.05, 0.96), (0.036, 0.038, 0.095), mats["arm"]) if hammer else None
    brach_r = add_sphere(col, f"{name}_Brachiorad_R", ox( 0.21, 0.05, 0.96), (0.036, 0.038, 0.095), mats["arm"]) if hammer else None

    pelvis = ox(0, 0.0, 0.94)
    chest = ox(0, 0.0, 1.38)
    head = ox(0, 0.01, 1.62)
    sh_l, sh_r = chest + Vector((-0.20, 0, 0)), chest + Vector((0.20, 0, 0))
    el_l, el_r = ox(-0.21, 0.01, 1.07), ox(0.21, 0.01, 1.07)
    add_pivot_halo(col, f"{name}_ElbowLock_L", el_l, mats, radius=0.055)
    add_pivot_halo(col, f"{name}_ElbowLock_R", el_r, mats, radius=0.055)

    traj_pts = []
    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        ang = lerp(math.radians(-82), math.radians(52), p)
        forearm = 0.29
        dy = math.cos(ang) * forearm
        dz = math.sin(ang) * forearm
        hd_l = el_l + Vector((0, dy, dz))
        hd_r = el_r + Vector((0, dy, dz))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 1.0, 0.0)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.13, 0.02, 0.48), "ft_L": ox(-0.13, 0.0, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.13, 0.02, 0.48), "ft_R": ox( 0.13, 0.0, 0.05),
        }, f)
        # Supinated curl = horizontal X axis; Hammer curl = neutral fore-aft tangent axis!
        if hammer:
            db_axis = Vector((0, -math.sin(ang), math.cos(ang)))
        else:
            db_axis = Vector((1, 0, 0))
        place_and_keyframe_dumbbell(db_l, hd_l, db_axis, f)
        place_and_keyframe_dumbbell(db_r, hd_r, db_axis, f)
        animate_muscle(bi_l, (0.045, 0.052, 0.110), ox(-0.21, 0.04, 1.23), p, f)
        animate_muscle(bi_r, (0.045, 0.052, 0.110), ox( 0.21, 0.04, 1.23), p, f)
        if hammer:
            fore_q = (hd_l - el_l).normalized().to_track_quat("Z", "Y")
            animate_muscle(brach_l, (0.036, 0.038, 0.095), el_l.lerp(hd_l, 0.42), p, f, fore_q)
            animate_muscle(brach_r, (0.036, 0.038, 0.095), el_r.lerp(hd_r, 0.42), p, f, fore_q)
        if f <= total_frames // 2:
            traj_pts.append(hd_l)
    add_trajectory_curve(col, f"{name}_Trajectory", traj_pts, mats)


def build_all_arms(root_col, row_y=0.0, mats=None, total_frames=96):
    col = make_collection("04_Arms", root_col)
    build_triceps_pushdown(col, (-2.0, row_y, 0.0), mats, total_frames)
    _build_curl(col, "Ex16_DumbbellCurl", (0.0, row_y, 0.0), False, mats, total_frames)
    _build_curl(col, "Ex17_HammerCurl",   (2.0, row_y, 0.0), True,  mats, total_frames)
    return col
