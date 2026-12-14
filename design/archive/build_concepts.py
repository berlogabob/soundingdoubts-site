"""Build the Sounding Doubts logo document in FigCraft (headless) and export every variant.

  python3 design/archive/build_concepts.py

Writes design/archive/soundingdoubts-logo.figcraft, design/archive/logo-*.png and design/archive/exports/ (it never
touches static/: the live logo comes from tools/sd_symbols.py and design/build_logo.py).

Symbol: SD monogram on a 64 grid, one stroke weight. Round 1: the D is reshaped into a question mark that is also a
magnifying glass, with the S inside its lens. Page "Concepts" holds three takes (design/archive/logo-concepts.png).
Page "Concepts 2" holds four rounded-monospace SD-in-a-circle takes (design/archive/logo-concepts-2.png).
Page "Concepts 3" holds four square-stencil SD-in-a-circle takes (design/archive/logo-concepts-3.png).
Page "Concepts 4" holds the same square SD without the stencil cross, squircle and circle, positive and negative
(design/archive/logo-concepts-4.png).
CHOSEN picks the one used for every variant.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLI = "/Applications/FigCraft.app/Contents/MacOS/figcraft-cli"
INK, BG, ACCENT = "#111111", "#FFFFFF", "#0A58CA"
INK_D, BG_D, ACCENT_D = "#EEEEEE", "#111111", "#7DB3FF"
WORD = "SOUNDING DOUBTS"

_p = subprocess.Popen([CLI, "mcp", "--headless", "--automation-read-root", ROOT, "--automation-write-root", ROOT],
                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)


def _req(method, params):
    _p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}) + "\n")
    _p.stdin.flush()
    return json.loads(_p.stdout.readline())


def ex(command, params=None):
    r = _req("tools/call", {"name": "run_command", "arguments": {"command": command, "params": params or {}}})["result"]
    text = r["content"][0]["text"]
    if r.get("isError"):
        raise RuntimeError(f"{command}: {text}")
    return json.loads(text)


def frame(parent, name, layout=None, fill=None, gap=0, pad=0, radius=0, w=None, h=None):
    props = {"fill": fill or "none", "cornerRadius": radius}
    if layout:
        props.update(layout=layout, gap=gap, padding=pad, crossAlign="center", sizingH="hug", sizingV="hug")
    p = {"name": name, "props": props, "select": False, "x": 0, "y": 0}
    if parent:
        p["parent"] = parent
    if w:
        p.update(width=w, height=h)
    return ex("frame.create", p)["id"]


# Each concept: open strokes (64-grid path data), the dot centre, the S centre.
CONCEPTS = {
    "A": ("Lens: round lens opens into a diagonal handle",
          ["M 13.27 38.73 A 18 18 0 1 1 38.73 38.73 L 47 47"], (54.5, 54.5), (26, 26)),
    "B": ("D-lens: the D's bowl opens into a diagonal handle",
          ["M 27 43 L 11 43 L 11 9 L 27 9 A 17 17 0 0 1 39.02 38.02 L 47 46"], (54, 53), (26, 26)),
    "C": ("Upright: D-bowl hook, vertical handle as the stem",
          ["M 12 22 L 12 8 L 30 8 A 16 16 0 0 1 30 40 L 30 46"], (30, 56), (28, 24)),
}
# Round 2: rounded monospace S and D (equal cells, one stroke) set in a circle.
# key: (desc, mode, stroke, letter top, letter height, cell width, gap)
# mode cut = letters punched out of a disc, clip = letters cut by the disc edge, ring = letters inside a thin ring
CONCEPTS2 = {
    "2A": ("Cut-out: white letters punched from a solid disc", "cut", 6, 18, 28, 15, 9),
    "2B": ("Clipped: letters fill the circle, their outer edges follow its curve", "clip", 6, 8, 48, 24, 9),
    "2C": ("Ring: thin outline circle, letters inside", "ring", 4.5, 20, 24, 13, 8),
    "2D": ("Heavy clipped: bold letters cut by the circle", "clip", 10, 6, 52, 22, 14),
}
# Round 3: square stencil S and D, outer contour rounded into a circle. Square inside, circle outside.
# Letters = outer shape minus rectangles (counters, the S|D gap, the horizontal cut), so every inner edge and corner
# is square and every outer edge follows the circle. The gap and the cut cross at the centre (criss-cross).
# key: (desc, outer corner radius (32 = circle), gap, cut, outer stroke, S mid half-bar, inner stroke, negative)
CONCEPTS3 = {
    "3A": ("Cross: gap and cut cross the circle, four stencil pieces", 32, 4, 4, 15, 6, 8, False),
    "3B": ("Heavy: thin cuts, bold strokes, small counters", 32, 3, 3, 17, 7, 10, False),
    "3C": ("Squircle: near-circle outer, strokes even out at the corners", 22, 4, 4, 14, 6, 8, False),
    "3D": ("Negative: letters cut from a blue disc, blue on white", 32, 4, 4, 15, 6, 8, True),
}
# Round 4: round 3 without the horizontal stencil cut (cut = 0); only the S|D gap remains. Same tuple as CONCEPTS3.
CONCEPTS4 = {
    "4A": ("Squircle positive: blue letters, no stencil cut", 22, 4, 0, 14, 5, 8, False),
    "4B": ("Squircle negative: letters cut from a blue squircle", 22, 4, 0, 14, 5, 8, True),
    "4C": ("Circle positive: blue letters, no stencil cut", 32, 4, 0, 15, 5, 8, False),
    "4D": ("Circle negative: letters cut from a blue disc", 32, 4, 0, 15, 5, 8, True),
}
CHOSEN = "4A"  # any key of CONCEPTS (round 1), CONCEPTS2, CONCEPTS3 or CONCEPTS4


def s_path(cx, cy, r=4.5):
    # two stacked arcs; ends sit 30 degrees off the vertical axis
    dx, dy = r * 0.866, r * 1.5
    return f"M {cx + dx:g} {cy - dy:g} A {r} {r} 0 1 0 {cx:g} {cy:g} A {r} {r} 0 1 1 {cx - dx:g} {cy + dy:g}"


def mono_paths(top, h, w, gap, r=None):
    # S and D centrelines in two equal cells centred on the 64 grid; r = corner radius
    r = r or w / 2
    x0 = 32 - (2 * w + gap) / 2
    y0, y1, ym = top, top + h, top + h / 2
    a, b = x0, x0 + w  # S cell
    S = (f"M {b} {y0 + r} A {r} {r} 0 0 0 {b - r} {y0} L {a + r} {y0} A {r} {r} 0 0 0 {a} {y0 + r} "
         f"L {a} {ym - r} A {r} {r} 0 0 0 {a + r} {ym} L {b - r} {ym} A {r} {r} 0 0 1 {b} {ym + r} "
         f"L {b} {y1 - r} A {r} {r} 0 0 1 {b - r} {y1} L {a + r} {y1} A {r} {r} 0 0 1 {a} {y1 - r}")
    a, b = x0 + w + gap, x0 + 2 * w + gap  # D cell
    D = (f"M {a} {y0} L {b - r} {y0} A {r} {r} 0 0 1 {b} {y0 + r} L {b} {y1 - r} "
         f"A {r} {r} 0 0 1 {b - r} {y1} L {a} {y1} Z")
    return S, D


def mono_symbol(f, k, col, spec):
    _, mode, sw, top, h, w, gap = spec
    # S corners can't exceed a quarter of the height; D keeps a full round bowl
    r_s = min(w / 2, (h / 2) / 2)
    S, _ = mono_paths(top, h, w, gap, r_s)
    _, D = mono_paths(top, h, w, gap)
    disc = None
    if mode in ("cut", "clip"):
        disc = ex("node.create", {"type": "ellipse", "parent": f, "name": "Disc", "x": 0, "y": 0, "width": 64 * k,
                                  "height": 64 * k, "props": {"fill": col}, "select": False})["id"]
    if mode == "ring":
        ring = ex("node.create", {"type": "ellipse", "parent": f, "name": "Ring", "x": 1.5 * k, "y": 1.5 * k,
                                  "width": 61 * k, "height": 61 * k, "select": False,
                                  "props": {"fill": "none", "stroke": col, "strokeWeight": 3 * k}})["id"]
        ex("vector.outlineStroke", {"ids": [ring]})
    stroke = {"fill": "none", "stroke": col, "strokeWeight": sw * k, "strokeCap": "round", "strokeJoin": "round"}
    letters = []
    for nm, d in (("S", S), ("D", D)):
        v = ex("vector.create", {"path": scale_path(d, k), "parent": f, "name": nm, "select": False, "props": stroke})["id"]
        letters += ex("vector.outlineStroke", {"ids": [v]})["ids"]
    if mode == "cut":
        ex("bool.subtract", {"ids": [disc] + letters})
    elif mode == "clip":
        ex("bool.intersect", {"ids": [disc, ex("bool.union", {"ids": letters})["id"]]})
    return f


def stencil_cuts(g, c, t, m, ds):
    # rectangles (x, y, w, h) on the 64 grid that carve the S and D out of the outer shape
    lo, hi = 32 - c / 2 - m, 32 + c / 2 + m  # S mid bar: two half-bars of m with the cut between them
    return [(32 - g / 2, -2, g, 68),  # gap between S and D: the vertical stencil cut
            *([(-2, 32 - c / 2, 68, c)] if c else []),  # horizontal stencil cut through both letters
            (t, t, 32 - t, lo - t),  # S upper counter, open right
            (-2, hi, 34 - g / 2 - ds, 64 - t - hi),  # S lower counter, open left
            (32 + g / 2 + ds, t, 32 - g / 2 - ds - t, 64 - 2 * t)]  # D counter


def stencil_symbol(f, k, col, spec):
    _, R, g, c, t, m, ds, neg = spec
    e = 5 if neg else 0  # negative: letters inset in a full disc, which keeps a ring around them
    s, o = (64 - 2 * e) / 64 * k, e * k

    def rect(x, y, w, h, r=0):
        return ex("node.create", {"type": "rectangle", "parent": f, "x": o + x * s, "y": o + y * s, "width": w * s,
                                  "height": h * s, "props": {"fill": col, "cornerRadius": r * s}, "select": False})["id"]

    # created first: subtract keeps the bottom-most shape as the base
    # negative base follows the outer shape: R = 32 is a disc, smaller R a squircle
    disc = neg and ex("node.create", {"type": "rectangle", "parent": f, "x": 0, "y": 0, "width": 64 * k,
                                      "height": 64 * k, "props": {"fill": col, "cornerRadius": R * k},
                                      "select": False})["id"]
    outer = rect(0, 0, 64, 64, R)
    letters = ex("bool.subtract", {"ids": [outer] + [rect(*r) for r in stencil_cuts(g, c, t, m, ds)]})["id"]
    if neg:
        ex("bool.subtract", {"ids": [disc, letters]})
    return f


def symbol(parent, size, col, concept=None, name="Symbol"):
    k = size / 64
    concept = concept or CHOSEN
    if concept in CONCEPTS3 or concept in CONCEPTS4:
        return stencil_symbol(frame(parent, name, w=size, h=size), k, col, {**CONCEPTS3, **CONCEPTS4}[concept])
    if concept in CONCEPTS2:
        return mono_symbol(frame(parent, name, w=size, h=size), k, col, CONCEPTS2[concept])
    _, strokes, (dx, dy), (sx, sy) = CONCEPTS[concept]
    f = frame(parent, name, w=size, h=size)
    stroke = {"fill": "none", "stroke": col, "strokeWeight": 6 * k, "strokeCap": "round", "strokeJoin": "round"}
    for i, d in enumerate(strokes + [s_path(sx, sy)]):
        v = ex("vector.create", {"path": scale_path(d, k), "parent": f, "name": "S" if i == len(strokes) else "D",
                                 "select": False, "props": stroke})["id"]
        ex("vector.outlineStroke", {"ids": [v]})
    ex("node.create", {"type": "ellipse", "parent": f, "name": "Dot", "x": (dx - 3.75) * k, "y": (dy - 3.75) * k,
                       "width": 7.5 * k, "height": 7.5 * k, "props": {"fill": col}, "select": False})
    return f


def scale_path(d, k):
    # arc flags (large/sweep) and rotation must not be scaled
    out, toks, i = [], d.split(), 0
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            out.append(t)
            if t == "A":  # rx ry rot large sweep x y
                rx, ry, rot, la, sw, x, y = toks[i + 1:i + 8]
                out += [f"{float(rx) * k:g}", f"{float(ry) * k:g}", rot, la, sw, f"{float(x) * k:g}", f"{float(y) * k:g}"]
                i += 8
                continue
        else:
            out.append(f"{float(t) * k:g}")
        i += 1
    return " ".join(out)


def wordmark(parent, size, col):
    return ex("text.create", {"text": WORD, "x": 0, "y": 0, "parent": parent, "name": "Wordmark", "select": False,
                              "props": {"fontFamily": "Inter", "fontStyle": "Semi Bold", "fontSize": size,
                                        "letterSpacing": "8%", "fill": col}})["id"]


def tile(row, name, bg):
    return frame(row, name, "horizontal", bg, pad=32, radius=8)


EXPORTS = []  # (node id, path relative to ROOT)


def variants(row, label, suffix, bg, ink, wave):
    t = tile(row, f"Horizontal / {label}", bg)
    logo = frame(t, "Logo", "horizontal", gap=16)
    symbol(logo, 64, wave)
    wordmark(logo, 28, ink)
    EXPORTS.append((logo, f"design/archive/exports/logo/logo-horizontal{suffix}.svg"))
    t = tile(row, f"Stacked / {label}", bg)
    logo = frame(t, "Logo", "vertical", gap=12)
    symbol(logo, 96, wave)
    wordmark(logo, 22, ink)
    EXPORTS.append((logo, f"design/archive/exports/logo/logo-stacked{suffix}.svg"))
    t = tile(row, f"Symbol / {label}", bg)
    EXPORTS.append((symbol(t, 96, wave), f"design/archive/exports/logo/symbol{suffix}.svg"))
    t = tile(row, f"Wordmark / {label}", bg)
    EXPORTS.append((wordmark(t, 28, ink), f"design/archive/exports/logo/wordmark{suffix}.svg"))


def concepts(page="Concepts", table=CONCEPTS, out="design/archive/logo-concepts.png"):
    ex("page.select", {"id": ex("page.add", {"name": page})["id"]})
    sheet = frame(None, page, "horizontal", "#E9E9E9", gap=32, pad=48)
    for key, (desc, *_) in table.items():
        t = frame(sheet, f"Concept {key}", "vertical", BG, gap=24, pad=40, radius=8)
        ex("node.set", {"id": t, "crossAlign": "min"})
        symbol(t, 256, ACCENT, key)
        small = frame(t, "Small sizes", "horizontal", gap=16)
        ex("node.set", {"id": small, "crossAlign": "max"})
        for px in (64, 32, 16):
            symbol(small, px, ACCENT, key, name=f"{px}px")
        for txt, size, style in ((key[-1], 40, "Bold"), (desc, 14, "Regular")):
            ex("text.create", {"text": txt, "x": 0, "y": 0, "parent": t, "select": False,
                               "props": {"fontFamily": "Inter", "fontStyle": style, "fontSize": size, "fill": INK}})
    ex("file.export", {"ids": [sheet], "format": "png", "scale": 1, "path": os.path.join(ROOT, out)})
    ex("page.select", {"index": 0})


def main():
    ex("file.new", {"name": "Sounding Doubts Logo"})
    page = ex("page.list")
    page_id = page[0]["id"]
    ex("page.rename", {"id": page_id, "name": "Logo"})
    concepts()
    concepts("Concepts 2", CONCEPTS2, "design/archive/logo-concepts-2.png")
    concepts("Concepts 3", CONCEPTS3, "design/archive/logo-concepts-3.png")
    concepts("Concepts 4", CONCEPTS4, "design/archive/logo-concepts-4.png")
    sheet = frame(None, "Overview", "vertical", "#E9E9E9", gap=32, pad=48)
    ex("node.set", {"id": sheet, "crossAlign": "min"})
    for label, suffix, bg, ink, wave in (("Light", "", BG, INK, ACCENT), ("Dark", "-dark", BG_D, INK_D, ACCENT_D),
                                         ("Black", "-black", BG, "#000000", "#000000"),
                                         ("White", "-white", BG_D, "#FFFFFF", "#FFFFFF")):
        variants(frame(sheet, f"Row / {label}", "horizontal", gap=32), label, suffix, bg, ink, wave)
    row = frame(sheet, "Row / Favicon", "horizontal", gap=32)
    fav = frame(row, "Favicon", "horizontal", ACCENT, pad=6, radius=14)
    symbol(fav, 52, BG)
    EXPORTS.append((fav, "design/archive/exports/favicon.svg"))
    touch = frame(row, "Apple touch icon", "horizontal", ACCENT, pad=24)
    symbol(touch, 132, BG)
    os.makedirs(os.path.join(ROOT, "design/archive/exports/logo"), exist_ok=True)
    for node, rel in EXPORTS:
        ex("file.exportSvg", {"ids": [node], "path": os.path.join(ROOT, rel), "svgOutlineText": True})
    ex("file.export", {"ids": [fav], "format": "png", "size": {"by": "width", "value": 32},
                       "path": os.path.join(ROOT, "design/archive/exports/favicon-32.png")})
    ex("file.export", {"ids": [touch], "format": "png", "scale": 1, "path": os.path.join(ROOT, "design/archive/exports/apple-touch-icon.png")})
    ex("file.export", {"ids": [sheet], "format": "png", "scale": 1, "path": os.path.join(ROOT, "design/archive/logo-overview.png")})
    ex("file.saveAs", {"path": os.path.join(ROOT, "design/archive/soundingdoubts-logo.figcraft")})
    for _, rel in EXPORTS:
        with open(os.path.join(ROOT, rel)) as f:
            assert "<text" not in f.read(), f"{rel} still has live text"
    print("\n".join(rel for _, rel in EXPORTS))


if __name__ == "__main__":
    main()
