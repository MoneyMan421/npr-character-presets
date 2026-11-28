"""Score an NPR proof render against its preset's expected colours.

Reads the render PNG, masks the sphere (non-black pixels), clusters the
sphere pixels into `bands` luminance clusters, and compares each cluster's
median colour with the colour the node math predicts:
  lit    = base
  mid    = base x (0.45 + 0.55 x tint)   (bands = 3 only)
  shadow = base x tint
multiplication in linear space, comparison in sRGB via CIE76 Delta E.
Also measures the outline: silhouette-edge pixels matching the preset's
outline colour within Delta E 12.

Usage:
  python3 score_render.py render.png --preset mira
Prints one JSON object with every figure and the verdict.
Tolerances of record: lit Delta E <= 6, mid/shadow Delta E <= 8,
outline matches >= 5% of edge pixels.
"""

import argparse
import json
import math

import numpy as np
from PIL import Image

from presets_data import PRESETS


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin_to_srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_srgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def srgb_to_lab(rgb):
    r, g, b = (srgb_to_lin(c) for c in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 1.0
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116

    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def delta_e(rgb1, rgb2):
    l1, l2 = srgb_to_lab(rgb1), srgb_to_lab(rgb2)
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(l1, l2)))


def expected_colours(preset):
    base = hex_to_srgb(preset["test_base_hex"])
    tint = preset["shadow_tint"]
    base_lin = [srgb_to_lin(c) for c in base]
    tint_lin = [srgb_to_lin(c) for c in tint]
    shadow = tuple(lin_to_srgb(bl * tl) for bl, tl in zip(base_lin, tint_lin))
    out = {"lit": base, "shadow": shadow}
    if preset["bands"] == 3:
        mid_fac = [0.45 + 0.55 * tl for tl in tint_lin]
        out["mid"] = tuple(lin_to_srgb(bl * f)
                           for bl, f in zip(base_lin, mid_fac))
    return out


def classify_bands(pixels, expected):
    """Assign each sphere pixel to the nearest expected band colour in
    Lab space (Delta E <= 15), or to 'other' (rim, anti-aliasing, the
    outline seen through the mask). Luminance clustering was tried first
    and mis-assigned: the shadow crescent is small, so the clusters split
    the lit region instead. Returns per-band median colours and shares."""
    labs = {name: srgb_to_lab(rgb) for name, rgb in expected.items()}
    names = list(expected)
    px = pixels / 255.0
    # vectorised Lab conversion, same formulas as srgb_to_lab
    lin = np.where(px <= 0.04045, px / 12.92,
                   ((px + 0.055) / 1.055) ** 2.4)
    xyz = np.stack([
        (0.4124 * lin[:, 0] + 0.3576 * lin[:, 1] + 0.1805 * lin[:, 2]) / 0.95047,
        (0.2126 * lin[:, 0] + 0.7152 * lin[:, 1] + 0.0722 * lin[:, 2]),
        (0.0193 * lin[:, 0] + 0.1192 * lin[:, 1] + 0.9505 * lin[:, 2]) / 1.08883,
    ], axis=1)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    lab = np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]),
                    200 * (f[:, 1] - f[:, 2])], axis=1)
    dists = np.stack([np.linalg.norm(lab - np.array(labs[n]), axis=1)
                      for n in names], axis=1)
    nearest = np.argmin(dists, axis=1)
    mind = dists[np.arange(len(px)), nearest]
    out = {}
    for j, name in enumerate(names):
        sel = px[(nearest == j) & (mind <= 15)]
        out[name] = {
            "pixels": int(len(sel)),
            "share_pct": round(100.0 * len(sel) / len(px), 1),
            "median_srgb": tuple(float(np.median(sel[:, c]))
                                 for c in range(3)) if len(sel) else None,
        }
    out["other"] = {"pixels": int((mind > 15).sum()),
                    "share_pct": round(100.0 * float((mind > 15).mean()), 1)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("render")
    ap.add_argument("--preset", required=True)
    args = ap.parse_args()
    preset = PRESETS[args.preset]

    img = np.asarray(Image.open(args.render).convert("RGB")).astype(float)
    mask = img.max(axis=2) > 6
    pixels = img[mask]
    expected = expected_colours(preset)
    classified = classify_bands(pixels, expected)

    bands_out = {}
    ok = True
    for name in expected:
        info = classified[name]
        tol = 6.0 if name == "lit" else 8.0
        if info["median_srgb"] is None:
            bands_out[name] = {"pixels": 0, "share_pct": 0.0,
                               "pass": False, "reason": "band not found"}
            ok = False
            continue
        de = delta_e(info["median_srgb"], expected[name])
        band_pass = de <= tol and info["share_pct"] >= 3.0
        bands_out[name] = {
            "measured_srgb": [round(c, 4) for c in info["median_srgb"]],
            "expected_srgb": [round(c, 4) for c in expected[name]],
            "delta_e": round(de, 2),
            "tolerance": tol,
            "share_pct": info["share_pct"],
            "pass": band_pass,
        }
        ok = ok and band_pass
    other_share = classified["other"]["share_pct"]

    # outline: sphere pixels adjacent to background
    edge = np.zeros_like(mask)
    edge[1:, :] |= mask[1:, :] & ~mask[:-1, :]
    edge[:-1, :] |= mask[:-1, :] & ~mask[1:, :]
    edge[:, 1:] |= mask[:, 1:] & ~mask[:, :-1]
    edge[:, :-1] |= mask[:, :-1] & ~mask[:, 1:]
    edge_pixels = img[edge & mask]
    oc = preset["outline_color"]
    match = 0
    for px in edge_pixels[::7]:  # sample every 7th edge pixel
        if delta_e(tuple(px / 255.0), oc) <= 12:
            match += 1
    sampled = len(edge_pixels[::7])
    outline_pct = 100.0 * match / sampled if sampled else 0.0
    outline_pass = outline_pct >= 5.0
    ok = ok and outline_pass

    print(json.dumps({
        "preset": args.preset,
        "base_hex": preset["test_base_hex"],
        "sphere_pixels": int(mask.sum()),
        "other_share_pct": other_share,
        "bands": bands_out,
        "outline": {
            "expected_srgb": list(oc),
            "edge_pixels_sampled": int(sampled),
            "matching_pct": round(outline_pct, 1),
            "pass": outline_pass,
        },
        "verdict": "PASS" if ok else "FAIL",
    }, indent=1))


if __name__ == "__main__":
    main()
