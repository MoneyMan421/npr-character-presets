# NPR Character Presets

Mira's and Fern's **measured** toon looks for Blender — shadow tints,
outline widths and colours derived from their measured palettes by
stated rules, and proven in rendered pixels.

By Collin. A measurement record, not a warranty.

The reference toon call (el4cteo/blender-stylized-npr, MIT, vendored
unmodified under `vendor/`) ships one generic look for every character:
a lavender shadow tint (0.6, 0.55, 0.75) and a 4 mm outline. These
presets replace the generic values with each character's own colours:

| | Mira | Fern |
|---|---|---|
| Bands | 3 | 2 |
| Shadow tint (sRGB) | (0.17, 0.41, 0.80) | (0.61, 0.74, 0.80) |
| Outline width | 0.0019 m (85 cm) | 0.0009 m (42.5 cm) |
| Outline colour (sRGB) | (0.05, 0.13, 0.24) | (0.16, 0.12, 0.11) |

The derivation rules are the point: shadow tint = the character's
measured deep colour scaled so its strongest channel is 0.80; outline
width = 0.22% of her height; a new character gets a preset by measuring
her palette and applying the same rules — never by copying numbers.

## What you get

- `SKILL.md` — the skill pack: the presets, the derivation rules, how
  to run and score, the proof, the compatibility findings, the limits.
- `scripts/` — presets data, the apply wrapper, the render scorer, and
  the proof/practice scene builders.
- `vendor/blender-stylized-npr-1.3.3/` — the MIT reference, unmodified
  (© 2026 El4cteo).
- `records/run-001/` — the proof: run log, measurements, raw scores,
  and Proof Record NPR-001 (Proof Record standard v0.3.0).
- `proof/` — the renders: one scored proof per character, and the
  practice image (both characters at true relative scale, 85 cm beside
  42.5 cm, one preset each).

## The proof, in one table

Measured on Blender 4.2.9 LTS, Cycles (full record in
`records/run-001/`):

| Preset | Lit ΔE | Mid ΔE | Shadow ΔE | Outline | Verdict |
|---|---|---|---|---|---|
| Mira (Antique Gold #E3BB62) | 0.65 | 3.32 | 0.22 | 42.7% of edge px | **PASS** |
| Fern (Leaf Tunic #6F9243) | 0.68 | — | 0.18 | 86.9% of edge px | **PASS** |

## Two findings about the reference, measured in run 001

1. It does not run as-is on Blender 4.2.9 (its outline step reads a
   fresh material's node tree, empty until nodes are enabled). This
   pack's wrapper pre-creates that material; the vendored files are
   not patched. Blender 5.x is unverified here.
2. It holds one toon configuration per scene as shipped — a second
   run rebuilds the shared group and the first character renders
   black. The practice scene pins a group copy and an outline copy
   per character; that is the fix this pack uses.

Companion skill: **Verified Shapekeys**
(github.com/MoneyMan421/verified-shapekeys) — the ARKit 52 + 15
visemes, created non-destructively and checked name-by-name.
