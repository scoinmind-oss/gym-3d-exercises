"""
Master Blender 3.6 / 4.x Scene Builder — Complete Gym 3D Exercise Library
=========================================================================
Builds all 19 NEW exercises organized cleanly by body part into Collections:
  Row 1 (Y =  6.0): 01_Chest        (5 exercises)
  Row 2 (Y =  3.0): 02_Back         (2 new pulldowns — the 3 rowing models live in ../rowing_3d_blender.py)
  Row 3 (Y =  0.0): 03_Shoulders    (4 exercises)
  Row 4 (Y = -3.0): 04_Arms         (3 exercises)
  Row 5 (Y = -6.0): 05_Legs         (5 exercises)

Usage inside Blender:
  1. Open Blender -> Scripting -> Open this file -> Run Script
     OR terminal: blender --python /home/antigravity/fitness_3d_blender/build_all_blender.py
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


def setup_studio(total_frames=96):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.fps = 24

    studio_col = make_collection("00_Studio")
    bpy.ops.object.light_add(type="AREA", location=(4.0, -6.0, 9.0))
    key = bpy.context.active_object
    key.name = "KeyLight"
    key.data.energy = 1800
    key.data.size = 6.0
    key.rotation_euler = (math.radians(38), 0, math.radians(28))
    link_obj(key, studio_col)

    bpy.ops.object.light_add(type="AREA", location=(-6.0, 5.0, 7.0))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 900
    fill.data.size = 6.0
    fill.rotation_euler = (math.radians(48), 0, math.radians(-135))
    link_obj(fill, studio_col)

    bpy.ops.object.camera_add(location=(0.0, -14.5, 8.2))
    cam = bpy.context.active_object
    cam.name = "OverviewCamera"
    cam.rotation_euler = (math.radians(60), 0, 0)
    scene.camera = cam
    link_obj(cam, studio_col)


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
    setup_studio(TOTAL_FRAMES)

    if EXPORT_GLB:
        export_collections_to_glb(groups, os.path.join(SCRIPT_DIR, "glb_exports"))

    print("Built all 19 new animated 3D exercises grouped by body part! Press Space in Blender to play.")


if __name__ == "__main__":
    main()
