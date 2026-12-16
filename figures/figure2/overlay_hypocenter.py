#!/usr/bin/env python3
"""Draw a yellow hypocenter star over the blue sphere in each 3D view."""

from pathlib import Path
from math import cos, radians, sin

from PIL import Image, ImageDraw


def star_points(cx: float, cy: float, outer_radius: float, inner_radius: float):
    points = []
    for i in range(10):
        angle = -90 + i * 36
        radius = outer_radius if i % 2 == 0 else inner_radius
        points.append((cx + radius * cos(radians(angle)), cy + radius * sin(radians(angle))))
    return points


markers = {
    "normal.png": (1358, 435),
    "normal-flip.png": (637, 438),
}

for filename, (cx, cy) in markers.items():
    path = Path("output") / filename
    with Image.open(path) as source:
        image = source.convert("RGB")
    draw = ImageDraw.Draw(image)
    #draw.polygon(star_points(cx, cy, 34, 15), fill="#FFD400", outline="#111111", width=3)
    draw.polygon(star_points(cx, cy, 42, 19), fill="#FFD400", outline="#111111", width=3)
    image.save(path)
