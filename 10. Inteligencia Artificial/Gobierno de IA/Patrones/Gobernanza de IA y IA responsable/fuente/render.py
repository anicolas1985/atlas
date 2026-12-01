"""Genera un SVG estilo OSA a partir de una especificación JSON (datos -> SVG).
Uso: python3 render.py spec.json salida.svg
"""
import json, sys
from xml.sax.saxutils import escape

C = dict(bar="#00171F", navy="#003459", mid="#007EA7", light="#00A8E8",
         bg="#f8fafc", ink="#003459", muted="#64748b", white="#ffffff")
SEV = {  # relleno, borde, texto
    "critical": ("#fdecec", "#00A8E8", "#7a1010"),
    "moderate": ("#fff4e5", "#f59e0b", "#7a3e05"),
    "low": ("#ecfdf5", "#22c55e", "#14532d"),
}
FONT = 'font-family="Helvetica, Arial, sans-serif"'
out = []


def add(s):
    out.append(s)


def rect(x, y, w, h, fill, stroke=None, rx=4, dash=None, sw=1, opacity=None):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        st += f' stroke-dasharray="{dash}"'
    op = f' opacity="{opacity}"' if opacity is not None else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}{op}/>')


def text(x, y, s, size=9, color=C["ink"], weight=400, anchor="start", ls=None):
    l = f' letter-spacing="{ls}"' if ls else ""
    add(f'<text x="{x}" y="{y}" {FONT} font-size="{size}" font-weight="{weight}" '
        f'fill="{color}" text-anchor="{anchor}"{l}>{escape(s)}</text>')


def chip(x, y, label, w=44):
    """Chip de control enlazado a su página en OSA."""
    slug = label.lower()
    add(f'<a href="https://www.opensecurityarchitecture.org/controls/{slug}/" target="_blank">')
    rect(x, y, w, 14, "#dbeef5", C["mid"], rx=7, sw=0.5)
    text(x + w / 2, y + 10, label, size=7.5, color=C["mid"], weight=600, anchor="middle")
    add("</a>")


def chip_row(x, y, labels, gap=4, w=44):
    cx = x
    for lb in labels:
        chip(cx, y, lb, w)
        cx += w + gap
    return cx


def column_header(x, y, w, title):
    rect(x, y, w, 26, C["navy"], rx=4)
    text(x + w / 2, y + 17, title, size=11, color=C["white"], weight=700, anchor="middle", ls=1)


