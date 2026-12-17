"""Prepare a wide illustration on a white background for the website.

Usage:  python tools/prepare_scene.py <source.png> <output base path without extension>

Turns the white background into transparency (the white connected to the image
border plus flat white sky seen through the canopy; light parts of the drawing
such as birch bark are kept), softens
the edge, trims empty space above and below (not left/right, so horizontal
positions stay valid), and writes a WebP plus a PNG fallback 1560 px wide.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

WIDTH = 1560      # about 2x the widest display size on the page
LIGHT = 236       # min(R,G,B) above which a border-connected pixel counts as background


def prepare(src, base):
    px = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    light = px.min(axis=2)

    seeds = np.zeros(light.shape, bool)
    seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
    bg = ndimage.binary_propagation(seeds & (light >= LIGHT), mask=light >= LIGHT)
    # Sky seen through the canopy: enclosed, flat (neutral) white patches are background too.
    # Birch bark is not affected: it is not flat white over a large enough area.
    spread = px.max(axis=2) - px.min(axis=2)
    enc = (light >= LIGHT) & ~bg
    lab, n = ndimage.label(enc)
    if n:
        idx = np.arange(1, n + 1)
        area = ndimage.sum(enc, lab, idx)
        flat = ndimage.mean(spread, lab, idx)
        bg |= np.isin(lab, idx[(area >= 60) & (flat < 4)])

    alpha = np.full(light.shape, 255.0)
    alpha[bg] = 0
    band = ndimage.binary_dilation(bg, iterations=3) & ~bg     # soft edge: colour-to-alpha against white
    t = np.clip((255 - light[band]) / (255 - 170), 0.0, 1.0)
    alpha[band] = 255 * t
    safe = np.maximum(t, 1e-3)[:, None]
    px[band] = np.clip((px[band] - (1 - safe) * 255) / safe, 0, 255)

    rows = np.where((alpha > 40).any(axis=1))[0]
    top, bottom = max(rows.min() - 6, 0), min(rows.max() + 6, alpha.shape[0] - 1)
    out = Image.fromarray(np.dstack([px, alpha])[top:bottom + 1].astype(np.uint8), 'RGBA')
    out = out.convert('RGBa').resize((WIDTH, round(out.size[1] * WIDTH / out.size[0])), Image.LANCZOS).convert('RGBA')
    out.save(base + '.webp', quality=86, method=6)
    out.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(base + '.png', optimize=True)

    # Horizontal centre of each island, measured near the bottom of the drawing
    a = np.asarray(out)[..., 3] > 40
    rows = np.where(a.any(axis=1))[0]
    strip = a[rows.min() + int(0.80 * (rows.max() - rows.min())):].any(axis=0)
    labels, n = ndimage.label(strip)
    spans = [np.where(labels == i)[0] for i in range(1, n + 1)]
    spans = [s for s in spans if len(s) > 0.05 * WIDTH]
    print(base, out.size, 'island centres (% of width):',
          [round(100 * (s.min() + s.max()) / 2 / WIDTH, 1) for s in spans])


if __name__ == '__main__':
    prepare(sys.argv[1], sys.argv[2])
