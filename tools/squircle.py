"""Figma-style smoothed rounded rectangle (corner smoothing), as a shapely Polygon."""
import math
from shapely.geometry import Polygon
def _corner_params(R, s, budget):
    p = (1 + s) * R
    if p > budget:
        s = max(0.0, min(s, budget / R - 1)); p = min(p, budget)
    arc = 90 * (1 - s)
    arc_len = math.sin(math.radians(arc / 2)) * R * math.sqrt(2)
    alpha = (90 - arc) / 2
    p34 = R * math.tan(math.radians(alpha / 2))
    beta = 45 * s
    c = p34 * math.cos(math.radians(beta)); d = c * math.tan(math.radians(beta))
    b = (p - arc_len - c - d) / 3; a = 2 * b
    return a, b, c, d, p, arc_len, s
def _bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(1, n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out
def smooth_rect(x, y, w, h, R, s, n=24):
    """Top-right corner built in local coords (x right, y down), then rotated for the other corners."""
    a, b, c, d, p, L, s = _corner_params(R, s, min(w, h) / 2)
    # corner path relative to start point (w-p, 0) going clockwise to (w, p)
    pts = [(0, 0)]
    pts += _bez((0, 0), (a, 0), (a + b, 0), (a + b + c, d), n)
    sx, sy = a + b + c, d
    # circular arc of radius R from (sx,sy) to (sx+L, sy+L), centre is perpendicular
    # centre: the arc is symmetric about the corner diagonal
    ex, ey = sx + L, sy + L
    mx, my = (sx + ex) / 2, (sy + ey) / 2
    half = math.dist((sx, sy), (ex, ey)) / 2
    dist = math.sqrt(max(R * R - half * half, 0))
    cx, cy = mx - dist / math.sqrt(2), my + dist / math.sqrt(2)
    a0 = math.atan2(sy - cy, sx - cx); a1 = math.atan2(ey - cy, ex - cx)
    for i in range(1, n + 1):
        t = a0 + (a1 - a0) * i / n
        pts.append((cx + R * math.cos(t), cy + R * math.sin(t)))
    pts += _bez((ex, ey), (ex + d, ey + c), (ex + d, ey + b + c), (ex + d, ey + a + b + c), n)
    corner = [(px - 0, py) for px, py in pts]  # ends at (p, p) relative: x offset p, y offset p
    outline = []
    W, H = w, h
    # top-right: origin (W-p, 0), x->x, y->y
    outline += [(W - p + u, v) for u, v in corner]
    # bottom-right: origin (W, H-p), local x->down, y->left  => (W - v, H - p + u)
    outline += [(W - v, H - p + u) for u, v in corner]
    # bottom-left: origin (p, H) => (p - u, H - v)
    outline += [(p - u, H - v) for u, v in corner]
    # top-left: origin (0, H-p) => (v, H - p - u)
    outline += [(v, p - u) for u, v in corner]
    return Polygon([(x + px, y + py) for px, py in outline]).buffer(0)
