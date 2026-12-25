"""
Back Exercises (背 · 2 New — Reusing Existing 3 Rowing Models) — Blender 3.6 / 4.x
==================================================================================
  6. 高位下拉 (Ex06_WideLatPulldown)
  7. 窄距下拉 (Ex07_CloseLatPulldown)
  (坐姿窄距划船 / 坐姿宽距划船 / 哑铃划船 are modeled in ./rowing_3d_blender.py)
"""

from mathutils import Vector
from blender_core import (
    lerp, eval_rep_curve, solve_ik_2bone, make_collection,
    add_box, add_sphere, add_segment_cyl, place_segment, keyframe_transform,
    animate_muscle, add_trajectory_curve,
    create_humanoid_parts, pose_and_keyframe_humanoid,
)


def _frames(total_frames=96, step=4):
    return list(range(1, total_frames + 1, step)) + [total_frames]


def _build_lat_pulldown(parent_col, name, offset, variant, mats, total_frames=96):
    is_wide = variant == "wide"
    col = make_collection(name, parent_col)
    ox = lambda x, y, z: Vector((x + offset[0], y + offset[1], z + offset[2]))

    # Lat Pulldown Machine (Seat + Thigh Roller Pads + Overhead Pulley + Weight Stack)
    add_box(col, f"{name}_Seat", ox(0, 0.0, 0.45), (0.34, 0.42, 0.07), mats["pad"])
    add_box(col, f"{name}_SeatPost", ox(0, 0.0, 0.22), (0.08, 0.08, 0.44), mats["steel"])
    add_segment_cyl(col, f"{name}_ThighPad", ox(-0.24, 0.28, 0.64), ox(0.24, 0.28, 0.64), 0.055, mats["pad"])
    add_segment_cyl(col, f"{name}_ThighPost", ox(0, 0.28, 0.44), ox(0, 0.28, 0.64), 0.022, mats["chrome"])
    add_box(col, f"{name}_Tower", ox(0, 0.65, 1.05), (0.42, 0.22, 2.08), mats["steel"])
    add_box(col, f"{name}_TopArm", ox(0, 0.42, 2.08), (0.14, 0.62, 0.08), mats["steel"])
    pulley = ox(0, 0.22, 2.02)
    add_sphere(col, f"{name}_Pulley", pulley, (0.035, 0.065, 0.065), mats["chrome"])

    parts = create_humanoid_parts(col, name, mats)
    cable = add_segment_cyl(col, f"{name}_Cable", pulley, ox(0, 0.22, 1.4), 0.005, mats["chrome"])
    stack = add_box(col, f"{name}_WeightStack", ox(0, 0.65, 0.42), (0.30, 0.14, 0.30), mats["rubber"])

    if is_wide:
        handle = add_segment_cyl(col, f"{name}_LatBar", ox(-0.40, 0.22, 1.65), ox(0.40, 0.22, 1.65), 0.016, mats["chrome"])
        grip_l = add_segment_cyl(col, f"{name}_LatBarBendL", ox(-0.40, 0.22, 1.65), ox(-0.56, 0.22, 1.56), 0.017, mats["rubber"])
        grip_r = add_segment_cyl(col, f"{name}_LatBarBendR", ox( 0.40, 0.22, 1.65), ox( 0.56, 0.22, 1.56), 0.017, mats["rubber"])
        lat_l = add_sphere(col, f"{name}_Lat_L", ox(-0.14, -0.14, 0.90), (0.055, 0.045, 0.145), mats["back_lat"])
        lat_r = add_sphere(col, f"{name}_Lat_R", ox( 0.14, -0.14, 0.90), (0.055, 0.045, 0.145), mats["back_lat"])
        lat_scale = (0.055, 0.045, 0.145)
        lat_pos_l, lat_pos_r = ox(-0.14, -0.14, 0.90), ox(0.14, -0.14, 0.90)
    else:
        handle = add_box(col, f"{name}_VBar", ox(0, 0.22, 1.65), (0.16, 0.11, 0.12), mats["chrome"])
        grip_l = grip_r = None
        lat_l = add_sphere(col, f"{name}_InnerLat_L", ox(-0.085, -0.15, 0.84), (0.055, 0.040, 0.140), mats["back_lat"])
        lat_r = add_sphere(col, f"{name}_InnerLat_R", ox( 0.085, -0.15, 0.84), (0.055, 0.040, 0.140), mats["back_lat"])
        lat_scale = (0.055, 0.040, 0.140)
        lat_pos_l, lat_pos_r = ox(-0.085, -0.15, 0.84), ox(0.085, -0.15, 0.84)

    pelvis = ox(0, -0.02, 0.54)
    chest = ox(0, -0.10, 0.98)  # ~12 deg athletic lean back
    head = ox(0, -0.12, 1.22)

    traj_pts = []
    for f in _frames(total_frames):
        p, bs = eval_rep_curve(f, total_frames)
        # Shoulder elevation at top stretch -> depression at bottom squeeze
        sh_z = lerp(1.04 + bs * 0.02, 0.97, p)
        sh_l = ox(-0.20, -0.09, sh_z)
        sh_r = ox( 0.20, -0.09, sh_z)

        if is_wide:
            gw = 0.44
            hy = lerp(0.22, 0.14, p)
            hz = lerp(1.60, 1.09, p)
            pole_l = Vector((-0.88, -0.25, -0.40))
            pole_r = Vector(( 0.88, -0.25, -0.40))
        else:
            gw = 0.075
            hy = lerp(0.24, 0.16, p)
            hz = lerp(1.62, 1.04, p)
            pole_l = Vector((-0.18, 0.72, -0.66))
            pole_r = Vector(( 0.18, 0.72, -0.66))

        el_l, hd_l = solve_ik_2bone(sh_l, ox(-gw, hy, hz), 0.31, 0.29, pole_l)
        el_r, hd_r = solve_ik_2bone(sh_r, ox( gw, hy, hz), 0.31, 0.29, pole_r)

        pose_and_keyframe_humanoid(parts, {
            "pelvis": pelvis, "chest": chest, "head": head, "gaze_dir": Vector((0.0, 0.96, 0.22)),
            "sh_L": sh_l, "el_L": el_l, "hd_L": hd_l,
            "sh_R": sh_r, "el_R": el_r, "hd_R": hd_r,
            "hip_L": pelvis + Vector((-0.11, 0, 0)), "kn_L": ox(-0.15, 0.40, 0.50), "ft_L": ox(-0.15, 0.42, 0.05),
            "hip_R": pelvis + Vector(( 0.11, 0, 0)), "kn_R": ox( 0.15, 0.40, 0.50), "ft_R": ox( 0.15, 0.42, 0.05),
        }, f)

        if is_wide:
            place_segment(handle, ox(-0.38, hy, hz + 0.03), ox(0.38, hy, hz + 0.03), 0.016)
            place_segment(grip_l, ox(-0.38, hy, hz + 0.03), ox(-0.54, hy, hz - 0.04), 0.017)
            place_segment(grip_r, ox( 0.38, hy, hz + 0.03), ox( 0.54, hy, hz - 0.04), 0.017)
            keyframe_transform(grip_l, f)
            keyframe_transform(grip_r, f)
            attach = ox(0, hy, hz + 0.04)
        else:
            handle.location = ox(0, hy, hz + 0.04)
            attach = ox(0, hy, hz + 0.10)
        keyframe_transform(handle, f)

        place_segment(cable, pulley, attach, 0.005)
        keyframe_transform(cable, f)

        stack.location = ox(0, 0.65, 0.42 + p * 0.34)
        keyframe_transform(stack, f)

        animate_muscle(lat_l, lat_scale, lat_pos_l, p, f)
        animate_muscle(lat_r, lat_scale, lat_pos_r, p, f)
        if f <= total_frames // 2:
            traj_pts.append(hd_l)
    add_trajectory_curve(col, f"{name}_Trajectory", traj_pts, mats)


def build_new_back(root_col, row_y=0.0, mats=None, total_frames=96):
    col = make_collection("02_Back_NewPulldowns", root_col)
    _build_lat_pulldown(col, "Ex06_WideLatPulldown",  (-1.2, row_y, 0.0), "wide",  mats, total_frames)
    _build_lat_pulldown(col, "Ex07_CloseLatPulldown", ( 1.2, row_y, 0.0), "close", mats, total_frames)
    return col
