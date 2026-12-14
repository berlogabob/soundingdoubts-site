"""SD symbol 4B as a plain SVG path (writes static/logo.svg). Outer shape: Figma-style smoothed squircle (corner smoothing).
Inner contours are true offsets of the outer shape (shapely buffer), so the ring keeps one thickness all round."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import box
from shapely.ops import unary_union
from squircle import smooth_rect
# R, gap, cut, t, m, ds, negative, smoothing
C4 = {"4A": (20, 4, 0, 14, 5, 8, False, .55), "4B": (20, 4, 0, 14, 5, 8, True, .55)}
RING = 5
def cuts(g, c, t, m, ds):
    lo, hi = 32 - c/2 - m, 32 + c/2 + m
    r = [(32 - g/2, -2, g, 68)]
    if c: r.append((-2, 32 - c/2, 68, c))
    return r + [(t, t, 32 - t, lo - t), (-2, hi, 34 - g/2 - ds, 64 - t - hi), (32 + g/2 + ds, t, 32 - g/2 - ds - t, 64 - 2*t)]
def path(geom):
    d = []
    for p in getattr(geom, "geoms", [geom]):
        for ring in [p.exterior, *p.interiors]:
            pts = list(ring.coords)[:-1]
            d.append("M" + "L".join(f"{x:.2f} {y:.2f}".replace(".00", "") for x, y in pts) + "Z")
    return "".join(d)
def shape(key):
    R, g, c, t, m, ds, neg, sm = C4[key]
    outer = smooth_rect(0, 0, 64, 64, R, sm)
    if not neg:
        return outer.difference(unary_union([box(x, y, x + w, y + h) for x, y, w, h in cuts(g, c, t, m, ds)]))
    inner = outer.buffer(-RING, quad_segs=32)           # true offset of the outer contour
    e = RING; s = (64 - 2 * e) / 64                      # letter grid scaled into the inner area
    holes = unary_union([box(e + x*s, e + y*s, e + (x + w)*s, e + (y + h)*s) for x, y, w, h in cuts(g, c, t, m, ds)])
    letters = inner.difference(holes)
    return outer.difference(letters)
def svg(geom, col):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64"><path fill="{col}" fill-rule="evenodd" d="{path(geom)}"/></svg>'
if __name__ == "__main__":
    # the site's only logo file: 4B in red-orange #FF4D00 (design source: design/logo.figcraft)
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "logo.svg")
    open(out, "w").write(svg(shape("4B"), "#FF4D00"))
