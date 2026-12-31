#!/usr/bin/env python3
"""Render the wallpapers: a contour map of generated mountains with one trail to the summit.

Needs numpy, scipy and Pillow. Usage: wallpaper.py [OUTPUT_DIR]
The trail is the cheapest walking route over the terrain, so it follows valleys and ridges.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

HERE = Path(__file__).resolve().parent
UI = json.loads((HERE / "palette.json").read_text())["ui"]

# name: width, height, seed, start and summit (fractions of width/height), quiet zone from the top
SPECS = {
    "desktop-3840x2160": (3840, 2160, 11, (0.05, 0.93), (0.73, 0.33), 0.0),
    "phone-home-1440x3200": (1440, 3200, 11, (0.10, 0.97), (0.70, 0.50), 0.34),
    "phone-lock-1440x3200": (1440, 3200, 11, (0.06, 0.95), (0.66, 0.42), 0.30),
}


def rgb(value: str) -> np.ndarray:
    return np.array([int(value[i : i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)


def terrain(w: int, h: int, seed: int, summit: tuple[float, float]) -> np.ndarray:
    """Fractal noise plus a broad massif around the summit, on a 1/8 grid."""
    rng = np.random.default_rng(seed)
    gw, gh = w // 8, h // 8
    scale = min(gw, gh)
    field = np.zeros((gh, gw), dtype=np.float32)
    for octave in range(5):
        sigma = scale / (5 * 1.9**octave)
        layer = gaussian_filter(rng.standard_normal((gh, gw)).astype(np.float32), sigma, mode="reflect")
        field += layer / layer.std() * 0.46**octave
    y, x = np.mgrid[0:gh, 0:gw].astype(np.float32)
    d2 = ((x - summit[0] * gw) ** 2 + (y - summit[1] * gh) ** 2) / (0.42 * scale) ** 2
    return field + 3.2 * np.exp(-d2) + 1.2 * np.exp(-d2 * 9)


def trail(height: np.ndarray, start: tuple[float, float], summit: tuple[float, float]) -> np.ndarray:
    """Cheapest route (distance plus steepness) between two points, as pixel fractions."""
    small = height[::2, ::2]
    gh, gw = small.shape
    index = np.arange(gh * gw).reshape(gh, gw)
    rows, cols, costs = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
        ys, xs = slice(0, gh - dy), slice(max(0, -dx), gw - max(0, dx))
        yt, xt = slice(dy, gh), slice(max(0, dx), gw + min(0, dx))
        dist = float(np.hypot(dy, dx))
        climb = np.abs(small[ys, xs] - small[yt, xt]) / dist
        cost = dist * (1 + (climb * 34) ** 2)
        rows.append(index[ys, xs].ravel())
        cols.append(index[yt, xt].ravel())
        costs.append(cost.ravel())
    graph = coo_matrix((np.concatenate(costs), (np.concatenate(rows), np.concatenate(cols))), shape=(gh * gw,) * 2)
    a = index[int(start[1] * gh), int(start[0] * gw)]
    # finish on the highest point near the requested summit
    sy, sx = int(summit[1] * gh), int(summit[0] * gw)
    r = min(gh, gw) // 8
    window = small[sy - r : sy + r, sx - r : sx + r]
    oy, ox = np.unravel_index(window.argmax(), window.shape)
    b = index[sy - r + oy, sx - r + ox]
    _, prev = dijkstra(graph.tocsr(), directed=False, indices=a, return_predecessors=True)
    path = [b]
    while path[-1] != a:
        path.append(prev[path[-1]])
    points = np.array([((p % gw + 0.5) / gw, (p // gw + 0.5) / gh) for p in reversed(path)])
    smooth = gaussian_filter(points, (3, 0), mode="nearest")
    smooth[0], smooth[-1] = points[0], points[-1]
    return smooth


def render(w: int, h: int, seed: int, start, summit, quiet: float) -> Image.Image:
    coarse = terrain(w, h, seed, summit)
    height = zoom(coarse, (h / coarse.shape[0], w / coarse.shape[1]), order=3)
    gy, gx = np.gradient(height)
    slope = np.hypot(gx, gy) + 1e-6
    unit = min(w, h) / (2160 if w > h else 1440)
    canvas = np.empty((h, w, 3), dtype=np.float32)
    canvas[:] = rgb(UI["base"])

    fade = np.ones((h, 1), dtype=np.float32)
    if quiet:
        y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        fade = np.clip((y - quiet * 0.55) / (quiet * 0.75), 0, 1) ** 1.5 * 0.9 + 0.1

    step = 0.24
    lifted = np.clip((height - height.min()) / (height.max() - height.min()), 0, 1)
    fern = rgb(UI["primary"])
    for spacing, width, strength in ((step, 1.5, 0.13), (step * 5, 2.4, 0.26)):
        distance = np.abs((height / spacing + 0.5) % 1 - 0.5) * spacing / slope
        line = np.clip(width * unit / 2 + 0.5 - distance, 0, 1)
        flat = np.clip(slope * 900 * unit, 0, 1)  # no blots where the ground is level
        alpha = line * flat * fade * strength * (0.55 + 0.9 * lifted)
        canvas += (fern - canvas) * alpha[..., None]
    image = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))

    points = [(x * w, y * h) for x, y in trail(coarse, start, summit)]
    lengths = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(points), axis=0).T))])
    stops = [np.interp(np.linspace(0, lengths[-1], 6), lengths, np.array(points)[:, i]) for i in (0, 1)]

    ss = 2
    mask = Image.new("L", (w * ss, h * ss))
    draw = ImageDraw.Draw(mask)
    draw.line([(x * ss, y * ss) for x, y in points], fill=255, width=round(5 * unit * ss), joint="curve")
    hole = Image.new("L", mask.size)
    cut = ImageDraw.Draw(hole)
    for i, (x, y) in enumerate(zip(*stops)):
        r = (17 if i == 5 else 11) * unit * ss
        box = [x * ss - r, y * ss - r, x * ss + r, y * ss + r]
        draw.ellipse(box, fill=255)
        if i < 5:
            inner = r - 5 * unit * ss
            cut.ellipse([x * ss - inner, y * ss - inner, x * ss + inner, y * ss + inner], fill=255)
    mask, hole = (m.resize((w, h), Image.Resampling.LANCZOS) for m in (mask, hole))
    halo = mask.filter(ImageFilter.GaussianBlur(16 * unit)).point(lambda v: int(v * 0.42))
    image.paste(UI["primary"], mask=halo)
    image.paste(UI["primary"], mask=ImageChops.subtract(mask, hole))
    image.paste(UI["base"], mask=hole)
    return image


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "wallpapers"
    out.mkdir(parents=True, exist_ok=True)
    for name, spec in SPECS.items():
        image = render(*spec).quantize(128, dither=Image.Dither.NONE)
        image.save(out / f"{name}.png", optimize=True)
        print(out / f"{name}.png")


if __name__ == "__main__":
    main()
