"""
Master Blender 3.6 / 4.x Scene Builder — Complete Gym 3D Exercise Library
=========================================================================
Builds all 19 NEW exercises organized cleanly by body part into Collections:
  Row 1 (Y =  6.0): 01_Chest        (5 exercises)
  Row 2 (Y =  3.0): 02_Back         (2 new pulldowns — the 3 rowing models live in ./rowing_3d_blender.py)
  Row 3 (Y =  0.0): 03_Shoulders    (4 exercises)
  Row 4 (Y = -3.0): 04_Arms         (3 exercises)
  Row 5 (Y = -6.0): 05_Legs         (5 exercises)

Usage inside Blender:
  1. Open Blender -> Scripting -> Open this file -> Run Script
     OR terminal: blender --python blender/build_all_blender.py
  2. Set EXPORT_GLB = True below if you also want per-exercise animated .glb files
     for your fitness website (saved to ./glb_exports/).
"""

import math
import os
import sys
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from blender_core import (
    clear_scene, make_collection, create_standard_materials, link_obj,
)
from chest_blender import build_all_chest
from back_blender import build_new_back
from shoulders_blender import build_all_shoulders
from arms_blender import build_all_arms
from legs_blender import build_all_legs

EXPORT_GLB = False
TOTAL_FRAMES = 96


def setup_studio(mats, total_frames=96):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.fps = 24

    # Color management: AgX on Blender 4.x with graceful Filmic fallback on Blender 3.6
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

    # Subtle studio world lighting & backdrop
    world = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.045, 0.055, 0.075, 1.0)
        bg.inputs[1].default_value = 0.65

    # EEVEE soft ambient occlusion & subtle glow (Blender 3.6 / 4.x safe)
    if hasattr(scene, "eevee"):
        for attr, val in (("use_gtao", True), ("use_bloom", True), ("bloom_intensity", 0.04)):
            if hasattr(scene.eevee, attr):
                setattr(scene.eevee, attr, val)

    studio_col = make_collection("00_Studio")

    # Matte studio cyclorama floor so all 19 exercises cast grounded contact shadows
    bpy.ops.mesh.primitive_plane_add(size=28.0, location=(0.0, 0.0, -0.002))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(mats["studio_floor"])
    link_obj(floor, studio_col)

    # 3-Point Studio Lighting: warm Key, cool Fill, crisp Rim back light
    bpy.ops.object.light_add(type="AREA", location=(5.0, -7.5, 9.5))
    key = bpy.context.active_object
    key.name = "KeyLight"
    key.data.energy = 2200
    key.data.size = 6.5
    key.data.color = (1.0, 0.96, 0.91)
    key.rotation_euler = (math.radians(38), 0, math.radians(28))
    link_obj(key, studio_col)

    bpy.ops.object.light_add(type="AREA", location=(-6.5, 5.5, 7.5))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 950
    fill.data.size = 7.0
    fill.data.color = (0.82, 0.90, 1.0)
    fill.rotation_euler = (math.radians(48), 0, math.radians(-135))
    link_obj(fill, studio_col)

    bpy.ops.object.light_add(type="AREA", location=(0.0, 10.0, 6.2))
    rim = bpy.context.active_object
    rim.name = "RimLight"
    rim.data.energy = 1100
    rim.data.size = 9.0
    rim.data.color = (0.78, 0.88, 1.0)
    rim.rotation_euler = (math.radians(-58), 0, 0)
    link_obj(rim, studio_col)

    bpy.ops.object.camera_add(location=(0.0, -14.5, 8.2))
    cam = bpy.context.active_object
    cam.name = "OverviewCamera"
    cam.rotation_euler = (math.radians(60), 0, 0)
    cam.data.lens = 42.0
    scene.camera = cam
    link_obj(cam, studio_col)


def smooth_action_keyframes():
    """Ensures smooth Bezier interpolation on all generated actions for clean looping."""
    for action in getattr(bpy.data, "actions", []):
        for fcurve in getattr(action, "fcurves", []):
            for kp in getattr(fcurve, "keyframe_points", []):
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def export_collections_to_glb(root_collections, out_dir):
    """Exports each exercise sub-collection to its own animated .glb file for web use."""
    os.makedirs(out_dir, exist_ok=True)
    for group_col in root_collections:
        for ex_col in group_col.children:
            bpy.ops.object.select_all(action="DESELECT")
            for obj in ex_col.all_objects:
                obj.select_set(True)
            out_path = os.path.join(out_dir, f"{ex_col.name}.glb")
            bpy.ops.export_scene.gltf(
                filepath=out_path,
                export_format="GLB",
                use_selection=True,
                export_animations=True,
            )
            print(f"Exported: {out_path}")


def main():
    clear_scene()
    mats = create_standard_materials()
    root = make_collection("Gym_3D_Exercises")

    groups = [
        build_all_chest(root,     row_y= 6.0, mats=mats, total_frames=TOTAL_FRAMES),
        build_new_back(root,      row_y= 3.0, mats=mats, total_frames=TOTAL_FRAMES),
        build_all_shoulders(root, row_y= 0.0, mats=mats, total_frames=TOTAL_FRAMES),
        build_all_arms(root,      row_y=-3.0, mats=mats, total_frames=TOTAL_FRAMES),
        build_all_legs(root,      row_y=-6.0, mats=mats, total_frames=TOTAL_FRAMES),
    ]
    setup_studio(mats, TOTAL_FRAMES)
    smooth_action_keyframes()

    if EXPORT_GLB:
        export_collections_to_glb(groups, os.path.join(SCRIPT_DIR, "glb_exports"))

    print("Built all 19 studio-grade animated 3D exercises grouped by body part! Press Space in Blender to play.")


if __name__ == "__main__":
    main()
