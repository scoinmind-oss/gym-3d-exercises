"""
Shoulder Exercises (肩 · 4) — Blender 3.6 / 4.x Rig & Animation Builders
========================================================================
  11. 坐姿史密斯推肩   (Ex11_SmithShoulderPress)
  12. 侧平举           (Ex12_LateralRaise)
  13. 面拉             (Ex13_FacePull)
  14. 蝴蝶机反向飞鸟   (Ex14_ReversePecDeck)
"""

import math
from mathutils import Vector
from blender_core import (
    lerp, eval_rep_curve, solve_ik_2bone, make_collection,
    add_box, add_sphere, add_segment_cyl, place_segment, keyframe_transform,
    create_humanoid_parts, pose_and_keyframe_humanoid,
    add_dumbbell_parts, place_and_keyframe_dumbbell,
    add_barbell_parts, place_and_keyframe_barbell, add_smith_frame,
)


def _frames(total_frames=96, step=4):
    return list(range(1, total_frames + 1, step)) + [total_frames]


def build_smith_shoulder_press(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex11_SmithShoulderPress", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    add_smith_frame(col, "Ex11", ox, mats)
    add_box(col, "Ex11_Seat", ox(0, 0.02, 0.44), (0.32, 0.42, 0.07), mats["pad"])
    add_box(col, "Ex11_Backrest", ox(0, -0.18, 0.88), (0.30, 0.07, 0.78), mats["pad"], (math.radians(-10), 0, 0))
    add_box(col, "Ex11_SeatLeg", ox(0, -0.05, 0.22), (0.08, 0.08, 0.44), mats["steel"])

    parts = create_humanoid_parts(col, "Ex11", mats)
    bb = add_barbell_parts(col, "Ex11_SmithBar", mats, half_len=0.80)
    add_sphere(col, "Ex11_Delt_L", ox(-0.21, 0.01, 1.04), (0.068, 0.064, 0.064), mats["shoulder"])
    add_sphere(col, "Ex11_Delt_R", ox( 0.21, 0.01, 1.04), (0.068, 0.064, 0.064), mats["shoulder"])

    pelvis = ox(0, 0.0, 0.54)
    chest = ox(0, -0.06, 0.99)
    head = ox(0, -0.07, 1.23)
    sh_l = chest + Vector((-0.20, 0.02, 0.02))
    sh_r = chest + Vector(( 0.20, 0.02, 0.02))

    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        bar_z = lerp(1.16, 1.59, p)
        bar_c = ox(0, 0.18, bar_z)
        el_l, hd_l = solve_ik_2bone(sh_l, ox(-0.34, 0.18, bar_z), 0.31, 0.29, Vector((-0.82, 0.35, -0.45)))
        el_r, hd_r = solve_ik_2bone(sh_r, ox( 0.34, 0.18, bar_z), 0.31, 0.29, Vector(( 0.82, 0.35, -0.45)))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head,
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.16, 0.42, 0.48), "ft_L": ox(-0.16, 0.44, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.16, 0.42, 0.48), "ft_R": ox( 0.16, 0.44, 0.05),
        }, f)
        place_and_keyframe_barbell(bb, bar_c, f)


