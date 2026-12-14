"""Build design/logo.figcraft: the final Sounding Doubts logo (4B) as live FigCraft shapes, one page "logo".

  python3 design/build_logo.py

Symbol on a 64 grid, same geometry as tools/sd_symbols.py (which writes the site's static/logo.svg):
outer squircle R 20 with 55% corner smoothing; inner contour inset by the 5 ring with R 15, also 55% smoothing
(the offset of the outer); the S and D counters are cut from the inner contour and that is subtracted from the outer.
Writes design/logo.figcraft and the preview design/logo.png. Earlier rounds: design/archive/.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = "/Applications/FigCraft.app/Contents/MacOS/figcraft-cli"
BRAND, INK, BG, BG_D = "#FF4D00", "#111111", "#FFFFFF", "#111111"
WORD = "SOUNDING DOUBTS"
R, RING, SMOOTH = 20, 5, 0.55
GAP, T, M, DS = 4, 14, 5, 8  # S|D gap, outer stroke, S mid half-bar, inner stroke
_p = subprocess.Popen([CLI, "mcp", "--headless", "--automation-read-root", ROOT, "--automation-write-root", ROOT],
                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)


def ex(command, params=None):
    _p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
        "name": "run_command", "arguments": {"command": command, "params": params or {}}}}) + "\n")
    _p.stdin.flush()
    r = json.loads(_p.stdout.readline())["result"]
    if r.get("isError"):
        raise RuntimeError(f"{command}: {r['content'][0]['text']}")
    return json.loads(r["content"][0]["text"])


def frame(parent, name, layout=None, fill=None, gap=0, pad=0, radius=0, w=None, h=None, align="center"):
    props = {"fill": fill or "none", "cornerRadius": radius}
    if layout:
        props.update(layout=layout, gap=gap, padding=pad, crossAlign=align, sizingH="hug", sizingV="hug")
    p = {"name": name, "props": props, "select": False, "x": 0, "y": 0}
    if parent:
        p["parent"] = parent
    if w:
        p.update(width=w, height=h)
    return ex("frame.create", p)["id"]


def counters():
    # rectangles (x, y, w, h) on the 64 grid: S|D gap, S upper and lower counters, D counter
    lo, hi = 32 - M, 32 + M
    return [(32 - GAP / 2, -2, GAP, 68), (T, T, 32 - T, lo - T), (-2, hi, 34 - GAP / 2 - DS, 64 - T - hi),
            (32 + GAP / 2 + DS, T, 32 - GAP / 2 - DS - T, 64 - 2 * T)]


def symbol(parent, size, col, name="Symbol"):
    f = frame(parent, name, w=size, h=size)
    k, s = size / 64, (64 - 2 * RING) / 64 * size / 64

    def rect(x, y, w, h, r=0, sm=0):
        return ex("node.create", {"type": "rectangle", "parent": f, "x": x, "y": y, "width": w, "height": h,
                                  "select": False, "props": {"fill": col, "cornerRadius": r, "cornerSmoothing": sm}})["id"]

    outer = rect(0, 0, size, size, R * k, SMOOTH)  # first: subtract keeps the bottom-most shape as the base
    inner = rect(RING * k, RING * k, size - 2 * RING * k, size - 2 * RING * k, (R - RING) * k, SMOOTH)
    holes = [rect(RING * k + x * s, RING * k + y * s, w * s, h * s) for x, y, w, h in counters()]
    letters = ex("bool.subtract", {"ids": [inner] + holes})["id"]
    ex("node.set", {"id": letters, "name": "Letters"})
    ex("node.set", {"id": ex("bool.subtract", {"ids": [outer, letters]})["id"], "name": "4B"})
    return f


def wordmark(parent, size, col):
    return ex("text.create", {"text": WORD, "x": 0, "y": 0, "parent": parent, "name": "Wordmark", "select": False,
                              "props": {"fontFamily": "Inter", "fontStyle": "Semi Bold", "fontSize": size,
                                        "letterSpacing": "8%", "fill": col}})["id"]


def label(parent, txt):
    ex("text.create", {"text": txt, "x": 0, "y": 0, "parent": parent, "select": False,
                       "props": {"fontFamily": "Inter", "fontStyle": "Regular", "fontSize": 14, "fill": "#666666"}})


def main():
    ex("file.new", {"name": "Sounding Doubts Logo"})
    ex("page.rename", {"id": ex("page.list")[0]["id"], "name": "logo"})
    sheet = frame(None, "logo", "vertical", "#E9E9E9", gap=32, pad=48, align="min")
    row = frame(sheet, "Symbol", "horizontal", gap=32, align="min")
    t = frame(row, "Symbol / 256", "vertical", BG, gap=24, pad=40, radius=8, align="min")
    symbol(t, 256, BRAND)
    small = frame(t, "Small sizes", "horizontal", gap=16, align="max")
    for px in (64, 32, 16):
        symbol(small, px, BRAND, name=f"{px}px")
    label(t, f"R {R} / inner R {R - RING} at {RING} inset, {round(SMOOTH * 100)}% corner smoothing, 64 grid")
    lock = frame(row, "Lockups", "vertical", gap=32, align="min")
    for name, bg, ink in (("Light", BG, INK), ("Dark", BG_D, "#EEEEEE")):
        t = frame(lock, f"Horizontal / {name}", "horizontal", bg, pad=32, radius=8)
        logo = frame(t, "Logo", "horizontal", gap=16)
        symbol(logo, 64, BRAND)
        wordmark(logo, 28, ink)
        t = frame(lock, f"Stacked / {name}", "horizontal", bg, pad=32, radius=8)
        logo = frame(t, "Logo", "vertical", gap=12)
        symbol(logo, 96, BRAND)
        wordmark(logo, 22, ink)
    ex("file.export", {"ids": [sheet], "format": "png", "scale": 1, "path": os.path.join(ROOT, "design/logo.png")})
    ex("file.saveAs", {"path": os.path.join(ROOT, "design/logo.figcraft")})


if __name__ == "__main__":
    main()