def build(spec):
    W, H = spec["canvas"]
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    rect(0, 0, W, H, C["bg"], rx=0)

    # Barra de gobierno con chips de controles
    rect(16, 12, 928, 54, C["bar"], rx=6)
    text(480, 30, spec["title"], size=12, color=C["white"], weight=700, anchor="middle", ls=2)
    x = 0
    row = []
    for grp in spec["controls_bar"]:
        row.append(grp)
    total = sum(len(g) * 48 for g in row) + 14 * (len(row) - 1)
    cx = 480 - total / 2
    for gi, grp in enumerate(row):
        if gi:
            text(cx + 4, 52, "|", size=9, color=C["muted"])
            cx += 14
        for lb in grp:
            chip(cx, 38, lb)
            cx += 48
    # Columnas
    col = spec["columns"]
    for key in ("lifecycle", "domains", "threats"):
        c = col[key]
        rect(c["x"], c["y"], c["w"], c["h"], C["white"], C["mid"], rx=6, dash=None, sw=1)
        column_header(c["x"] + 8, c["y"] + 6, c["w"] - 16, c["title"])

    # Ciclo de vida
    lx = 28
    lw = 264
    for s in spec["stages"]:
        rect(lx, s["y"], lw, s["h"], C["white"], C["mid"], rx=5, sw=1.5)
        add(f'<circle cx="{lx + 18}" cy="{s["y"] + 18}" r="11" fill="{C["light"]}"/>')
        text(lx + 18, s["y"] + 22, str(s["n"]), size=11, color=C["white"], weight=700, anchor="middle")
        text(lx + 36, s["y"] + 20, s["title"], size=10, color=C["navy"], weight=700)
        for i, ln in enumerate(s["lines"]):
            text(lx + 36, s["y"] + 31 + i * 10, ln, size=8, color=C["muted"])
        chip_row(lx + 34, s["y"] + s["h"] - 18, s["chips"])
    # Flechas entre etapas y bucle MEJORAR
    for a, b in zip(spec["stages"], spec["stages"][1:]):
        ax = lx + lw / 2
        add(f'<line x1="{ax}" y1="{a["y"] + a["h"]}" x2="{ax}" y2="{b["y"]}" stroke="{C["navy"]}" stroke-width="1.2"/>')
    s1, s5 = spec["stages"][0], spec["stages"][-1]
    loop_x = 12
    add(f'<path d="M{lx} {s5["y"] + s5["h"] / 2} H{loop_x} V{s1["y"] + s1["h"] / 2} H{lx}" '
        f'fill="none" stroke="{C["light"]}" stroke-width="1.4" stroke-dasharray="5 3"/>')
    add(f'<text transform="translate(6,300) rotate(-90)" {FONT} font-size="7" fill="{C["light"]}" text-anchor="middle">MEJORAR</text>')

    # ISO
    iso = spec["iso"]
    rect(iso["x"], iso["y"], iso["w"], iso["h"], C["bar"], rx=4)
    text(iso["x"] + iso["w"] / 2, iso["y"] + 15, iso["lines"][0], size=8.5, color=C["white"], weight=700, anchor="middle")
    text(iso["x"] + iso["w"] / 2, iso["y"] + 28, iso["lines"][1], size=6.5, color=C["light"], anchor="middle")

    # Dominios
    for d in spec["domain_boxes"]:
        head = C["mid"] if d["title"] in ("TRANSPARENCY", "HUMAN OVERSIGHT") else C["navy"]
        rect(d["x"], d["y"], d["w"], d["h"], C["white"], C["light"], rx=4, sw=1)
        rect(d["x"], d["y"], d["w"], 20, head, None, rx=4)
        text(d["x"] + d["w"] / 2, d["y"] + 14, d["title"], size=8, color=C["white"], weight=700, anchor="middle", ls=0.5)
        for i, ln in enumerate(d["lines"]):
            text(d["x"] + d["w"] / 2, d["y"] + 31 + i * 9, ln, size=6.8, color=C["muted"], anchor="middle")
        if d.get("gap"):
            text(d["x"] + d["w"] / 2, d["y"] + d["h"] - 24, d["gap"], size=6.5, color="#b45309", anchor="middle")
        if d["chips"]:
            tot = len(d["chips"]) * 48 - 4
            chip_row(d["x"] + d["w"] / 2 - tot / 2, d["y"] + d["h"] - 17, d["chips"], gap=4, w=44)

    pv = spec["privacy"]
    rect(pv["x"], pv["y"], pv["w"], pv["h"], C["white"], C["light"], rx=4, dash="6 3", sw=1.2)
    text(pv["x"] + pv["w"] / 2, pv["y"] + 14, pv["title"], size=8, color=C["navy"], weight=700, anchor="middle")
    text(pv["x"] + pv["w"] / 2, pv["y"] + 28, pv["lines"][0], size=6.5, color=C["muted"], anchor="middle")
    if pv.get("chips"):
        pass

    # Amenazas
    tx, tw, ty, th, step = 660, 270, 118, 34, 40
    for i, t in enumerate(spec["threats"]):
        fill, stroke, ink = SEV[t["sev"]]
        y = ty + i * step
        rect(tx, y, tw, th, fill, stroke, rx=4, sw=1)
        text(tx + 8, y + 15, t["id"], size=8, color=ink, weight=700)
        text(tx + 84, y + 15, t["name"], size=8, color=ink, weight=600)
        text(tx + 8, y + 27, t["desc"], size=7, color=C["muted"])

    # Patrones relacionados
    rb = spec["related_bar"]
    rect(rb["x"], rb["y"], rb["w"], rb["h"], "#e0f2fe", None, rx=4)
    text(rb["x"] + rb["w"] / 2, rb["y"] + 19, rb["title"], size=10, color=C["navy"], weight=700, anchor="middle", ls=1)
    n = len(spec["related"])
    bw = (rb["w"] - (n - 1) * 8) / n
    for i, r in enumerate(spec["related"]):
        bx = rb["x"] + i * (bw + 8)
        rect(bx, 526, bw, 36, C["white"], C["light"], rx=6, sw=1.2)
        text(bx + bw / 2, 543, r["id"], size=9, color=C["navy"], weight=700, anchor="middle")
        text(bx + bw / 2, 556, r["name"], size=7.5, color=C["mid"], anchor="middle")

    # Barra de referencias
    rf = spec["refs_bar"]
    rect(rf["x"], rf["y"], rf["w"], rf["h"], C["navy"], rx=4)
    text(rf["x"] + rf["w"] / 2, rf["y"] + 15, "   |   ".join(rf["items"]), size=7, color=C["light"], anchor="middle")

    # Pie y leyenda
    f = spec["footer"]
    text(20, 620, f["title"], size=10, color=C["navy"], weight=700)
    text(20, 634, f["sub"], size=7.5, color=C["muted"])
    text(20, 700, f["source"], size=7, color=C["muted"])
    lx0 = 20
    add(f'<line x1="{lx0}" y1="668" x2="{lx0+34}" y2="668" stroke="{C["navy"]}" stroke-width="1.5"/>')
    text(lx0 + 40, 671, "Control flow", size=7, color=C["muted"])
    add(f'<line x1="{lx0+130}" y1="668" x2="{lx0+164}" y2="668" stroke="{C["light"]}" stroke-width="1.5" stroke-dasharray="5 3"/>')
    text(lx0 + 170, 671, "Continuous improvement", size=7, color=C["muted"])
    rect(lx0+300, 662, 18, 12, "#fdecec", C["light"], rx=2)
    text(lx0 + 324, 671, "Critical threat", size=7, color=C["muted"])
    rect(lx0+400, 662, 18, 12, "#fff4e5", "#f59e0b", rx=2)
    text(lx0 + 424, 671, "Moderate threat", size=7, color=C["muted"])
    rect(lx0+500, 662, 18, 12, "#ecfdf5", "#22c55e", rx=2)
    text(lx0 + 524, 671, "Low threat", size=7, color=C["muted"])
    add("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf8"))
    open(sys.argv[2], "w", encoding="utf8").write(build(spec))
    print("ok", sys.argv[2])
