"""Apply a character preset to the proof scene and render it, in one
Blender session. CLI:
  blender -b scene.blend -P render_preset.py -- --preset mira --out r.png
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import npr_presets  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    preset = argv[argv.index("--preset") + 1] if "--preset" in argv else "mira"
    out = argv[argv.index("--out") + 1] if "--out" in argv else "render.png"
    npr_presets.apply_preset(preset, objects=["Orb"])
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("RENDER_DONE " + out)


if __name__ == "__main__":
    main()
