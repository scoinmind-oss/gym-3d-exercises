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
    cable = add_segment_cyl(col, "Ex15_Cable", pulley, ox(0, 0.30, 1.1), 0.005, mats["chrome"])
    # Triceps glow on posterior upper arms
    add_sphere(col, "Ex15_Triceps_L", ox(-0.20, 0.00, 1.24), (0.044, 0.048, 0.115), mats["arm"])
    add_sphere(col, "Ex15_Triceps_R", ox( 0.20, 0.00, 1.24), (0.044, 0.048, 0.115), mats["arm"])

    pelvis = ox(0, 0.0, 0.94)
    chest = ox(0, 0.07, 1.38)
    head = ox(0, 0.10, 1.62)
    sh_l, sh_r = chest + Vector((-0.20, 0, 0)), chest + Vector((0.20, 0, 0))
    # Elbows strictly pinned beside ribs!
    el_l, el_r = ox(-0.19, 0.08, 1.08), ox(0.19, 0.08, 1.08)

    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Pure elbow hinge from flexed (+45 deg above horizontal) -> straight down (-78 deg)
        ang = lerp(math.radians(48), math.radians(-78), p)
        forearm = 0.29
        dy = math.cos(ang) * forearm
        dz = math.sin(ang) * forearm
        hd_l = el_l + Vector((0.03, dy, dz))
        hd_r = el_r + Vector((-0.03, dy, dz))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head,
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.13, 0.04, 0.48), "ft_L": ox(-0.13, 0.0, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.13, 0.04, 0.48), "ft_R": ox( 0.13, 0.0, 0.05),
        }, f)
        mid = (hd_l + hd_r) * 0.5
        place_segment(bar, mid + Vector((-0.22, 0, 0)), mid + Vector((0.22, 0, 0)), 0.015)
        place_segment(cable, pulley, mid, 0.005)
        keyframe_transform(bar, f)
        keyframe_transform(cable, f)


def _build_curl(parent_col, name, offset, hammer: bool, mats, total_frames=96):
    col = make_collection(name, parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    parts = create_humanoid_parts(col, name, mats)
    db_l = add_dumbbell_parts(col, f"{name}_DB_L", mats)
    db_r = add_dumbbell_parts(col, f"{name}_DB_R", mats)
    # Biceps / Brachialis glow on anterior upper arm (and brachioradialis for hammer curl)
    add_sphere(col, f"{name}_Bicep_L", ox(-0.21, 0.04, 1.23), (0.045, 0.052, 0.110), mats["arm"])
    add_sphere(col, f"{name}_Bicep_R", ox( 0.21, 0.04, 1.23), (0.045, 0.052, 0.110), mats["arm"])

    pelvis = ox(0, 0.0, 0.94)
    chest = ox(0, 0.0, 1.38)
    head = ox(0, 0.01, 1.62)
    sh_l, sh_r = chest + Vector((-0.20, 0, 0)), chest + Vector((0.20, 0, 0))
    el_l, el_r = ox(-0.21, 0.01, 1.07), ox(0.21, 0.01, 1.07)

    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        ang = lerp(math.radians(-82), math.radians(52), p)
        forearm = 0.29
        dy = math.cos(ang) * forearm
        dz = math.sin(ang) * forearm
        hd_l = el_l + Vector((0, dy, dz))
        hd_r = el_r + Vector((0, dy, dz))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head,
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.13, 0.02, 0.48), "ft_L": ox(-0.13, 0.0, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.13, 0.02, 0.48), "ft_R": ox( 0.13, 0.0, 0.05),
        }, f)
        # Supinated curl = horizontal X axis; Hammer curl = vertical/fore-aft tangent axis!
        if hammer:
            db_axis = Vector((0, -math.sin(ang), math.cos(ang)))
        else:
            db_axis = Vector((1, 0, 0))
        place_and_keyframe_dumbbell(db_l, hd_l, db_axis, f)
        place_and_keyframe_dumbbell(db_r, hd_r, db_axis, f)


def build_all_arms(root_col, row_y=0.0, mats=None, total_frames=96):
    col = make_collection("04_Arms", root_col)
    build_triceps_pushdown(col, (-2.0, row_y, 0.0), mats, total_frames)
    _build_curl(col, "Ex16_DumbbellCurl", (0.0, row_y, 0.0), False, mats, total_frames)
    _build_curl(col, "Ex17_HammerCurl",   (2.0, row_y, 0.0), True,  mats, total_frames)
    return col
