"""The practice image: Mira and Fern as orbs at their TRUE relative scale
(diameters = their locked heights, 85 cm and 42.5 cm), each carrying her
own preset — Mira's three-band circuit-blue cel beside Fern's two-band
soft cel, outline widths scaled by the same 0.22%-of-height rule.

The reference design keeps ONE shared outline material per scene, so the
second character's run would recolour the first's outline. The practice
script pins Mira's outline material as a copy before Fern's run, so each
character keeps her own outline colour.

CLI: blender -b --factory-startup -P make_practice_image.py -- --out img.png
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import npr_presets  # noqa: E402
from make_proof_scene import hex_to_rgb  # noqa: E402


def make_orb(name, radius, x, base_hex):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=96, ring_count=64, radius=radius, location=(x, 0, radius))
    orb = bpy.context.active_object
    orb.name = name
    mat = bpy.data.materials.new(name + "Base")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    r, g, b = hex_to_rgb(base_hex)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    orb.data.materials.append(mat)
    return orb


def pin_toon_group(orb):
    """Give this orb's material its OWN copy of the NPR_Toon group.

    Measured behaviour of the reference (practice run, 2026-11-27): a
    second run() in the same scene rebuilds the shared NPR_Toon group,
    and the first character's material — still pointing at the rebuilt
    group — renders black. One configuration per scene is all the
    reference supports as shipped; per-character groups are the fix."""
    for mat in orb.data.materials:
        if not mat or not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "GROUP" and node.node_tree \
                    and node.node_tree.name.startswith("NPR_Toon"):
                copy = node.node_tree.copy()
                copy.name = "NPR_Toon_" + orb.name
                node.node_tree = copy
                return copy.name
    return None


def pin_outline_material(orb):
    """Copy the shared NPR outline material into Mira's outline slot so a
    later preset run (which recolours the shared material) cannot change
    her outline colour."""
    for i, slot in enumerate(orb.material_slots):
        if slot.material and slot.material.name == "NPR_M_Outline":
            copy = slot.material.copy()
            copy.name = "NPR_M_Outline_Mira"
            orb.data.materials[i] = copy
            return copy.name
    return None


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = argv[argv.index("--out") + 1] if "--out" in argv else "practice.png"

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    mira = make_orb("MiraOrb", 0.425, -0.58, "#E3BB62")
    fern = make_orb("FernOrb", 0.2125, 0.42, "#6F9243")

    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    gmat = bpy.data.materials.new("GroundMat")
    gmat.use_nodes = True
    gbsdf = gmat.node_tree.nodes["Principled BSDF"]
    gbsdf.inputs["Base Color"].default_value = (0.012, 0.014, 0.02, 1.0)
    gbsdf.inputs["Roughness"].default_value = 1.0
    ground.data.materials.append(gmat)

    npr_presets.apply_preset("mira", objects=["MiraOrb"])
    pin_outline_material(mira)
    pin_toon_group(mira)
    npr_presets.apply_preset("fern", objects=["FernOrb"])

    bpy.ops.object.camera_add(location=(0, -3.9, 1.15))
    cam = bpy.context.active_object
    cam.rotation_euler = (1.32, 0, 0)
    cam.data.lens = 38
    scene.camera = cam

    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    scene.world = world

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("PRACTICE_DONE " + out)


if __name__ == "__main__":
    main()
