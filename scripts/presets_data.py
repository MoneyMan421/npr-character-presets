"""Preset data — the measured values, with their derivations.

SHADOW TINT RULE: tint = the character's measured deep colour, channels
scaled so the strongest channel is 0.80.
  - Mira: Root Blue Deep #265AAF (measured) (0.149, 0.353, 0.686)
    x 1.166 -> (0.17, 0.41, 0.80)
  - Fern: Trousers slate #55676F (measured) (0.333, 0.404, 0.435)
    x 1.839 -> (0.61, 0.74, 0.80)

OUTLINE WIDTH RULE: 0.22% of the character's height (the reference's
4 mm is 0.22% of a 1.8 m human). Mira 85 cm -> 0.0019 m;
Fern 42.5 cm -> 0.0009 m.

OUTLINE COLOUR: Mira — Root Blue Deep darkened x0.35 -> (0.05, 0.13, 0.24).
Fern — her measured hair #281E1D -> (0.16, 0.12, 0.11).
"""

PRESETS = {
    "mira": {
        "height_m": 0.85,
        "bands": 3,
        "shadow_tint": (0.17, 0.41, 0.80),
        "shadow_source": "Root Blue Deep #265AAF, strongest channel -> 0.80",
        "threshold": 0.0,
        "softness": 0.02,
        "rim": 0.4,
        "spec": 0.0,
        "lighting": "key",
        "outline": 0.0019,
        "outline_color": (0.05, 0.13, 0.24),
        "outline_source": "Root Blue Deep #265AAF darkened x0.35",
        "test_base_hex": "#E3BB62",
        "test_base_name": "Antique Gold (measured)",
    },
    "fern": {
        "height_m": 0.425,
        "bands": 2,
        "shadow_tint": (0.61, 0.74, 0.80),
        "shadow_source": "Trousers slate #55676F, strongest channel -> 0.80",
        "threshold": 0.0,
        "softness": 0.06,
        "rim": 0.2,
        "spec": 0.0,
        "lighting": "key",
        "outline": 0.0009,
        "outline_color": (0.16, 0.12, 0.11),
        "outline_source": "Hair #281E1D (measured)",
        "test_base_hex": "#6F9243",
        "test_base_name": "Leaf Tunic (measured)",
    },
}
