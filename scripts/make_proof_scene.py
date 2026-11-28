"""Build the NPR proof scene: one UV sphere named "Orb" (radius 0.15 m)
carrying a Principled material of a known base colour, a camera, and a
black world. The preset under test supplies its own key light.

CLI:
  blender -b --factory-startup -P make_proof_scene.py -- \
      --base E3BB62 --out scene.blend
"""

import sys

import bpy


def hex_to_rgb(value):
    """Hex (sRGB) -> LINEAR rgb. Blender stores material colours linear;
    assigning raw sRGB fractions renders the colour washed out — the
    fixture bug caught by proof run 001's first render."""
    value = value.lstrip("#")

    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return tuple(lin(int(value[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    base = argv[argv.index("--base") + 1] if "--base" in argv else "E3BB62"
    out = argv[argv.index("--out") + 1] if "--out" in argv else "scene.blend"

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=96, ring_count=64, radius=0.15, location=(0, 0, 0))
    orb = bpy.context.active_object
    orb.name = "Orb"

    mat = bpy.data.materials.new("TestBase")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    r, g, b = hex_to_rgb(base)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    orb.data.materials.append(mat)

    bpy.ops.object.camera_add(location=(0, -0.62, 0.18))
    cam = bpy.context.active_object
    cam.rotation_euler = (1.28, 0, 0)
    cam.data.lens = 50
    scene.camera = cam

    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    scene.world = world

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.render.resolution_x = 480
    scene.render.resolution_y = 480
    scene.render.film_transparent = False

    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("PROOF_SCENE_SAVED " + out)


if __name__ == "__main__":
    main()