def build_lateral_raise(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex12_LateralRaise", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    parts = create_humanoid_parts(col, "Ex12", mats)
    db_l = add_dumbbell_parts(col, "Ex12_DB_L", mats)
    db_r = add_dumbbell_parts(col, "Ex12_DB_R", mats)
    add_sphere(col, "Ex12_LatDelt_L", ox(-0.22, 0.04, 1.40), (0.062, 0.058, 0.065), mats["shoulder"])
    add_sphere(col, "Ex12_LatDelt_R", ox( 0.22, 0.04, 1.40), (0.062, 0.058, 0.065), mats["shoulder"])

    pelvis = ox(0, 0.0, 0.94)
    chest = ox(0, 0.05, 1.38)
    head = ox(0, 0.07, 1.62)
    sh_l = chest + Vector((-0.20, 0, 0.01))
    sh_r = chest + Vector(( 0.20, 0, 0.01))

    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Scapular plane (~20 deg forward) up to shoulder height
        ang = lerp(math.radians(8), math.radians(86), p)
        reach = 0.56
        hx = 0.20 + math.sin(ang) * reach * 0.94
        hy = 0.06 + math.sin(ang) * reach * 0.26
        hz = 1.39 - math.cos(ang) * reach
        el_l, hd_l = solve_ik_2bone(sh_l, ox(-hx, hy, hz), 0.31, 0.29, Vector((-0.35, -0.85, 0.38)))
        el_r, hd_r = solve_ik_2bone(sh_r, ox( hx, hy, hz), 0.31, 0.29, Vector(( 0.35, -0.85, 0.38)))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head,
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.13, 0.02, 0.48), "ft_L": ox(-0.13, 0.0, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.13, 0.02, 0.48), "ft_R": ox( 0.13, 0.0, 0.05),
        }, f)
        place_and_keyframe_dumbbell(db_l, hd_l, Vector((0, 1, 0)), f)
        place_and_keyframe_dumbbell(db_r, hd_r, Vector((0, 1, 0)), f)


def build_face_pull(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex13_FacePull", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    add_box(col, "Ex13_Tower", ox(0, 1.15, 1.05), (0.34, 0.22, 2.08), mats["steel"])
    pulley = ox(0, 1.04, 1.54)
    add_sphere(col, "Ex13_Pulley", pulley, (0.04, 0.06, 0.06), mats["chrome"])

    parts = create_humanoid_parts(col, "Ex13", mats)
    rope_c = add_segment_cyl(col, "Ex13_Cable", pulley, ox(0, 0.6, 1.50), 0.005, mats["chrome"])
    rope_l = add_segment_cyl(col, "Ex13_RopeL", ox(0, 0.5, 1.50), ox(-0.2, 0.4, 1.50), 0.014, mats["rubber"])
    rope_r = add_segment_cyl(col, "Ex13_RopeR", ox(0, 0.5, 1.50), ox( 0.2, 0.4, 1.50), 0.014, mats["rubber"])
    add_sphere(col, "Ex13_RearDelt_L", ox(-0.21, -0.06, 1.40), (0.058, 0.048, 0.056), mats["shoulder"])
    add_sphere(col, "Ex13_RearDelt_R", ox( 0.21, -0.06, 1.40), (0.058, 0.048, 0.056), mats["shoulder"])

    pelvis = ox(0, 0.0, 0.94)
    chest = ox(0, -0.04, 1.38)
    head = ox(0, -0.04, 1.62)
    sh_l = chest + Vector((-0.20, 0, 0.02))
    sh_r = chest + Vector(( 0.20, 0, 0.02))

    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Pull rope apart toward forehead + external rotation (double-bicep finish!)
        hx = lerp(0.10, 0.34, p)
        hy = lerp(0.54, 0.08, p)
        hz = lerp(1.48, 1.58, p)
        el_l, hd_l = solve_ik_2bone(sh_l, ox(-hx, hy, hz), 0.31, 0.29, Vector((-0.92, -0.20, -0.32)))
        el_r, hd_r = solve_ik_2bone(sh_r, ox( hx, hy, hz), 0.31, 0.29, Vector(( 0.92, -0.20, -0.32)))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head,
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.14,  0.22, 0.48), "ft_L": ox(-0.14,  0.24, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.14, -0.18, 0.48), "ft_R": ox( 0.14, -0.24, 0.05),
        }, f)
        knot = ox(0, hy + 0.36, hz - 0.02)
        place_segment(rope_c, pulley, knot, 0.005)
        place_segment(rope_l, knot, hd_l, 0.014)
        place_segment(rope_r, knot, hd_r, 0.014)
        for o in (rope_c, rope_l, rope_r):
            keyframe_transform(o, f)


