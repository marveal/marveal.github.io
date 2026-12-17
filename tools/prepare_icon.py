"""Prepare a transparent illustration for the website's icon grid.

Usage:  python tools/prepare_icon.py "Image/<raw file>.png" img/icons/<name>.png

Steps: remove faint background-removal noise and stray specks, make the
illustration fully opaque inside, clean coloured halos on the edges, trim the
transparent margin, and centre it on a square transparent canvas so every icon
has the same visual weight (equal drawing area, wide or tall) and stands on the
same baseline, regardless of how much empty margin the original had.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

CANVAS = 256      # output size in px (shown at ~104 CSS px, so sharp on high-density screens)
VISUAL = 0.84     # target sqrt(width*height) of the drawing, as a share of the canvas: equal visual weight
MAX_SIDE = 0.97   # no side may exceed this share of the canvas
BASE = 8          # px of transparent space under the drawing, so all icons stand on the same baseline


def prepare(src, dst):
    im = Image.open(src).convert('RGBA')
    px = np.asarray(im).astype(np.float32)
    rgb, a = px[..., :3], px[..., 3]

    a[a < 16] = 0                                   # faint noise left by background removal
    labels, n = ndimage.label(a > 0)                # drop stray specks far from the drawing
    if n > 1:
        sizes = ndimage.sum(a > 0, labels, range(1, n + 1))
        keep = np.isin(labels, 1 + np.where(sizes >= 0.002 * sizes.max())[0])
        a[~keep] = 0
    a[a >= 200] = 255                               # solid interior

    # Edge pixels take the colour of the nearest solid pixel (removes coloured halos)
    _, (iy, ix) = ndimage.distance_transform_edt(a < 255, return_indices=True)
    edge = (a > 0) & (a < 255)
    rgb[edge] = rgb[iy[edge], ix[edge]]

    out = Image.fromarray(np.dstack([rgb, a]).clip(0, 255).astype(np.uint8), 'RGBA')
    ys, xs = np.where(a >= 40)
    out = out.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

    w, h = out.size
    scale = min(VISUAL * CANVAS / (w * h) ** 0.5, MAX_SIDE * CANVAS / max(w, h))
    size = (max(1, round(out.size[0] * scale)), max(1, round(out.size[1] * scale)))
    out = out.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.paste(out, ((CANVAS - size[0]) // 2, CANVAS - BASE - size[1]), out)
    canvas.save(dst, optimize=True)
    print(f'{dst}: drawing {size[0]}x{size[1]} on {CANVAS}x{CANVAS}')


if __name__ == '__main__':
    prepare(sys.argv[1], sys.argv[2])
