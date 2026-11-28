---
name: npr-character-presets
description: "Apply Collin's characters' measured toon looks in Blender — Mira's circuit-blue three-band cel or Fern's soft two-band cel — instead of a generic NPR default. Use when toon-shading, cel-shading, or NPR-rendering Mira, Fern, or a character with a measured palette, and when a toon render needs checking against the character's locked colours. Preset values are derived from the characters' measured palettes by stated rules, and the proof renders are scored pixel-by-pixel against the predicted band colours."
---

# NPR Character Presets

By Collin. A measurement record, not a warranty.

The reference toon call (el4cteo/blender-stylized-npr, MIT, vendored
unmodified under `vendor/`) ships one generic look: a lavender shadow
tint and a 4 mm outline for every character ever. These presets replace
the generic values with each character's own **measured** palette, and
the pack proves the result in rendered pixels.

## The presets

| | Mira | Fern |
|---|---|---|
| Height | 85 cm | 42.5 cm |
| Bands | 3 | 2 |
| Shadow tint (sRGB) | (0.17, 0.41, 0.80) | (0.61, 0.74, 0.80) |
| Softness | 0.02 (hard cel) | 0.06 (soft cel) |
| Rim | 0.4 | 0.2 |
| Outline width | 0.0019 m | 0.0009 m |
| Outline colour (sRGB) | (0.05, 0.13, 0.24) | (0.16, 0.12, 0.11) |

## How the values are derived (the rules are the skill)

- **Shadow tint** = the character's measured deep colour, channels
  scaled so the strongest channel is 0.80. Mira: Root Blue Deep
  #265AAF → (0.17, 0.41, 0.80). Fern: Trousers slate #55676F →
  (0.61, 0.74, 0.80).
- **Outline width** = 0.22% of the character's height. The reference's
  4 mm is 0.22% of a 1.8 m human; a 42.5 cm character does not get a
  human's outline.
- **Outline colour**: Mira — Root Blue Deep darkened ×0.35. Fern — her
  measured hair colour #281E1D.
- Bands, softness, and rim are design choices of record: Mira reads in
  three bands with a real rim (her glow); Fern in two, softer (the
  children's line is gentler).

A new character gets a preset by measuring her palette and applying the
same rules — never by copying another character's numbers.

## Run it

```
blender -b scene.blend -P scripts/render_preset.py -- --preset mira --out render.png
python3 scripts/score_render.py render.png --preset mira
```

The scorer classifies every sphere/character pixel to the nearest
predicted band colour (lit = base; mid = base × (0.45 + 0.55·tint);
shadow = base × tint, multiplied in linear space) and reports each
band's median ΔE against its prediction, plus the outline match along
the silhouette.

## Proof — run 001, 2026-11-27

Measured on Blender **4.2.9 LTS**, Cycles, test sphere per character on
her signature measured colour (Mira: Antique Gold #E3BB62; Fern: Leaf
Tunic #6F9243). Full record: `records/run-001/`.

| Preset | Lit ΔE | Mid ΔE | Shadow ΔE | Outline | Verdict |
|---|---|---|---|---|---|
| Mira (3 bands) | 0.65 | 3.32 | 0.22 | 42.7% of edge px | **PASS** |
| Fern (2 bands) | 0.68 | — | 0.18 | 86.9% of edge px | **PASS** |

Tolerances: lit ΔE ≤ 6, mid/shadow ΔE ≤ 8, each band ≥ 3% of pixels,
outline ≥ 5% of edge pixels. Unclassified pixels (rim, anti-aliasing):
5.2% (Mira), 2.6% (Fern). The shadow band is a small crescent (6.5%)
under the reference's default key-light direction — present, and exact.

## Compatibility — measured findings

The reference targets Blender 5.3 and **does not run as-is on 4.2.9**:
its outline-material step reads a fresh material's node tree, which is
empty until nodes are enabled on 4.2.9. This pack pre-creates that one
material with nodes on (a shim in `npr_presets.py`); the vendored files
are **not** patched. With the shim, the reference runs on 4.2.9 and the
renders above are its output. Blender 5.x remains unverified here.

**One configuration per scene, as shipped.** The reference keeps a
single shared NPR_Toon group and a single shared outline material: a
second character's run rebuilds the group and the first character
renders black, and the second run recolours the first's outline. The
practice scene (`scripts/make_practice_image.py`) shows the fix this
pack uses — pin a copy of the group and of the outline material per
character before the next run — with Mira and Fern side by side at
their true relative scale (85 cm beside 42.5 cm), each in her own
preset: `proof/practice-mira-fern.png`.

## Limits

- Proven on a test sphere per character, not on a production character
  mesh — no character .blend exists yet to prove against.
- The scorer verifies band colours and outline. It does not judge
  whether a shot looks good; that stays a human call.