def build_reverse_pec_deck(parent_col, offset, mats, total_frames=96):
    col = make_collection("Ex14_ReversePecDeck", parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # Reverse Pec Deck (facing into front chest pad)
    add_box(col, "Ex14_Seat", ox(0, 0.0, 0.45), (0.34, 0.40, 0.07), mats["pad"])
    add_box(col, "Ex14_ChestPad", ox(0, 0.18, 0.88), (0.26, 0.08, 0.56), mats["pad"])
    add_box(col, "Ex14_Tower", ox(0, 0.62, 0.92), (0.42, 0.24, 1.80), mats["steel"])
    add_box(col, "Ex14_TopArm", ox(0, 0.35, 1.65), (0.76, 0.65, 0.07), mats["steel"])

    parts = create_humanoid_parts(col, "Ex14", mats)
    arm_l = add_segment_cyl(col, "Ex14_ArmL", ox(-0.32, 0.15, 1.60), ox(-0.2, 0.6, 1.0), 0.020, mats["chrome"])
    arm_r = add_segment_cyl(col, "Ex14_ArmR", ox( 0.32, 0.15, 1.60), ox( 0.2, 0.6, 1.0), 0.020, mats["chrome"])
    add_sphere(col, "Ex14_RearDelt_L", ox(-0.21, -0.05, 1.02), (0.058, 0.048, 0.056), mats["shoulder"])
    add_sphere(col, "Ex14_RearDelt_R", ox( 0.21, -0.05, 1.02), (0.058, 0.048, 0.056), mats["shoulder"])

    pelvis = ox(0, 0.0, 0.54)
    chest = ox(0, 0.06, 0.99)
    head = ox(0, 0.08, 1.23)
    sh_l = chest + Vector((-0.20, 0, 0.02))
    sh_r = chest + Vector(( 0.20, 0, 0.02))

    for f in _frames(total_frames):
        p, _ = eval_rep_curve(f, total_frames)
        # Sweep from front (16 deg) wide out to shoulder plane (86 deg)
        ang = lerp(math.radians(16), math.radians(86), p)
        rad = 0.56
        hd_l = ox(-math.sin(ang) * rad - 0.06, math.cos(ang) * rad + 0.06, 1.00)
        hd_r = ox( math.sin(ang) * rad + 0.06, math.cos(ang) * rad + 0.06, 1.00)
        el_l, hd_l_ik = solve_ik_2bone(sh_l, hd_l, 0.31, 0.29, Vector((-0.65, -0.72, -0.22)))
        el_r, hd_r_ik = solve_ik_2bone(sh_r, hd_r, 0.31, 0.29, Vector(( 0.65, -0.72, -0.22)))

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head,
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l_ik,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r_ik,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.18, 0.30, 0.44), "ft_L": ox(-0.18, 0.30, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.18, 0.30, 0.44), "ft_R": ox( 0.18, 0.30, 0.05),
        }, f)
        place_segment(arm_l, ox(-0.32, 0.15, 1.60), hd_l_ik, 0.020)
        place_segment(arm_r, ox( 0.32, 0.15, 1.60), hd_r_ik, 0.020)
        keyframe_transform(arm_l, f)
        keyframe_transform(arm_r, f)


def build_all_shoulders(root_col, row_y=0.0, mats=None, total_frames=96):
    col = make_collection("03_Shoulders", root_col)
    build_smith_shoulder_press(col, (-3.3, row_y, 0.0), mats, total_frames)
    build_lateral_raise(col,        (-1.1, row_y, 0.0), mats, total_frames)
    build_face_pull(col,            ( 1.1, row_y, 0.0), mats, total_frames)
    build_reverse_pec_deck(col,     ( 3.3, row_y, 0.0), mats, total_frames)
    return col
