"""Render the Concepts 4 SD symbols as plain SVG paths, same geometry as design/build_logo.py (stencil_symbol)."""
import sys, os
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
C4 = {"4A": (22, 4, 0, 14, 5, 8, False), "4B": (22, 4, 0, 14, 5, 8, True),
      "4C": (32, 4, 0, 15, 5, 8, False), "4D": (32, 4, 0, 15, 5, 8, True)}
def cuts(g, c, t, m, ds):
    lo, hi = 32 - c/2 - m, 32 + c/2 + m
    r = [(32 - g/2, -2, g, 68)]
    if c: r.append((-2, 32 - c/2, 68, c))
    return r + [(t, t, 32 - t, lo - t), (-2, hi, 34 - g/2 - ds, 64 - t - hi), (32 + g/2 + ds, t, 32 - g/2 - ds - t, 64 - 2*t)]
def rrect(x, y, w, h, r):
    if r <= 0: return box(x, y, x + w, y + h)
    return box(x + r, y + r, x + w - r, y + h - r).buffer(r, quad_segs=32)
def path(geom):
    polys = getattr(geom, "geoms", [geom]); d = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            pts = list(ring.coords)[:-1]
            d.append("M" + "L".join(f"{x:.2f} {y:.2f}".replace(".00", "") for x, y in pts) + "Z")
    return "".join(d)
def shape(key):
    R, g, c, t, m, ds, neg = C4[key]
    e = 5 if neg else 0; s = (64 - 2*e)/64
    outer = rrect(e, e, 64*s, 64*s, R*s)
    letters = outer.difference(unary_union([box(e+x*s, e+y*s, e+(x+w)*s, e+(y+h)*s) for x, y, w, h in cuts(g, c, t, m, ds)]))
    return rrect(0, 0, 64, 64, R).difference(letters) if neg else letters
def svg(geom, col):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64"><path fill="{col}" fill-rule="evenodd" d="{path(geom)}"/></svg>'
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k in C4:
        g = shape(k)
        for suf, col in (("", "#0A58CA"), ("-dark", "#7DB3FF"), ("-black", "#000000"), ("-white", "#FFFFFF")):
            open(f"{out}/symbol-{k}{suf}.svg", "w").write(svg(g, col))
