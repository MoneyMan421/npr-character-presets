# Run 001 — NPR Character Presets proof

Date: 2026-11-27. Machine: this VM. Blender 4.2.9 LTS. Reference:
el4cteo/blender-stylized-npr v1.3.3 (MIT), vendored unmodified,
toon_setup.py sha256 03272a542900ae68207b8dc809d028393f294ad9fc3250e929f718f273145c3a.

## Steps and measured results

1. **Mira preset** on a test sphere, base Antique Gold #E3BB62 (measured),
   Cycles 480×480 → scored: lit ΔE 0.65 (63.5% of pixels), mid ΔE 3.32
   (24.8%), shadow ΔE 0.22 (6.5%), outline 42.7% of edge pixels matched,
   unclassified 5.2% → **PASS**. Raw: `score-mira.json`.
2. **Fern preset** on a test sphere, base Leaf Tunic #6F9243 (measured)
   → lit ΔE 0.68 (90.8%), shadow ΔE 0.18 (6.6%), outline 86.9%,
   unclassified 2.6% → **PASS**. Raw: `score-fern.json`.
3. **Practice image**: both orbs at true scale (diameters 85 cm /
   42.5 cm) in one scene, one preset each → `proof/practice-mira-fern.png`.
   Works only with per-character copies of the toon group and the
   outline material pinned (see findings).

## Findings (all measured in this run)

- **The reference does not run as-is on Blender 4.2.9.** Its outline
  step reads a fresh material's node tree, which is None on 4.2.9 until
  nodes are enabled (the reference targets 5.3). Fix applied in this
  pack's wrapper only: pre-create that material with nodes on. Vendor
  files untouched.
- **One toon configuration per scene, as shipped.** A second run()
  rebuilds the shared NPR_Toon group and the first character renders
  black; the shared outline material also takes the second run's
  colour. Fix: pin a group copy + outline-material copy per character.
- **First scoring attempt FAILED on this pack's own faults**, kept here
  on the record: (a) the fixture set the base colour in sRGB fractions
  where Blender stores linear — the render came out washed pale and
  every band missed; (b) the scorer's luminance clustering mis-assigned
  bands because the shadow crescent is small (6.5%) — replaced with
  nearest-predicted-colour classification in Lab space. Both fixed;
  the passing figures above are from the corrected run.

## Verdict

Both presets reproduce their predicted colours in rendered pixels on
4.2.9, and the two-character practice scene renders with each character
in her own preset. Proof Record NPR-001.
