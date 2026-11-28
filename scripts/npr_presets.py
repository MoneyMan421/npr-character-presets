"""NPR Character Presets — Collin's measured characters, as toon parameters.

The reference toon call (el4cteo/blender-stylized-npr, MIT, vendored under
vendor/) ships one generic look: a lavender shadow tint (0.6, 0.55, 0.75)
and a 4 mm outline for every character. These presets replace the generic
values with each character's own measured palette, by stated rules:

SHADOW TINT RULE: tint = the character's measured deep colour, channels
scaled so the strongest channel is 0.80.
  - Mira: Root Blue Deep #265AAF (measured from her warrior-outfit sheet)
    (0.149, 0.353, 0.686) x 1.166 -> (0.17, 0.41, 0.80)
  - Fern: Trousers slate #55676F (measured from her colour sheet)
    (0.333, 0.404, 0.435) x 1.839 -> (0.61, 0.74, 0.80)

OUTLINE WIDTH RULE: 0.22% of the character's height — the reference's
4 mm is 0.22% of a 1.8 m human; the width scales with the character.
  - Mira, 85 cm   -> 0.0019 m
  - Fern, 42.5 cm -> 0.0009 m

OUTLINE COLOUR: Mira — Root Blue Deep darkened x0.35 -> (0.05, 0.13, 0.24).
Fern — her measured hair colour #281E1D -> (0.16, 0.12, 0.11).

BANDS / SOFTNESS / RIM are design choices of record: Mira reads in three
bands with a hard cel edge and a real rim (her glow); Fern in two bands
with a softer edge and a light rim (the children's line is gentler).

TEST BASE colours (what the proof renders): Mira on her measured Antique
Gold #E3BB62; Fern on her measured Leaf Tunic #6F9243.

Run inside Blender:
  import npr_presets as p; p.apply_preset("mira", objects=["Orb"])
CLI:
  blender -b scene.blend -P npr_presets.py -- --preset mira --objects Orb
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "vendor",
                                "blender-stylized-npr-1.3.3", "scripts"))
import toon_setup  # noqa: E402  (MIT, (c) 2026 El4cteo — see vendor/)
from presets_data import PRESETS  # noqa: E402

_RUN_KEYS = ("bands", "shadow_tint", "threshold", "softness", "rim", "spec",
             "lighting", "outline", "outline_color")


def _compat_outline_material():
    """Blender 4.2.9 compatibility shim (measured, run 001): the reference
    _outline_material() reads mat.node_tree on a freshly created material,
    which is None on 4.2.9 until use_nodes is set — the reference targets
    5.3, where this does not bite. Pre-creating the outline material with
    nodes enabled lets the unmodified reference run. Vendor files are not
    patched."""
    import bpy
    mat = bpy.data.materials.get("NPR_M_Outline")
    if mat is None:
        mat = bpy.data.materials.new("NPR_M_Outline")
    if not mat.use_nodes:
        mat.use_nodes = True


def apply_preset(name, objects=None, **overrides):
    preset = PRESETS[name]
    kwargs = {k: preset[k] for k in _RUN_KEYS}
    kwargs.update(overrides)
    _compat_outline_material()
    return toon_setup.run(objects=objects, **kwargs)


def _cli():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    preset = argv[argv.index("--preset") + 1] if "--preset" in argv else "mira"
    objects = []
    if "--objects" in argv:
        i = argv.index("--objects") + 1
        while i < len(argv) and not argv[i].startswith("--"):
            objects.append(argv[i])
            i += 1
    apply_preset(preset, objects=objects or None)
    print("PRESET_APPLIED " + preset)


if __name__ == "__main__":
    _cli()
