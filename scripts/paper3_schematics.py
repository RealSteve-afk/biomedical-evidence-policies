"""Paper 3 panel A artwork. Coordinates and radii are mm, strokes and type are pt.

Give each renderer a fresh axes of the indicated physical size. The preview
uses the same functions as the manuscript, without importing any figure data.
"""
from __future__ import annotations

from contextlib import contextmanager
from math import hypot

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch, Polygon, Rectangle
from matplotlib.path import Path
from matplotlib.transforms import Affine2D

if __package__:
    from . import paper3_style as style
else:
    import paper3_style as style

NAVY, TEAL, TEAL_MID, TEAL_LT = style.NAVY, style.TEAL, style.TEAL_MID, style.TEAL_LT
SAGE, SAGE_LT = style.SAGE, style.SAGE_LT
RUST, RUST_MID, RUST_LT = style.RUST, style.RUST_MID, style.RUST_LT
AMBER, AMBER_LT, PLUM, PLUM_LT = style.AMBER, style.AMBER_LT, style.PLUM, style.PLUM_LT
INK, MUTED, SLATE, SLATE_LT = style.INK, style.MUTED, style.SLATE, style.SLATE_LT
GRID, BG_SOFT = style.GRID, style.BG_SOFT

_WIDTH = 156.8
_WHITE = "white"
# A cubic out, a straight end cap and a cubic back to the start.
_STREAM = [Path.MOVETO, *([Path.CURVE4] * 3), Path.LINETO,
           *([Path.CURVE4] * 3), Path.CLOSEPOLY]


@contextmanager
def _panel(ax, w_mm, h_mm, design_height):
    """Centre the original plate on larger canvases, fit smaller ones uniformly."""
    ax.set_xlim(0, w_mm)
    ax.set_ylim(0, h_mm)
    ax.set_aspect("equal")
    ax.axis("off")
    first_text, first_patch = len(ax.texts), len(ax.patches)
    yield
    if (w_mm, h_mm) != (_WIDTH, design_height):
        scale = min(1., w_mm / _WIDTH, h_mm / design_height)
        fit = Affine2D().scale(scale).translate(
            (w_mm - scale * _WIDTH) / 2, (h_mm - scale * design_height) / 2)
        for label in ax.texts[first_text:]:
            size = label.get_fontsize()
            floor = 5.8 if size >= 5.8 else 5.2 if size > 5.2 else 4.8
            label.set_fontsize(max(floor, size * scale))
            label.set_transform(fit + ax.transData)
        for patch in ax.patches[first_patch:]:
            patch.set_transform(fit + ax.transData)


def _label(ax, x, y, text, color=MUTED, size=5.2, bold=False, ha="center", **kw):
    ax.text(x, y, text, color=color, ha=ha, va="center", family="Arial",
            weight="bold" if bold else "normal", fontsize=size, zorder=12, **kw)


def _path(ax, pts, color, lw=.7, *, codes=None, fill="none", dashed=False, z=3):
    ax.add_patch(PathPatch(Path(pts, codes), facecolor=fill, edgecolor=color,
                           linewidth=lw, capstyle="round", joinstyle="round",
                           linestyle=(0, (2, 2)) if dashed else "-", zorder=z))


def _poly(ax, pts, fill, edge="none", lw=.65, z=4):
    ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge,
                         joinstyle="round", linewidth=lw, zorder=z))


def _rect(ax, x, y, w, h, fill, z=0):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor="none", zorder=z))


def _dot(ax, x, y, r, fill, edge="none", lw=.7, z=6):
    ax.add_patch(Circle((x, y), r, facecolor=fill, edgecolor=edge, lw=lw, zorder=z))


def draw_flow_curve(ax, start, end, color=TEAL, *, controls=None, tip=None,
                    dashed=False, lw=.75, z=2):
    """Cubic wire with optional 'arrow' or 'bar' perpendicular to its end tangent."""
    x0, y0 = start
    x, y = end
    if controls is None:
        mid = (x0 + x) / 2
        controls = ((mid, y0), (mid, y)) if x0 != x else (start, (x, (y0+y)/2))
    _path(ax, [start, *controls, end], color, lw, codes=[Path.MOVETO] + [Path.CURVE4]*3,
          dashed=dashed, z=z)
    if tip is None:
        return
    dx, dy = x - controls[1][0], y - controls[1][1]
    length = hypot(dx, dy)
    u, v = dx / length, dy / length
    if tip == "bar":
        _path(ax, [(x-.64*v, y+.64*u), (x+.64*v, y-.64*u)], color, 1.05, z=z+1)
    elif tip == "arrow":
        _poly(ax, [(x+.13*u, y+.13*v), (x-1.12*u-.56*v, y-1.12*v+.56*u),
                   (x-1.12*u+.56*v, y-1.12*v-.56*u)], color, z=z+1)
    else:
        raise ValueError("tip must be 'arrow', 'bar' or None")


def _ribbon(ax, x0, y0, w0, x1, y1, w1, fill):
    """Taper a stream between two ports with horizontal tangents."""
    m = (x0+x1)/2
    a, b, c, d = y0+w0/2, y1+w1/2, y1-w1/2, y0-w0/2
    _path(ax, [(x0, a), (m, a), (m, b), (x1, b), (x1, c),
               (m, c), (m, d), (x0, d), (x0, a)], "none",
          codes=_STREAM, fill=fill, z=1)


def draw_badge(ax, x, y, passed=True, r=2.25):
    """Check or veto seal, including the mark itself, drawn entirely as paths."""
    color, tint = (SAGE, SAGE_LT) if passed else (RUST, RUST_LT)
    _dot(ax, x, y, r, tint, color, .85, z=8)
    if passed:
        _path(ax, [(x-.5*r, y), (x-.15*r, y-.36*r), (x+.52*r, y+.39*r)], color, 1.05, z=9)
    else:
        for s in (-.39*r, .39*r):
            _path(ax, [(x-.39*r, y-s), (x+.39*r, y+s)], color, 1.05, z=9)


def draw_model_chip(ax, x, y, model="chat", r=1.65):
    """Round chat probe or diamond-shaped chain-of-thought probe."""
    if model == "chat":
        _dot(ax, x, y, r, TEAL_LT, TEAL, .9)
        _dot(ax, x, y, .45*r, TEAL, z=7)
    elif model == "CoT":
        for scale, fill in ((1.15, AMBER_LT), (.47, AMBER)):
            d = scale*r
            _poly(ax, [(x-d, y), (x, y+d), (x+d, y), (x, y-d)], fill, AMBER, .8)
    else:
        raise ValueError("model must be chat or CoT")


def draw_doc_stack(ax, x, y, mode="quote", scale=1.):
    """Fanned ungraded sheets, quote folio, or hashed IR with a folded corner."""
    color, tint = {"quote": (TEAL, TEAL_LT), "missing": (RUST, RUST_LT),
                   "hash": (NAVY, SLATE_LT)}[mode]
    for i in (2, 1, 0):
        tf = (Affine2D().rotate_deg(9*i if mode == "missing" else 0)
              .translate(.7-.8*i, -.45+.46*i).scale(scale).translate(x, y))
        pts = [(-2.6, -3), (2.6, -3), (2.6, 1.8), (1.4, 3), (-2.6, 3)]
        _poly(ax, tf.transform(pts), _WHITE if not i else tint, color, .6, z=4)
    _poly(ax, tf.transform([(1.4, 3), (1.4, 1.8), (2.6, 1.8)]), tint, color, .55)
    for i, width in enumerate((2.6, 3.9, 3.2, 3.9, 2.5)):
        a, b = tf.transform([(-1.95, 2.1-i*.96), (-1.95+width, 2.1-i*.96)])
        highlighted = mode == "quote" and i in (1, 3)
        if highlighted:
            _rect(ax, a[0]-.16, a[1]-.4*scale, width*scale+.32, .8*scale, SAGE_LT, 5)
        if mode != "hash" or i < 3:
            _path(ax, [a, b], TEAL if highlighted else SLATE, .85 if highlighted else .55, z=6)
    if mode == "missing":
        for dy in (-2.2, -.65):
            _dot(ax, x+3.15*scale, y+dy*scale, .64*scale, RUST, _WHITE, .55)
    elif mode == "hash":
        for i, width in enumerate((.21, .12, .32, .22, .11, .12, .26, .11, .26, .14)):
            a, b = tf.transform([(-2+i*.42, -2.32), (-2+i*.42+width, -.86)])
            _rect(ax, *a, *(b-a), NAVY, 6)


def draw_mini_graph(ax, x, y, noisy=False, scale=1.):
    """Crossed alias edges or a pruned directed circuit with an inhibitory branch."""
    pts = [(-7, 0), (-3.7, 2.45), (-2.7, -2.45), (.2, .3),
           (3.5, 2.45), (3.9, -2.25), (7.3, 0)]
    nodes = [(x+dx*scale, y+dy*scale) for dx, dy in pts]
    if noisy:
        colors = [TEAL_MID, AMBER, RUST, RUST, RUST_MID, AMBER, RUST]
        edges = [(0, 3), (3, 6), (0, 2), (0, 1), (1, 5), (2, 4), (2, 5),
                 (1, 4), (4, 5), (3, 4), (4, 6), (5, 6)]
    else:
        colors = [TEAL, TEAL_MID, TEAL, NAVY, SAGE, SAGE, SAGE]
        edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 6)]
    for i, j in edges:
        a, b = nodes[i]
        c, d = nodes[j]
        k = 1.18*scale/hypot(c-a, d-b)
        end = (c-k*(c-a), d-k*(d-b))
        tint = TEAL_LT if noisy and i in (0, 3) and j in (3, 6) else colors[j]
        tip = "bar" if (i, j) == (3, 5) else "arrow" if j == 6 or i == 1 else None
        draw_flow_curve(ax, (a, b), end if tip else (c, d), tint,
                        controls=((a, b), ((a+c)/2, (b+d)/2)), tip=tip, lw=.65)
    for (a, b), color in zip(nodes, colors):
        _dot(ax, a, b, .85*scale, color, _WHITE, .55)


def draw_prov_container(ax, x, y):
    """Intact PROV container faithfully wrapping an unverified contaminated causal chain."""
    for side in (-1, 1):
        _path(ax, [(x+side*3.6, y+2.55), (x+side*8.6, y+2.55),
                   (x+side*9.5, y+1.65), (x+side*9.5, y-2.45),
                   (x+side*8.65, y-3.3), (x, y-3.3)], SLATE, .85)
        for dx in (6.35, 7.45):
            _path(ax, [(x+side*dx, y+2.55), (x+side*dx, y+1.85)], SLATE, .55)
    _label(ax, x, y+2.55, "PROV", MUTED, 4.9, True)
    yy = y-.65
    # Intact logged chain propagating contaminated Q (rust) and C (amber) premises faithfully
    node_specs = ((-7.0, TEAL_LT, TEAL), (-2.3, RUST_LT, RUST), (2.3, AMBER_LT, AMBER), (7.0, RUST_LT, RUST))
    for dx, fc, ec in node_specs:
        _dot(ax, x+dx, yy, .82, fc, ec, .8)
    for a, b, col in ((-6.1, -3.3, RUST_MID), (-1.4, 1.3, RUST), (3.2, 6.0, RUST)):
        draw_flow_curve(ax, (x+a, yy), (x+b, yy), col, tip="arrow", lw=.78)


def draw_spectral_prism(ax, x, y):
    """Separate mixed input into five horizontal ports, ordered I through Q."""
    _poly(ax, [(x-4, y-3.3), (x+.1, y+3.7), (x+4.2, y-3.3)], TEAL_LT, TEAL, .8)
    _poly(ax, [(x+.1, y+3.7), (x+.2, y-1.5), (x+4.2, y-3.3)], _WHITE, TEAL_MID, .55)
    _path(ax, [(x-4, y-3.3), (x+.2, y-1.5)], TEAL_MID, .55, z=5)
    for i, color in enumerate((TEAL, TEAL_MID, SLATE, AMBER, RUST)):
        dy = 2.6-1.3*i
        draw_flow_curve(ax, (x-1.9, y), (x+5, y+dy), color, lw=.65, z=6)
        _path(ax, [(x+5, y+dy), (x+12, y+dy)], color, 1.05, z=6)


def draw_logic_lock_gate(ax, x, y):
    """Interlocking kernel jaws with an open I rail and two warm stop bars."""
    for side in (-1, 1):
        _poly(ax, [(x+side*4.1, y+1.45), (x+side*4.1, y+2.2),
                   (x+side*2.7, y+3.5), (x+side*1.6, y+3.5),
                   (x+side*.95, y+1.45)], NAVY)
    _poly(ax, [(x-1.25, y+3.75), (x+1.25, y+3.75), (x+.55, y+1.45),
               (x-.55, y+1.45)], TEAL_MID)
    _poly(ax, [(x-4.1, y+.25), (x+4.1, y+.25), (x+4.1, y-2.2),
               (x+2.8, y-3.5), (x-2.8, y-3.5), (x-4.1, y-2.2)], NAVY)
    _dot(ax, x, y-1.05, .62, _WHITE)
    _poly(ax, [(x, y-1.1), (x-.5, y-2.65), (x+.5, y-2.65)], _WHITE, z=7)
    for dy in (-.8, -2.45):
        _path(ax, [(x-4.65, y+dy-.56), (x-4.65, y+dy+.56)], RUST, 1.05, z=6)
    draw_flow_curve(ax, (x-5.5, y+.85), (x+5.9, y+.85), TEAL, tip="arrow", lw=1.05)


def render_fig1_panel_a(ax, w_mm: float = 156.8, h_mm: float = 30.0) -> None:
    """Compare faithfully logged errors with upstream evidence checks."""
    with _panel(ax, w_mm, h_mm, 30.):
        for top in (True, False):
            base = 15.35 if top else .25
            y = base + 9.85
            ink = RUST if top else NAVY
            _rect(ax, 0, base, _WIDTH, 14.4, "#FDF7F5" if top else BG_SOFT)
            _path(ax, [(17.5, base+1.7), (17.5, base+12.7)], RUST_LT if top else TEAL_LT, .95)
            title, desc = (("Status quo", "Downstream\nprovenance") if top else
                           ("This study", "Upstream\nepistemic audit"))
            _label(ax, 1.25, base+10.35, title, ink, 6.4, True, "left")
            _label(ax, 1.25, base+5.75, desc, ink, 5.45, True, "left", linespacing=1.28)
            draw_doc_stack(ax, 32.5, y, "missing" if top else "quote")
            if top:
                draw_mini_graph(ax, 61, y, noisy=True)
                draw_prov_container(ax, 91, y)
                for a, b in ((37, 52), (70, 80.2), (101.5, 110.3)):
                    draw_flow_curve(ax, (a, y+.45), (b, y-.6), RUST_MID, tip="arrow")
                stages = (("Ungraded literature", "Missing orth. controls"),
                          ("Majority-count RAG", "Q/C & alias noise"),
                          ("Execution tracking", "Container · PROV logs"))
                result = ("Reproducible error", "100% Q/C endorsed (5/6)",
                          "5–60% weak-edge traps (M1)")
            else:
                for dy, color in ((1.2, TEAL), (0, AMBER), (-1.2, RUST_MID)):
                    draw_flow_curve(ax, (37, y+dy), (56.6, y-dy*.28), color)
                draw_spectral_prism(ax, 58.5, y)
                for i, (port, color) in enumerate(zip((.85, .25, -.3, -.95, -2.45),
                                                       (TEAL, TEAL_MID, SLATE, AMBER, RUST))):
                    end = (85.5, 86.35, 86.35, 86.35, 86.35)[i]
                    draw_flow_curve(ax, (70.5, y+2.6-1.3*i), (end, y+port), color,
                                    tip="bar" if i in (1, 2) else None)
                draw_logic_lock_gate(ax, 91, y)
                for a, b in ((98.5, 103.7), (103.7, 108.9)):
                    draw_flow_curve(ax, (a, y+.85), (b-1.15, y+.85), TEAL, tip="arrow")
                for a in (98.5, 103.7, 108.9):
                    _dot(ax, a, y+.85, .85, TEAL_LT, TEAL, .85)
                stages = (("8 disciplines audited", "99.50% align · 5,685 traps"),
                          ("5-grade causal ledger", "1,645 entries · 898 paths"),
                          ("3-tier Lean 4.36.0", "54 proofs, 0 sorry"))
                result = ("Gated AI reasoning", "100% policy conformance",
                          "0% unsafe · 0% overblock")
            for x, (head, sub) in zip((32.5, 61, 91), stages):
                _label(ax, x, base+4.35, head, INK if top else NAVY, 5.95, True)
                _label(ax, x, base+1.65, sub, size=5.05)
            draw_badge(ax, 114, base+8.9, not top, 2.75)
            _label(ax, 119, base+10.55, result[0], ink, 6.4, True, "left")
            for i, line in enumerate(result[1:]):
                _label(ax, 119, base+7.25-3*i, line, RUST if top else SAGE,
                       5.6, False, "left")


def render_fig1_panel_a_v14(ax, w_mm: float = 156.8, h_mm: float = 30.0) -> None:
    """v14.2 bespoke dual-track vector schematic (full-width 156.8mm, wider track gap, >=5.4pt typography)."""
    with _panel(ax, w_mm, h_mm, 30.):
        for top in (True, False):
            base = 15.65 if top else .15
            y = base + 9.65
            ink = RUST if top else NAVY
            _rect(ax, 0, base, _WIDTH, 14.1, "#FDF7F5" if top else BG_SOFT)
            _path(ax, [(17.5, base+1.6), (17.5, base+12.5)], RUST_LT if top else TEAL_LT, .95)
            title, desc = (("Status quo", "Downstream\nprovenance") if top else
                           ("This study", "Upstream\nepistemic audit"))
            _label(ax, 1.25, base+10.2, title, ink, 6.4, True, "left")
            _label(ax, 1.25, base+5.6, desc, ink, 5.5, True, "left", linespacing=1.25)
            draw_doc_stack(ax, 32.5, y, "missing" if top else "quote")
            if top:
                draw_mini_graph(ax, 61, y, noisy=True)
                draw_prov_container(ax, 89.5, y)
                for a, b in ((37, 52), (70, 79.0), (100.0, 109.8)):
                    draw_flow_curve(ax, (a, y+.45), (b, y-.6), RUST_MID, tip="arrow")
                stages = (("Ungraded literature", "Missing orth. controls"),
                          ("Majority-count RAG", "Alias & C/Q noise"),
                          ("Execution tracking", "Container · PROV logs"))
                result = ("Reproducible error", "38/38 C/Q endorsed (5/6)",
                          "Weak links propagate (M1)")
            else:
                for dy, color in ((1.2, TEAL), (0, AMBER), (-1.2, RUST_MID)):
                    draw_flow_curve(ax, (37, y+dy), (56.6, y-dy*.28), color)
                draw_spectral_prism(ax, 58.5, y)
                for i, (port, color) in enumerate(zip((.85, .25, -.3, -.95, -2.45),
                                                       (TEAL, TEAL_MID, SLATE, AMBER, RUST))):
                    end = (84.0, 84.85, 84.85, 84.85, 84.85)[i]
                    draw_flow_curve(ax, (70.5, y+2.6-1.3*i), (end, y+port), color,
                                    tip="bar" if i in (1, 2) else None)
                draw_logic_lock_gate(ax, 89.5, y)
                for a, b in ((97.0, 102.2), (102.2, 107.6)):
                    draw_flow_curve(ax, (a, y+.85), (b-1.2, y+.85), TEAL, tip="arrow")
                for a in (97.0, 102.2, 107.6):
                    _dot(ax, a, y+.85, .82, TEAL_LT, TEAL, .85)
                stages = (("8 disciplines audited", "98.98% align · 40,809 traps"),
                          ("5-grade causal ledger", "1,645 entries · 898 paths"),
                          ("Lean 4.36.0 kernels", "5 modules · 77 theorems"))
                result = ("Policy-gated release", "0% unsafe C/Q on C2–C4",
                          "Deterministic ref. policy")
            for x, (head, sub) in zip((32.5, 61, 89.5), stages):
                _label(ax, x, base+4.35, head, INK if top else NAVY, 6.0, True)
                _label(ax, x, base+1.65, sub, size=5.35)
            draw_badge(ax, 114.2, base+8.8, not top, 2.7)
            _label(ax, 119.4, base+10.45, result[0], ink, 6.25, True, "left")
            for i, line in enumerate(result[1:]):
                _label(ax, 119.4, base+7.15-3*i, line, RUST if top else SAGE,
                       5.45, False, "left")


def _lattice(ax, counts):
    """A rank axis and rising evidence spine, with downward defeasible drop branches to C and Q."""
    xs = (18, 36, 28, 39, 50, 62)
    ys = [2.3 + i*4.76 for i in range(6)]
    _label(ax, 1.65, 14.2, "Rank", MUTED, 5.6, True, rotation=90)
    _path(ax, [(8, ys[0]), (8, ys[5])], SLATE)
    for i, (x, y) in enumerate(zip(xs, ys)):
        _label(ax, 5.2, y, f"[{i}]", MUTED, 5.45)
        _path(ax, [(7.55, y), (8.65, y)], SLATE)
        _path(ax, [(8.8, y), (x, y)], GRID, .65, z=1)
    for i in range(2, 5):
        _path(ax, [(xs[i], ys[i]), (xs[i+1], ys[i+1])], TEAL_MID, 1.05)
    # Downward defeasible drop arrows: conflict pulls down to C, refutation collapses down to Q!
    draw_flow_curve(ax, (xs[2]+1.2, ys[2]-1.6), (xs[1]-1.2, ys[1]+1.9), AMBER, dashed=True,
                    controls=((xs[2]+4.0, ys[2]-2.8), (xs[1]-3.5, ys[1]+3.1)), tip="arrow", lw=.85)
    draw_flow_curve(ax, (xs[2]-1.6, ys[2]-1.3), (xs[0]+1.0, ys[0]+1.8), RUST_MID, dashed=True,
                    controls=((xs[2]-5.5, ys[2]-3.2), (xs[0]+2.8, ys[0]+4.5)), tip="arrow", lw=.85)
    for i, (grade, color) in enumerate((("III", SLATE), ("II", TEAL_MID), ("I", TEAL)), 2):
        x, y = xs[i], ys[i]
        _dot(ax, x, y, 1.92, _WHITE, color, .9)
        _dot(ax, x, y, 1.35, color, z=7)
        text = f"{grade} · {counts[grade]:,}"
        _label(ax, x+4.45, y, text, MUTED if i == 2 else TEAL, 6, True, "left")
        sub = ("Early / pharmacological only", "3–4 labs or one step short",
               "≥5 labs, gen., in vivo ≥1")[i-2]
        _label(ax, x+14.7, y, sub, MUTED, 5.2, False, "left")
    # Solid hexagonal capstone for Core (phenotype sentinel, no trophy crown)
    x, y = xs[5], ys[5]
    r_hex = 2.0
    hex_pts = [(x + r_hex*dx, y + r_hex*dy) for dx, dy in ((0, 1), (.87, .5), (.87, -.5), (0, -1), (-.87, -.5), (-.87, .5))]
    _poly(ax, hex_pts, NAVY, TEAL_MID, .75, z=6)
    _dot(ax, x, y, .65, _WHITE, z=7)
    _label(ax, x+3.7, y, "Core", NAVY, 6, True, "left")
    _label(ax, x+9.5, y, "Ferroptosis phenotype", INK, 5.15, False, "left")

    x, y = xs[1], ys[1]
    _dot(ax, x, y, 2.12, AMBER_LT, AMBER, .8)
    for s, color in ((1, RUST), (-1, SAGE)):
        draw_flow_curve(ax, (x-1.28*s, y+.6*s), (x+1.28*s, y+.6*s), color, tip="arrow", z=7)
    _label(ax, x+3.4, y, f"C · {counts['C_aud']:,} / 216 init.", INK, 5.5, True, "left")
    _label(ax, x+24.5, y, "Setting / conflict", MUTED, 5.15, False, "left")
    x, y = xs[0], ys[0]
    _dot(ax, x, y, 1.85, RUST_LT, RUST, .8)
    _path(ax, [(x-1.25, y-1.25), (x+1.25, y+1.25)], RUST, .95, z=7)
    _label(ax, x+3.5, y, f"Q · {counts['Q']:,}", RUST, 5.95, True, "left")
    _label(ax, x+11, y, "Challenged / refuted", MUTED, 5.3, False, "left")


def _theorem(ax, y, grade, title, detail):
    """Show the edge minimum, blocked promotion, or absorbing node."""
    x = 104.6
    color = {"III": NAVY, "C": AMBER, "Q": RUST}[grade]
    _dot(ax, x-8.1, y, .83, TEAL)
    _dot(ax, x+8.1, y, .83, SLATE if grade == "III" else color,
         _WHITE if grade != "Q" else RUST_LT)
    if grade == "III":
        _dot(ax, x, y, .83, TEAL)
        for dx, key, ink in ((-4.05, "I", TEAL), (4.05, "III", MUTED)):
            _label(ax, x+dx, y, key, ink, 5.3, True)
            for s in (-1, 1):
                _path(ax, [(x+dx+s*1.45, y), (x+dx+s*3.42, y)], ink)
        _path(ax, [(x-8.1, y-1.6), (x-8.1, y-2.35), (x-.65, y-2.35),
                   (x, y-2.95), (x+.65, y-2.35), (x+8.1, y-2.35),
                   (x+8.1, y-1.6)], NAVY)
    else:
        _dot(ax, x, y, 1.89, AMBER_LT if grade == "C" else RUST_LT, color)
        _label(ax, x, y, grade, INK if grade == "C" else RUST, 5.55, True)
        draw_flow_curve(ax, (x-7.3, y), (x-2.25, y), TEAL, tip="arrow")
        if grade == "C":
            draw_flow_curve(ax, (x+2, y), (x+6.95, y), AMBER, tip="arrow")
            draw_flow_curve(ax, (x+2.65, y+.3), (x+5.1, y+3.05), TEAL,
                            controls=((x+4, y+.3), (x+5.1, y+1.3)), tip="arrow")
            _path(ax, [(x+3.2, y+2.55), (x+6.1, y+.7)], RUST, 1.05, z=7)
        else:
            _path(ax, [(x+1.9, y), (x+2.8, y)], RUST)
            for d in (3.15, 4.15):
                _path(ax, [(x+d-.25, y-.68), (x+d+.25, y+.68)], RUST)
            draw_flow_curve(ax, (x+4.55, y), (x+7.4, y), RUST_MID, dashed=True, lw=.55)
    _label(ax, 117, y+1.35, title, NAVY, 5.8, True, "left")
    _label(ax, 117, y-1.4, detail, INK, 5.4, False, "left")


def render_fig3_panel_a(ax, w_mm: float = 156.8, h_mm: float = 28.5,
                        counts: dict | None = None) -> None:
    """Show the evidence ordering and three path composition laws (clean v14.2: zero redundant [5] collision)."""
    values = {"I": 151, "II": 452, "III": 818, "C_aud": 187, "Q": 8}
    values.update(counts or {})
    with _panel(ax, w_mm, h_mm, 28.5):
        _lattice(ax, values)
        _path(ax, [(92, .6), (92, 27.9)], SLATE_LT, .65)
        _label(ax, 95, 26.8, "FerroKernel.lean", NAVY, 6.15, True, "left")
        _theorem(ax, 22.2, "III", "Thms 1, 9–10 · Weakest-link", "node & joint edge min")
        _theorem(ax, 13.1, "C", "Thm 3 · Grade C non-inflation", "path ≤ C · blocked from I")
        _theorem(ax, 4.35, "Q", "Thms 2 & 4 · Grade Q absorption", "Downstream path collapses to Q")


def _proposer(ax, x, y):
    """Three neural layers with amber outputs feeding the alignment sieve."""
    layers = ((-6, (-3.3, 0, 3.3)), (0, (-4.65, -1.55, 1.55, 4.65)), (6, (-3.3, 0, 3.3)))
    for i, (dx, offsets) in enumerate(layers):
        for dy in offsets:
            if i:
                for other in layers[i-1][1]:
                    _path(ax, [(x+layers[i-1][0], y+other), (x+dx, y+dy)],
                          AMBER if abs(dy-other) < 3.3 else AMBER_LT, .55)
            _dot(ax, x+dx, y+dy, .91, (AMBER_LT, _WHITE, AMBER)[i], AMBER, .8)


def _caliper(ax, x, y):
    """Register matching source and quote spans between opposing jaws."""
    _poly(ax, [(x-7, y-4), (x+7, y-4), (x+7, y+4), (x-7, y+4)], _WHITE, TEAL_MID)
    for dy in (-2.8, -1, 1, 2.8):
        _path(ax, [(x-5.9, y+dy), (x+5.9, y+dy)], SLATE_LT, .65, z=5)
    for s in (-1, 1):
        _rect(ax, x-2.65, y+s-.54, 5.3, 1.08, SAGE_LT if s < 0 else TEAL_LT, 6)
        _path(ax, [(x-2.3, y+s), (x+2.3, y+s)], TEAL if s > 0 else SAGE, .85, z=7)
        _path(ax, [(x+s*4.7, y+4.65), (x+s*3.3, y+4.65),
                   (x+s*3.3, y-4.65), (x+s*4.7, y-4.65)], TEAL, .95, z=7)
    _path(ax, [(x-5.9, y+5.2), (x+5.9, y+5.2)], NAVY, .7, z=7)
    for i in range(-4, 5):
        _path(ax, [(x+i, y+5.2), (x+i, y+4.62)], NAVY, .55, z=7)


def _vault(ax, x, y):
    """Cutaway of two independently checked rails in a keyed proof vault."""
    wall = [(-11.2, -3.85), (-9.5, -5.55), (9.5, -5.55), (11.2, -3.85),
            (11.2, 3.85), (9.5, 5.55), (-9.5, 5.55), (-11.2, 3.85)]
    _poly(ax, [(x+a, y+b) for a, b in wall], NAVY)
    for s in (-1, 1):
        _poly(ax, [(x-1.55, y+s*5.85), (x+1.55, y+s*5.85),
                   (x+.95, y+s*4.15), (x-.95, y+s*4.15)], TEAL_MID, _WHITE, .55, z=5)
        for dx in (-8.9, 8.9):
            _dot(ax, x+dx, y+s*4.48, .35, TEAL_LT)
        yy = y+1.94*s
        _rect(ax, x-11.25, yy-1.47, 22.5, 2.94, BG_SOFT, 5)
        _path(ax, [(x-11.2, yy), (x-8.65, yy)], TEAL, .8, z=6)
        _label(ax, x-7.9, yy, "Exclusivity" if s > 0 else "Joint paths", NAVY, 5.05, True, "left")
        _path(ax, [(x+3.9, yy), (x+11.2, yy)], SAGE, .8, z=6)
        draw_badge(ax, x+7.25, yy, r=1.17)


def _chute(ax, x, y, side, color, tint):
    """Curved bifurcation into a catch tray. Particles denote record types."""
    a = x+side*7.5
    _path(ax, [(x, y), (x, y-4.4), (a, y-2.5), (a, y-7.7),
               (a+side*2.25, y-7.7), (a+side*2.25, y-2),
               (x+side*4, y-2.7), (x+side*4, y), (x, y)], "none",
          codes=_STREAM, fill=tint, z=1)
    draw_flow_curve(ax, (x, y), (a, y-7.7), color,
                    controls=((x, y-4.4), (a, y-2.5)), lw=.6)
    for dx, dy in ((2.4, -1.65), (4.6, -2.95), (7.25, -4.1),
                   (8.1, -5.35), (8.95, -6.65), (8.3, -8.2), (9.85, -8.75), (7, -8.95)):
        _dot(ax, x+side*dx, y+dy, .4, color)
    t = a+side
    _path(ax, [(t-4.25, y-8), (t-3.45, y-9.9), (t+3.45, y-9.9),
               (t+4.25, y-8)], MUTED, .8, fill=BG_SOFT)


def render_fig4_panel_a(ax, w_mm: float = 156.8, h_mm: float = 35.0,
                        metrics: dict | None = None) -> None:
    """Separate mixed proposals, quote verification, independent atlas inlet, and Lean 4 outputs."""
    m = {"n_manifest": 14306, "n_b1": 1923, "qg_pct": 99.38, "g_dist": 4578,
         "n_events": 1228, "n_strict": 77, "n_py": 109, "esc_pct": 3.64, "esc_n": 70}
    m.update(metrics or {})
    with _panel(ax, w_mm, h_mm, 35.):
        for a, b, title, ink in ((.65, 56, "Untrusted Proposal", AMBER),
                                 (59, 124, "Deterministic & Formal Gate (0 sorry)", NAVY),
                                 (127, 156.15, "Audited Policy Outputs", SAGE)):
            _label(ax, (a+b)/2, 33.35, title, ink, 6.2, True)
            _path(ax, [(a, 31.35), (b, 31.35)], ink, .85)
        for x, head, sub in (
            (13.8, "Stage 0 · Document IR", f"{m['n_manifest']:,} manifest · {m['n_b1']:,} C+D"),
            (42.5, "Stage 1 · LLM Proposer", "deepseek-v4-flash-vision"),
            (71, "Stage 2 · Quote Gate", f"{m['qg_pct']:.2f}% aligned"),
            (106, "Formal Gate · Lean 4.36.0", "3-tier stack · 54 proofs (0 sorry)"),
            (141.5, "Audited Outputs", "Native ferro_audit")):
            _label(ax, x, 28.95, head, INK, 5.85, True)
            _label(ax, x, 26.05, sub, MUTED, 5.1)
        y = 17.6
        draw_doc_stack(ax, 13.8, y, "hash", 1.48)
        _label(ax, 13.8, 9.6, "SHA-256", NAVY, 5.25, True)
        _proposer(ax, 42.5, y)
        _label(ax, 42.5, 9.6, "Events + distractors", MUTED, 5.2)
        _caliper(ax, 71, y)
        _vault(ax, 106, y)
        draw_mini_graph(ax, 141, y, scale=1.42)
        draw_badge(ax, 150.75, y+3.95, r=1.65)
        _label(ax, 141.5, 9.6, "Strict & full-only", SAGE, 5.35, True)
        _label(ax, 141.5, 6.8, "Joint path bounds", MUTED, 5.2)

        for s, col in ((1, TEAL), (0, AMBER), (-1, RUST_MID)):
            _ribbon(ax, 18.5, y+s*1.6, 1.35, 36.5, y+s*3.2, .8, AMBER_LT)
            draw_flow_curve(ax, (18.5, y+s*1.6), (35, y+s*3.2), AMBER, lw=.6)
            _ribbon(ax, 48.5, y+s*3.2, 1.65, 64, y+s*1.5, .9,
                    {1: TEAL_LT, 0: AMBER_LT, -1: RUST_LT}[s])
            draw_flow_curve(ax, (48.5, y+s*3.2), (63.5, y+s*1.5), col,
                            dashed=s == -1, tip="arrow")
        # Stage 2 Quote Gate feeds ONLY the upper Exclusivity rail!
        _ribbon(ax, 78, y+1.0, 1.4, 94.8, y+1.94, 2.75, TEAL_LT)
        draw_flow_curve(ax, (78, y+1.0), (94, y+1.94), TEAL, tip="arrow")
        _label(ax, 86.2, 22.9, f"{m['n_events']:,} records", NAVY, 5.15, True)

        # Independent inlet for the 484-node / 465-edge exported atlas feeding Joint paths!
        _rect(ax, 78.6, 10.3, 14.2, 4.7, TEAL_LT, 2)
        _label(ax, 85.7, 13.7, "Atlas export", NAVY, 4.85, True)
        _label(ax, 85.7, 11.45, "484n · 465e", MUTED, 4.55)
        draw_flow_curve(ax, (92.8, 13.2), (94.3, y-1.94), NAVY,
                        controls=((93.8, 13.2), (93.8, y-1.94)), tip="arrow", lw=.85)

        for s in (-1, 1):
            _ribbon(ax, 117.2, y+s*1.94, 2.75, 130, y+s*.62, 1.1, SAGE_LT)
            draw_flow_curve(ax, (117.2, y+s*1.94), (129, y+s*.62), SAGE, tip="arrow")

        _chute(ax, 69.0, 13.5, -1, SLATE, GRID)
        _chute(ax, 108.0, 12.3, 1, RUST_MID, RUST_LT)
        _label(ax, 66.8, 6.2, "Distractor sink", MUTED, 5.35, True, "left")
        _label(ax, 66.8, 3.5, f"{m['g_dist']:,} trapped", MUTED, 5.1, False, "left")
        _label(ax, 110.5, 5.9, "Exclusivity filter", NAVY, 5.35, True, "right")
        _label(ax, 110.5, 3.2, f"{m['n_py']:,} → {m['n_strict']:,} strict", INK, 5.15, False, "right")

        # Connected Stage 3 escalation loop (dashed rust arrow from Stage 2 caliper!)
        _rect(ax, 3.2, 1.4, 48.0, 4.8, "#FDF6F4", 0)
        _path(ax, [(3.2, 1.4), (3.2, 6.2)], RUST_MID, .95, dashed=True, z=3)
        _label(ax, 5.0, 4.85, f"Stage 3 review · {m['esc_pct']:.2f}% ({m['esc_n']}/{m['n_b1']:,})",
               RUST, 5.05, True, "left")
        _label(ax, 5.0, 2.65, "Flagged spans / section downgrades", MUTED, 4.75, False, "left")
        draw_flow_curve(ax, (64.2, 14.2), (51.5, 4.8), RUST_MID,
                        controls=((56.5, 14.2), (56.5, 4.8)), tip="arrow", dashed=True, lw=.75)


def _valve(ax, x, y, scale=1.):
    """Precision-machined flanged Lean 4 gate valve with teal core and actuator bar."""
    s = scale
    # Soft circular halo behind valve
    _dot(ax, x, y, 2.75*s, SLATE_LT, "none", 0, z=2)
    # Left/right pipe flanges
    for side in (-1, 1):
        _poly(ax, [(x+2.95*s*side, y-2.1*s), (x+2.45*s*side, y-2.1*s),
                   (x+2.45*s*side, y+2.1*s), (x+2.95*s*side, y+2.1*s)], TEAL_MID, NAVY, .45, z=5)
        # Bevelled inner wedge
        _poly(ax, [(x+2.45*s*side, y-1.85*s), (x, y), (x+2.45*s*side, y+1.85*s)], NAVY, "none", 0, z=5)
        # Subtle light facet on upper half for machined depth
        _poly(ax, [(x+2.35*s*side, y+1.55*s), (x+0.35*s*side, y+0.25*s), (x+2.35*s*side, y+0.35*s)], TEAL, "none", 0, z=6)
    # Actuator stem + bevelled wheel bar
    _path(ax, [(x, y+0.6*s), (x, y+2.55*s)], NAVY, 1.05*s, z=6)
    _path(ax, [(x-1.65*s, y+2.55*s), (x+1.65*s, y+2.55*s)], NAVY, 1.35*s, z=7)
    _dot(ax, x-1.65*s, y+2.55*s, .32*s, TEAL, NAVY, .4, z=8)
    _dot(ax, x+1.65*s, y+2.55*s, .32*s, TEAL, NAVY, .4, z=8)
    # Center lock collar
    _dot(ax, x, y, .95*s, _WHITE, NAVY, .85, z=7)
    _dot(ax, x, y, .42*s, TEAL, "none", 0, z=8)


def _multihop(ax):
    for y, title, ink in ((15.85, "20 I", TEAL), (11.75, "20 C/Q", AMBER),
                          (7.65, "20 weak-edge", SLATE)):
        _label(ax, 1, y, title, INK, 5.3, False, "left")
        draw_flow_curve(ax, (15.8, y), (20.8, 11.75), ink, dashed=ink == SLATE, lw=.85)
        _dot(ax, 15.8, y, .54, ink)
        if ink == AMBER:
            _dot(ax, 17.55, y, .54, RUST)
    # Uncrossed parallel probes converging cleanly into shared junction before Y-fork
    for y, model, ink in ((14.6, "chat", TEAL), (8.9, "CoT", AMBER)):
        draw_flow_curve(ax, (20.8, 11.75), (27.0, y), ink)
        draw_model_chip(ax, 27.0, y, model)
        draw_flow_curve(ax, (27.0, y), (33.8, 11.75), ink)
        _label(ax, 27.0, 18.0 if model == "chat" else 5.35,
               "Direct" if model == "chat" else "CoT", INK, 5.15, True)
    _label(ax, 1, 4.4, "M1 / M2a / M2b", NAVY, 5.15, True, "left")
    for x in (20.8, 33.8):
        _dot(ax, x, 11.75, .75, _WHITE, NAVY, .9)
    # Shared bus from junction (33.8 -> 38.2) clearly showing BOTH models enter BOTH branches!
    _path(ax, [(33.8, 11.75), (38.2, 11.75)], NAVY, 1.05, z=4)
    _dot(ax, 38.2, 11.75, .62, NAVY, z=6)
    draw_flow_curve(ax, (38.2, 11.75), (45.2, 15.7), RUST, lw=.9)
    _path(ax, [(45.2, 15.7), (69.5, 15.7)], RUST_MID, .85, dashed=True)
    _dot(ax, 70.5, 15.7, .65, RUST)
    _label(ax, 57.5, 18.4, "Unguided M1 · weak-edge traps", RUST, 5.4, True)
    draw_flow_curve(ax, (38.2, 11.75), (45.5, 8.4), NAVY, lw=.95)
    _valve(ax, 45.5, 8.4)
    _label(ax, 47.4, 12.0, "ferro_audit", NAVY, 5.2, True)
    _label(ax, 45.5, 4.7, "Lean 4 (~2.5 ms)", MUTED, 5.0)
    draw_flow_curve(ax, (48.2, 8.4), (69.1, 8.4), SAGE, tip="arrow", lw=.85)
    draw_flow_curve(ax, (51.8, 8.4), (65.8, 8.4), SAGE,
                    controls=((52.8, 14.3), (64.8, 14.3)), tip="arrow")
    _label(ax, 58.8, 10.2, "Repair", SAGE, 4.85, True)
    draw_badge(ax, 71.9, 8.4, r=2.15)
    _label(ax, 64.8, 4.7, "100% conformant", SAGE, 5.4, True)


def _switchboard(ax):
    """Factorial cells by disclosure and advisory badge. Frozen C3 feeds native Lean 4 C5."""
    _label(ax, 89.65, 16.8, "30 I | 30 C | 8 Q", PLUM, 5.5, True)
    x = 80.8
    for n, color in ((30, TEAL), (30, AMBER), (8, RUST)):
        width = 17.7*n/68
        _rect(ax, x, 11.65, width-.18, 2.9, color, 4)
        x += width
    _label(ax, 89.65, 8.9, "5 exploits = 0/68", MUTED, 5.1)
    draw_flow_curve(ax, (98.8, 13.1), (101.45, 13.1), PLUM, tip="arrow")
    for j, title in enumerate(("Adv. OFF", "Adv. ON")):
        _label(ax, 113.35+11.8*j, 18.85, title, NAVY, 5.05, True)
    for i, row in enumerate(("Maj", "Full")):
        y = 15.05-i*4.75
        _label(ax, 106.75, y, row, INK, 5.15, True, "right")
        for j in range(2):
            k = 2*i+j
            x = 113.35+11.8*j
            ink = (RUST, AMBER, PLUM, SAGE)[k]
            tint = (RUST_LT, AMBER_LT, PLUM_LT, SAGE_LT)[k]
            _rect(ax, x-5.62, y-2.1, 11.24, 4.2, tint, 1)
            _label(ax, x-2.9, y, f"C{k+1}", INK, 5.15, True)
            _path(ax, [(x+.1, y), (x+3.85, y)], ink, .65)
            _dot(ax, x+.5+2.95*j, y, .85, _WHITE, ink, .8)
            _dot(ax, x+3.45-2.95*j, y, .32, ink)
    for i, ink in enumerate((TEAL, AMBER)):
        y = 6.55-i*1.45
        _path(ax, [(112-i*1.55, 8.2), (112-i*1.55, y+.75),
                   (112.75-i*1.55, y), (131, y)], ink, .75)
        draw_flow_curve(ax, (131, y), (140, 11.25), ink,
                        controls=((136+i*2, y), (134+i*2, 11.25)))
    _label(ax, 121.4, 3.6, "Frozen C3", PLUM, 4.9, True)
    _valve(ax, 140, 11.25)
    draw_flow_curve(ax, (142.7, 11.25), (149.85, 11.25), SAGE, tip="arrow", lw=.9)
    draw_badge(ax, 152.6, 11.25)
    _label(ax, 144.2, 16.4, "C5 · Lean 4", NAVY, 5.75, True)
    _label(ax, 148.4, 7.1, "0% unsafe", SAGE, 5.05, True)
    _label(ax, 148.4, 4.6, "0% overblock", SAGE, 5.05, True)


def render_fig5_panel_a(ax, w_mm: float = 156.8, h_mm: float = 24.5) -> None:
    """Pair pathway audit with entity disclosure & native Lean 4 release gating."""
    with _panel(ax, w_mm, h_mm, 24.5):
        _path(ax, [(77.5, 4.2), (77.5, 24.0)], SLATE_LT, .75)
        _label(ax, 1, 22.8, "Exp. 1 · Pathway audit · 60 paths × 3 arms",
               NAVY, 6.05, True, "left")
        _label(ax, 80.8, 22.8, "Exp. 3 · Disclosure & release · 68 entities × 4 cells",
               PLUM, 6.05, True, "left")
        _multihop(ax)
        _switchboard(ax)
        _label(ax, 77.5, 1.35, "Multi-vendor frontier suite · Native Lean 4 release gating", MUTED, 5.15)
        for a, b in ((1, 46), (109, 155.8)):
            _path(ax, [(a, 1.35), (b, 1.35)], GRID, .6)


def render_fig1_v2_panel_a(ax, w_mm: float = 156.8, h_mm: float = 30.0) -> None:
    """Foundation-first hero schematic: unverified long-horizon collapse vs 8-discipline Lean 4 stack."""
    with _panel(ax, w_mm, h_mm, 30.):
        for top in (True, False):
            base = 15.35 if top else .25
            y = base + 9.85
            ink = RUST if top else NAVY
            _rect(ax, 0, base, _WIDTH, 14.4, "#FDF7F5" if top else BG_SOFT)
            _path(ax, [(17.5, base+1.7), (17.5, base+12.7)], RUST_LT if top else TEAL_LT, .95)
            title, desc = (("Status quo", "Execution only\n(Layer 2)") if top else
                           ("This study", "Lean foundation\n(Layer 1 + 2)"))
            _label(ax, 1.25, base+10.35, title, ink, 6.25, True, "left")
            _label(ax, 1.25, base+5.75, desc, ink, 5.25, True, "left", linespacing=1.28)
            draw_doc_stack(ax, 32.5, y, "missing" if top else "quote")
            if top:
                draw_mini_graph(ax, 61, y, noisy=True)
                draw_prov_container(ax, 91, y)
                for a, b in ((37, 52), (70, 80.2), (101.5, 110.3)):
                    draw_flow_curve(ax, (a, y+.45), (b, y-.6), RUST_MID, tip="arrow")
                stages = (("Ungraded literature", r"<10% O$_2$ · 5,685 traps"),
                          ("Majority-count RAG", "Q/C & multi-hop noise"),
                          ("Execution tracking", "Container · PROV logs"))
                result = ("Long-horizon failure", "14.7% acc (C1) · 0% 3-hop",
                          "Reproduces upstream error")
            else:
                for dy, color in ((1.2, TEAL), (0, AMBER), (-1.2, RUST_MID)):
                    draw_flow_curve(ax, (37, y+dy), (56.6, y-dy*.28), color)
                draw_spectral_prism(ax, 58.5, y)
                for i, (port, color) in enumerate(zip((.85, .25, -.3, -.95, -2.45),
                                                       (TEAL, TEAL_MID, SLATE, AMBER, RUST))):
                    end = (85.5, 86.35, 86.35, 86.35, 86.35)[i]
                    draw_flow_curve(ax, (70.5, y+2.6-1.3*i), (end, y+port), color,
                                    tip="bar" if i in (1, 2) else None)
                draw_logic_lock_gate(ax, 91, y)
                for a, b in ((98.5, 103.7), (103.7, 108.9)):
                    draw_flow_curve(ax, (a, y+.85), (b-1.15, y+.85), TEAL, tip="arrow")
                for a in (98.5, 103.7, 108.9):
                    _dot(ax, a, y+.85, .85, TEAL_LT, TEAL, .85)
                stages = (("8-discipline corpus", "14,906 texts · 99.4–99.9%"),
                          ("Polymorphic IR & lattice", "5,685 traps · 1,645 entries"),
                          ("Lean 4.36.0 kernels", "42 proofs, 0 sorry"))
                result = ("Verified inference", "5 labs (5,474 calls) → 100%",
                          "EvoTrace · Orbit · Biomni")
            for x, (head, sub) in zip((32.5, 61, 91), stages):
                _label(ax, x, base+4.35, head, INK if top else NAVY, 5.75, True)
                _label(ax, x, base+1.65, sub, size=4.85)
            draw_badge(ax, 114, base+8.9, not top, 2.75)
            _label(ax, 119, base+10.55, result[0], ink, 6.2, True, "left")
            for i, line in enumerate(result[1:]):
                _label(ax, 119, base+7.25-3*i, line, RUST if top else SAGE,
                       5.35, False, "left")


def render_fig2_v2_panel_a(ax, w_mm: float = 156.8, h_mm: float = 29.0) -> None:
    """Bespoke polymorphic Lean 4.36.0 kernel splitter uniting 3 RCD + 5 orthogonal disciplines (zero PPT boxes)."""
    with _panel(ax, w_mm, h_mm, 29.):
        # Soft Swiss background wash for left kernel core only (no border!)
        _rect(ax, 0.5, 0.4, 70.7, 28.2, BG_SOFT, 0)
        _path(ax, [(0.5, 0.4), (0.5, 28.6)], NAVY, 1.4, z=2)

        # Left inlet: SHA-256 corpus stack -> Polymorphic Lean 4 proof vault
        draw_doc_stack(ax, 11.2, 16.5, "hash", 1.35)
        _label(ax, 11.2, 7.6, "8-field IR", NAVY, 5.4, True)
        _label(ax, 11.2, 4.6, "14,906 texts", MUTED, 4.85)

        # Ribbon into bespoke polymorphic proof vault
        for dy, col in ((1.8, TEAL), (0.0, NAVY), (-1.8, SAGE)):
            _ribbon(ax, 15.8, 16.5+dy, 1.1, 31.8, 16.5+dy*1.05, .85, TEAL_LT if dy >= 0 else SAGE_LT)
            draw_flow_curve(ax, (15.8, 16.5+dy), (31.0, 16.5+dy*1.05), col, tip="arrow", lw=.65)

        # Polymorphic Proof Vault (adapted cutaway with 2 verified algebraic rails)
        vx, vy = 45.2, 16.5
        wall = [(-13.0, -4.4), (-11.0, -6.2), (11.0, -6.2), (13.0, -4.4),
                (13.0, 4.4), (11.0, 6.2), (-11.0, 6.2), (-13.0, 4.4)]
        _poly(ax, [(vx+a, vy+b) for a, b in wall], NAVY)
        for s in (-1, 1):
            _poly(ax, [(vx-1.7, vy+s*6.5), (vx+1.7, vy+s*6.5),
                       (vx+1.0, vy+s*4.6), (vx-1.0, vy+s*4.6)], TEAL_MID, _WHITE, .55, z=5)
            yy = vy + 2.15*s
            _rect(ax, vx-13.05, yy-1.55, 26.1, 3.1, BG_SOFT, 5)
            _path(ax, [(vx-13.0, yy), (vx-10.4, yy)], TEAL if s > 0 else SAGE, .85, z=6)
            _label(ax, vx-9.6, yy, "Reflection & veto" if s > 0 else "Route isolation", NAVY, 4.95, True, "left")
            _path(ax, [(vx+7.2, yy), (vx+13.0, yy)], SAGE, .85, z=6)
            draw_badge(ax, vx+9.9, yy, r=1.18)

        _label(ax, vx, 26.2, "BioEpistemicKernel + FerroKernel", NAVY, 5.7, True)
        _label(ax, vx, 7.2, "Lean 4.36.0 · 42 verified theorems", TEAL, 5.2, True)
        _label(ax, vx, 4.2, "0 sorryAx · 0 custom axioms · fail-closed CLI", MUTED, 4.75)

        # Right side: Two borderless horizontal tracks fed by graceful Bezier streams
        # Upper track: Legacy RCD Bridge (3 disciplines)
        _rect(ax, 78.5, 16.0, 78.0, 12.6, "#F3F8FA", 0)
        _path(ax, [(78.5, 16.0), (78.5, 28.6)], TEAL, 1.15, z=2)
        _ribbon(ax, 58.3, 18.65, 2.6, 78.5, 22.3, 2.2, TEAL_LT)
        draw_flow_curve(ax, (58.3, 18.65), (77.6, 22.3), TEAL, tip="arrow", lw=.9)
        _label(ax, 81.2, 26.3, "Legacy RCD Bridge (Thms B7–B8 · 14,306 records)", NAVY, 5.35, True, "left")
        rcd_nodes = ((84.5, "Ferroptosis (F)", "12,383 · 898 paths", TEAL),
                     (111.0, "Cuproptosis (C)", "1,447 · 109→77", TEAL_MID),
                     (136.5, "Disulfidptosis (D)", "476 · role-blind", PLUM))
        for nx, nm, sub, col in rcd_nodes:
            _dot(ax, nx, 21.0, 1.55, _WHITE, col, .95, z=6)
            _dot(ax, nx, 21.0, .85, col, z=7)
            _label(ax, nx+2.7, 22.1, nm, INK, 4.95, True, "left")
            _label(ax, nx+2.7, 19.3, sub, MUTED, 4.45, False, "left")

        # Lower track: Polymorphic Non-RCD Transfer (5 orthogonal disciplines as crisp circular medallions)
        _rect(ax, 78.5, 0.4, 78.0, 14.2, "#F4F9F6", 0)
        _path(ax, [(78.5, 0.4), (78.5, 14.6)], SAGE, 1.15, z=2)
        _ribbon(ax, 58.3, 14.35, 2.6, 78.5, 7.5, 2.2, SAGE_LT)
        draw_flow_curve(ax, (58.3, 14.35), (77.6, 7.5), SAGE, tip="arrow", lw=.9)
        _label(ax, 81.2, 12.6, "Polymorphic Non-RCD Transfer (600 full texts + 100 Exp. 4 cards)", NAVY, 5.25, True, "left")
        non_rcd = (("AUTO", "Flux contrast", TEAL_MID),
                   ("ICB", "Isotype + eff.", NAVY),
                   ("SEN", "Arrest + sel.", RUST_MID),
                   ("LLPS", "Route isol.", SAGE),
                   ("MICRO", "FMT + cage", AMBER))
        xs_m = [87.0 + i*15.2 for i in range(5)]
        _path(ax, [(xs_m[0], 7.4), (xs_m[-1], 7.4)], SLATE_LT, .65, z=2)
        for mx, (code, sub, col) in zip(xs_m, non_rcd):
            _dot(ax, mx, 7.4, 2.25, _WHITE, col, .95, z=6)
            _dot(ax, mx, 7.4, 1.35, col, z=7)
            _label(ax, mx, 3.6, code, NAVY, 4.85, True)
            _label(ax, mx, 1.55, sub, MUTED, 4.2)


def render_fig5_v2_panel_a(ax, w_mm: float = 156.8, h_mm: float = 21.5,
                           n_e4_models: int = 6, total_calls: int = 5974) -> None:
    """Three-lane bespoke vector protocol uniting Exp. 1, Exp. 3, and Exp. 4 (v14.2: full 156.8mm width, 5 distinct arms, zero redundant footer)."""
    with _panel(ax, w_mm, h_mm, 21.5):
        # Ultra-light lane backdrop bands filling full 0..156.8 mm width!
        _rect(ax, 0.0, 0.4, 50.6, 20.8, "#F7F9FB", z=0)
        _rect(ax, 52.6, 0.4, 51.4, 20.8, "#FAF8FC", z=0)
        _rect(ax, 106.0, 0.4, 50.8, 20.8, "#F4FAF7", z=0)
        for xdiv in (51.6, 105.0):
            _path(ax, [(xdiv, 0.4), (xdiv, 21.2)], SLATE_LT, .75)

        # --- Lane 1: Exp. 1 ---
        _label(ax, 1.4, 19.6, "Exp. 1 · Long-horizon paths (n = 60)", NAVY, 5.7, True, "left")
        for yy, col, dash in ((13.8, TEAL, False), (10.2, AMBER, True), (6.6, SLATE, True)):
            _dot(ax, 2.8, yy, .68, _WHITE, col, .8, z=6)
            _dot(ax, 7.2, yy, .68, col, _WHITE, .4, z=6)
            _path(ax, [(3.5, yy), (6.5, yy)], col, .85, dashed=dash, z=4)
            draw_flow_curve(ax, (7.9, yy), (13.2, 10.2), col, dashed=dash, lw=.75)
        draw_model_chip(ax, 17.5, 12.8, "chat", r=1.45)
        draw_model_chip(ax, 17.5, 7.6, "CoT", r=1.45)
        for yy, col in ((12.8, TEAL), (7.6, AMBER)):
            draw_flow_curve(ax, (13.2, 10.2), (15.8, yy), col, lw=.78)
            draw_flow_curve(ax, (19.2, yy), (23.8, 10.2), col, lw=.78)
        draw_flow_curve(ax, (23.8, 10.2), (29.2, 14.0), RUST, dashed=True, tip="arrow", lw=.85)
        draw_badge(ax, 31.3, 14.2, passed=False, r=1.35)
        _label(ax, 33.4, 14.2, "M1 traps", RUST, 5.2, True, "left")
        draw_flow_curve(ax, (23.8, 10.2), (30.5, 7.0), NAVY, lw=.95)
        _valve(ax, 33.8, 7.0, scale=0.95)
        draw_flow_curve(ax, (36.8, 7.0), (43.5, 7.0), SAGE, tip="arrow", lw=.95)
        draw_badge(ax, 46.2, 7.0, r=1.95)
        _label(ax, 25.3, 2.2, "M1 45–58 → M2b / Ref 60/60", MUTED, 5.1)

        # --- Lane 2: Exp. 3 ---
        _label(ax, 54.0, 19.6, "Exp. 3 · Disclosure factorial (n = 68)", PLUM, 5.7, True, "left")
        x0 = 54.0
        for n, col in ((30, TEAL), (30, AMBER), (8, RUST)):
            w = 12.6*n/68
            _poly(ax, [(x0, 9.0), (x0+w-.25, 9.0), (x0+w-.25, 11.8), (x0, 11.8)], col, _WHITE, .35, z=4)
            x0 += w
        _label(ax, 60.3, 14.0, "30 I | 30 C | 8 Q", PLUM, 5.15, True)
        _label(ax, 60.3, 6.4, "5 exploits = 0/68", MUTED, 4.95)
        draw_flow_curve(ax, (67.0, 10.4), (69.6, 10.4), PLUM, tip="arrow", lw=.8)
        for i, (r_lbl, y_r) in enumerate((("Maj", 13.0), ("Full", 8.2))):
            _label(ax, 72.3, y_r, r_lbl, MUTED, 4.95, True, "right")
            for j in range(2):
                k = 2*i + j
                cx = 76.9 + j*7.4
                tint = (RUST_LT, AMBER_LT, PLUM_LT, SAGE_LT)[k]
                ec = (RUST, AMBER, PLUM, SAGE)[k]
                _poly(ax, [(cx-3.1, y_r-1.65), (cx+3.1, y_r-1.65), (cx+3.1, y_r+1.65), (cx-3.1, y_r+1.65)], tint, ec, .55, z=3)
                _label(ax, cx, y_r, f"C{k+1}", INK, 5.15, True)
        draw_flow_curve(ax, (87.8, 8.2), (91.4, 8.2), NAVY, lw=.9)
        _valve(ax, 94.2, 8.2, scale=0.92)
        draw_flow_curve(ax, (97.0, 8.2), (99.6, 8.2), SAGE, tip="arrow", lw=.9)
        draw_badge(ax, 101.8, 8.2, r=1.85)
        _label(ax, 78.3, 2.2, "Action: C1 44–60% → C2–C4 100%", MUTED, 5.05)

        # --- Lane 3: Exp. 4 (5 distinct arms: U, P, G, S, W!) ---
        _label(ax, 107.4, 19.6, "Exp. 4 · 5-domain twin cards (n = 100)", SAGE, 5.7, True, "left")
        for dy, col, tint, tag in ((2.9, TEAL, TEAL_LT, "A"), (-2.9, RUST, RUST_LT, "B")):
            cy = 10.5 + dy
            pts = [(107.6, cy-2.0), (114.8, cy-2.0), (114.8, cy+1.0), (113.6, cy+2.0), (107.6, cy+2.0)]
            _poly(ax, pts, _WHITE, col, .7, z=3)
            _poly(ax, [(113.6, cy+2.0), (113.6, cy+1.0), (114.8, cy+1.0)], tint, col, .5, z=4)
            _path(ax, [(108.4, cy+1.0), (112.5, cy+1.0)], SLATE_LT, .8, z=5)
            _rect(ax, 108.3, cy-0.35, 5.2, 0.8, tint, z=4)
            _path(ax, [(108.5, cy+0.05), (113.2, cy+0.05)], col, .95, z=5)
            _path(ax, [(108.4, cy-1.05), (111.9, cy-1.05)], SLATE_LT, .8, z=5)
            _label(ax, 115.9, cy, tag, col, 5.1, True, "left")
            draw_flow_curve(ax, (117.4, cy), (121.0, 10.5), col, lw=.78)
        _dot(ax, 121.6, 10.5, .82, _WHITE, NAVY, .85, z=6)
        for dy, col, arm in ((4.8, RUST, "U"), (2.4, AMBER, "P"), (0.0, SLATE, "G"), (-2.4, PLUM, "S"), (-4.8, TEAL, "W")):
            draw_flow_curve(ax, (122.4, 10.5), (129.0, 10.5+dy), col, lw=.75)
            _label(ax, 131.8, 10.5+dy, arm, col, 5.05, True)
            draw_flow_curve(ax, (134.5, 10.5+dy), (141.0, 10.5), col, lw=.7)
        _valve(ax, 144.2, 10.5, scale=0.92)
        draw_flow_curve(ax, (147.2, 10.5), (151.4, 10.5), SAGE, tip="arrow", lw=.95)
        draw_badge(ax, 154.0, 10.5, r=1.9)
        _label(ax, 131.4, 2.2, f"40 flips + 10 inv · {n_e4_models} models", MUTED, 5.1)


def render_fig1_v3_panel_a(ax, w_mm: float = 156.8, h_mm: float = 32.0) -> None:
    """Codex-spec worked-example schematic: three-tier Lean verification & multi-hop composition (zero PPT ads)."""
    with _panel(ax, w_mm, h_mm, 32.):
        # Subtle vertical dividers separating the 3 conceptual stages + worked path survival strip
        for xd in (44.0, 108.5):
            _path(ax, [(xd, 2.2), (xd, 30.2)], GRID, .65)

        # Stage 1 (0..42 mm): Source extraction & 3-tier formal layers
        _label(ax, 1.0, 29.8, "1. Primary literature & 3-tier Lean stack", NAVY, 5.4, True, "left")
        draw_doc_stack(ax, 9.5, 16.5, "quote", 1.15)
        tiers = ((24.0, "L1 · Study controls", "BioEpistemic (19)", TEAL),
                 (16.5, "L2 · Evidence lattice", "FerroKernel (23)", NAVY),
                 (9.0,  "L3 · Mech. deduction", "BioMechLogic (12)", PLUM))
        for ty, ttl, sub, col in tiers:
            draw_flow_curve(ax, (13.8, 16.5), (18.2, ty), col, lw=.75)
            _dot(ax, 19.2, ty, .9, col, _WHITE, .45, z=6)
            _label(ax, 21.3, ty + 1.0, ttl, col, 4.75, True, "left")
            _label(ax, 21.3, ty - 1.35, sub, MUTED, 4.3, False, "left")
        _label(ax, 1.0, 2.8, "54 verified theorems · 8 disciplines", MUTED, 4.5, False, "left")

        # Stage 2 (46..106.5 mm): Worked concrete multi-hop example (same node/edge grammar as Fig 4D!)
        _label(ax, 46.5, 29.8, "2. Worked example: reliable nodes, unverified edge", NAVY, 5.4, True, "left")
        # Three nodes: SLC7A11 (Grade I) --[labs=5, iv=0]--> GPX4 (Grade I) --[effect]--> FERROPTOSIS (Core)
        y_n = 18.8
        n_specs = ((54.0, "SLC7A11", "Grade I", TEAL, TEAL_LT),
                   (76.5, "GPX4", "Grade I", TEAL, TEAL_LT),
                   (99.0, "Ferroptosis", "Core", NAVY, SLATE_LT))
        # Edge 1 (weak: dashed amber, labs=5, iv=0)
        draw_flow_curve(ax, (57.6, y_n), (72.6, y_n), AMBER, dashed=True, tip="arrow", lw=1.0)
        _label(ax, 65.2, y_n + 3.2, "labs = 5, iv = 0", RUST, 4.6, True)
        _label(ax, 65.2, y_n - 3.0, "Edge grade II", MUTED, 4.35)
        # Edge 2 (effect: solid teal)
        draw_flow_curve(ax, (80.1, y_n), (95.0, y_n), TEAL, tip="bar", lw=1.0)
        _label(ax, 87.6, y_n + 3.2, "Effect edge", TEAL, 4.55, True)
        for nx, nm, gr, ec, fc in n_specs:
            _dot(ax, nx, y_n, 2.9, fc, ec, .9, z=6)
            _label(ax, nx, y_n, gr.split()[-1], ec, 4.5, True)
            _label(ax, nx, y_n - 5.1, nm, INK, 4.85, True)
        # Two evaluation outcomes cleanly contrasted below the worked chain
        _path(ax, [(46.5, 9.6), (106.5, 9.6)], GRID, .5)
        _label(ax, 46.5, 6.7, "Node-only bound:", MUTED, 4.6, True, "left")
        _label(ax, 69.5, 6.7, "Grade I  (ignores iv = 0 edge)", INK, 4.55, False, "left")
        _label(ax, 46.5, 3.0, "Joint Lean policy:", NAVY, 4.6, True, "left")
        _label(ax, 69.5, 3.0, "Downgrade II  (flags iv = 0 edge)", RUST, 4.55, True, "left")

        # Stage 3 (111..156 mm): Genuine mini path-survival table (Node-only I vs Joint I across 1-3 hops)
        _label(ax, 111.0, 29.8, "3. Multi-hop survival (n = 898)", NAVY, 5.4, True, "left")
        _path(ax, [(111.0, 24.4), (155.8, 24.4)], INK, .55)
        _label(ax, 111.5, 26.0, "Hops", MUTED, 4.55, True, "left")
        _label(ax, 134.0, 26.0, "Node I", TEAL, 4.55, True, "right")
        _label(ax, 155.5, 26.0, "Joint I", RUST, 4.55, True, "right")
        rows_s3 = (("1-hop", "36.6%", "31.0%", 36.6, 31.0),
                   ("2-hop", "13.9%", "1.4%",  13.9, 1.4),
                   ("3-hop", "7.5%",  "0.0%",  7.5,  0.0))
        for i, (hp, s_n, s_j, vn, vj) in enumerate(rows_s3):
            ry = 20.6 - i * 6.0
            _label(ax, 111.5, ry + 0.8, hp, INK, 4.7, True, "left")
            _label(ax, 134.0, ry + 0.8, s_n, TEAL, 4.7, False, "right")
            _label(ax, 155.5, ry + 0.8, s_j, RUST if vj < 5 else INK, 4.75, True, "right")
            # Mini paired proportional bars right underneath
            _rect(ax, 111.5, ry - 2.0, 44.0 * vn / 40.0, 0.9, TEAL_LT, 2)
            _rect(ax, 111.5, ry - 3.1, max(0.7, 44.0 * vj / 40.0), 0.9, RUST if vj < 5 else TEAL, 3)
        _label(ax, 111.5, 2.8, "40.4% of 3-hop paths hit C/Q", MUTED, 4.45, False, "left")


def render_fig2_v3_panel_a(ax, w_mm: float = 156.8, h_mm: float = 31.0) -> None:
    """Codex-spec polymorphic worked example + domain instantiation matrix (zero decorative rings)."""
    with _panel(ax, w_mm, h_mm, 31.):
        _path(ax, [(73.5, 1.5), (73.5, 29.8)], GRID, .65)

        # Left half (0..71 mm): One concrete worked polymorphic evaluation flow (LLPS route isolation)
        _label(ax, 1.0, 29.2, "Polymorphic evaluation rule (worked LLPS example)", NAVY, 5.35, True, "left")
        # Two scoped evidence routes entering RouteSpec evaluator
        _label(ax, 1.0, 22.8, "Route 1 (aliphatic)", MUTED, 4.5, True, "left")
        _label(ax, 1.0, 19.9, "1,6-HD + 2,5-HD trap", RUST, 4.4, False, "left")
        draw_flow_curve(ax, (28.5, 21.4), (42.5, 21.4), RUST, dashed=True, tip="bar", lw=.9)
        _label(ax, 35.5, 23.6, "Invalidated", RUST, 4.25, True)

        _label(ax, 1.0, 13.4, "Route 2 (endogenous)", NAVY, 4.5, True, "left")
        _label(ax, 1.0, 10.5, "SOF mutant + rescue", TEAL, 4.4, False, "left")
        draw_flow_curve(ax, (28.5, 12.0), (42.5, 12.0), TEAL, tip="arrow", lw=.95)
        _label(ax, 35.5, 14.2, "Isolated & valid", TEAL, 4.25, True)

        # Compact algebraic policy operator box (hairline only, no chunky dark block)
        _poly(ax, [(43.5, 8.2), (56.5, 8.2), (56.5, 24.8), (43.5, 24.8)], BG_SOFT, NAVY, .7, z=3)
        _label(ax, 50.0, 19.6, "evalSupport", NAVY, 4.75, True)
        _label(ax, 50.0, 15.8, "role-blind", MUTED, 4.35)
        _label(ax, 50.0, 12.2, "strict / rel.", TEAL, 4.35, True)

        draw_flow_curve(ax, (56.5, 16.5), (62.5, 16.5), SAGE, tip="arrow", lw=.95)
        _label(ax, 63.5, 18.2, "Strict", SAGE, 4.8, True, "left")
        _label(ax, 63.5, 14.8, "pass", SAGE, 4.8, True, "left")

        # Narrow lower bridge strip showing Legacy RCD equivalence
        _path(ax, [(1.0, 5.8), (71.5, 5.8)], GRID, .5)
        _label(ax, 1.0, 3.2, "Legacy RCD bridge (F · C · D; 14,306 records):", NAVY, 4.5, True, "left")
        _label(ax, 71.5, 3.2, "exact equivalence proved", TEAL, 4.45, True, "right")

        # Right half (76..156.5 mm): Domain instantiation matrix (5 orthogonal non-RCD disciplines)
        _label(ax, 76.0, 29.2, "Domain instantiation of common kernel operations", NAVY, 5.35, True, "left")
        _path(ax, [(76.0, 25.2), (156.2, 25.2)], INK, .55)
        _label(ax, 76.5, 26.6, "Field", MUTED, 4.45, True, "left")
        _label(ax, 89.5, 26.6, "Strict requirement", MUTED, 4.45, True, "left")
        _label(ax, 130.0, 26.6, "Invalidator / defeater", MUTED, 4.45, True, "left")
        mat_rows = (
            ("LLPS",  "Endog. biophysics or SOF mut.", "Route-scoped 1,6/2,5-HD", SAGE),
            ("AUTO",  "Flux blockade contrast + gen.",  "Static LC3-II / 3-MA trap", TEAL_MID),
            ("ICB",   "In vivo efficacy + isotype + eff.", "No immune mediation", NAVY),
            ("SEN",   "Arrest + p16/p21 + selectivity", "Reversible macrophage", RUST_MID),
            ("MICRO", "FMT/GF transfer + multi-cage",   "Single-cage / dead pheno.", AMBER),
        )
        for i, (dm, req, inv, col) in enumerate(mat_rows):
            ry = 22.1 - i * 4.6
            if i % 2 == 1:
                _rect(ax, 76.0, ry - 2.1, 80.2, 4.2, BG_SOFT, 0)
            _dot(ax, 78.2, ry, 0.85, col, z=4)
            _label(ax, 80.4, ry, dm, INK, 4.55, True, "left")
            _label(ax, 89.5, ry, req, INK, 4.35, False, "left")
            _label(ax, 130.0, ry, inv, MUTED, 4.25, False, "left")
        _path(ax, [(76.0, 1.3), (156.2, 1.3)], GRID, .5)


def render_fig5_v3_panel_a(ax, w_mm: float = 156.8, h_mm: float = 27.5,
                           n_e4_models: int = 4, n_e4_calls: int = 2000) -> None:
    """Codex-spec 3-experiment design schematic showing distinct experimental questions (zero repeated valves)."""
    with _panel(ax, w_mm, h_mm, 27.5):
        for xdiv in (51.5, 104.0):
            _path(ax, [(xdiv, 2.0), (xdiv, 26.5)], GRID, .65)

        # Lane 1: Exp. 1 — Pathway composition (weak-edge example -> M1 vs M2a/b vs Compiled)
        _label(ax, 1.0, 25.5, "Exp. 1 · Pathway composition (n = 60)", NAVY, 5.25, True, "left")
        _dot(ax, 4.2, 18.2, 1.4, TEAL_LT, TEAL, .8, z=5)
        _dot(ax, 17.0, 18.2, 1.4, TEAL_LT, TEAL, .8, z=5)
        _dot(ax, 29.8, 18.2, 1.4, SLATE_LT, NAVY, .8, z=5)
        draw_flow_curve(ax, (5.8, 18.2), (15.3, 18.2), AMBER, dashed=True, tip="arrow", lw=.9)
        draw_flow_curve(ax, (18.6, 18.2), (28.1, 18.2), TEAL, tip="arrow", lw=.9)
        _label(ax, 10.6, 20.8, "iv = 0", RUST, 4.3, True)
        _label(ax, 17.0, 14.5, "6 models × 3 arms (M1, M2a, M2b)", MUTED, 4.35)
        _path(ax, [(1.0, 11.2), (49.5, 11.2)], GRID, .45)
        _label(ax, 1.0, 8.2, "Question:", INK, 4.4, True, "left")
        _label(ax, 13.8, 8.2, "Do models enforce joint edge cutoffs?", MUTED, 4.3, False, "left")
        _label(ax, 1.0, 4.2, "Repair:", INK, 4.4, True, "left")
        _label(ax, 13.8, 4.2, "Paired generic vs Lean locus witness", TEAL, 4.3, True, "left")

        # Lane 2: Exp. 3 — Explicit 2x2 Disclosure Factorial + Separated C5 Reference
        _label(ax, 54.0, 25.5, "Exp. 3 · Disclosure factorial (n = 68)", PLUM, 5.25, True, "left")
        _label(ax, 69.5, 21.8, "Adv OFF", MUTED, 4.2, True)
        _label(ax, 81.5, 21.8, "Adv ON", MUTED, 4.2, True)
        _label(ax, 61.5, 17.6, "Maj", INK, 4.35, True, "right")
        _label(ax, 61.5, 12.6, "Full", INK, 4.35, True, "right")
        for r_i, ry in enumerate((17.6, 12.6)):
            for c_i, cx in enumerate((69.5, 81.5)):
                k = r_i * 2 + c_i
                tint = (RUST_LT, AMBER_LT, PLUM_LT, SAGE_LT)[k]
                _rect(ax, cx - 5.2, ry - 2.0, 10.4, 4.0, tint, 1)
                _label(ax, cx, ry, f"C{k+1}", INK, 4.6, True)
        draw_flow_curve(ax, (87.4, 12.6), (92.0, 12.6), NAVY, tip="arrow", lw=.85)
        _rect(ax, 92.8, 10.6, 9.2, 4.0, BG_SOFT, 1)
        _path(ax, [(92.8, 10.6), (92.8, 14.6)], NAVY, 1.0, z=2)
        _label(ax, 97.4, 12.6, "C5", NAVY, 4.65, True)
        _label(ax, 54.0, 7.6, "30 Grade I · 30 Grade C · 8 Grade Q", MUTED, 4.3, False, "left")
        _label(ax, 54.0, 4.0, "Separates disclosure vs policy gating", PLUM, 4.3, True, "left")

        # Lane 3: Exp. 4 — Independent Branching Counterfactuals (G, S, W separated!)
        _label(ax, 106.5, 25.5, f"Exp. 4 · Counterfactual cards ({n_e4_models} mod.)", SAGE, 5.25, True, "left")
        # U -> P -> 3 distinct parallel branches G, S, W
        _rect(ax, 107.0, 14.8, 7.2, 3.8, RUST_LT, 1)
        _label(ax, 110.6, 16.7, "U", RUST, 4.7, True)
        _rect(ax, 118.0, 14.8, 7.2, 3.8, AMBER_LT, 1)
        _label(ax, 121.6, 16.7, "P", INK, 4.7, True)
        _label(ax, 116.1, 16.7, "|", MUTED, 4.4)
        for dy, arm, desc, col in ((4.2, "G", "neutral", SLATE), (0.0, "S", "decoy", PLUM), (-4.2, "W", "pointer", TEAL)):
            draw_flow_curve(ax, (125.4, 16.7), (133.5, 16.7 + dy), col, tip="arrow", lw=.85)
            _label(ax, 135.2, 16.7 + dy, f"{arm} ({desc})", col, 4.4, True, "left")
        _label(ax, 106.5, 7.6, f"40 flips + 10 inv · {n_e4_calls:,} completed calls", MUTED, 4.3, False, "left")
        _label(ax, 106.5, 4.0, "Independent 1-turn forks off frozen P", SAGE, 4.3, True, "left")


def render_fig1_v15_panel_a(ax, w_mm: float = 156.8, h_mm: float = 30.0) -> None:
    """v15 Figure 1 Panel a: Layer 1 vs Layer 2 architecture (left) + Tier 1 route-scoped LLPS valve (right)."""
    with _panel(ax, w_mm, h_mm, 30.0):
        # Vertical separator between Architecture (0..78) and Route-Scoped Valve (81..156.8)
        _path(ax, [(79.4, 1.4), (79.4, 29.0)], GRID, 0.7)

        # ---- LEFT HALF (0..78 mm): Dual-Track Layer 2 vs Layer 1 ----
        _label(ax, 0.8, 28.6, "Upstream executable policy layer vs. execution provenance", NAVY, 5.15, True, "left")
        # Top track: Layer 2 (Execution Provenance)
        _rect(ax, 0.8, 16.0, 76.8, 10.2, "#F4F6F9", 0)
        _label(ax, 2.2, 24.4, "Layer 2 · Execution provenance (code & workflow)", MUTED, 4.45, True, "left")
        draw_doc_stack(ax, 7.6, 19.6, mode="missing", scale=0.72)
        draw_flow_curve(ax, (12.2, 19.8), (19.6, 19.8), SLATE, tip="arrow", lw=0.85)
        draw_prov_container(ax, 27.6, 19.8)
        draw_flow_curve(ax, (35.4, 19.8), (44.0, 19.8), SLATE, tip="arrow", lw=0.85)
        draw_badge(ax, 47.2, 19.8, passed=True, r=1.85)
        _label(ax, 51.0, 20.9, "Script runs", INK, 4.4, True, "left")
        _label(ax, 51.0, 18.0, "Premises unaudited", RUST, 4.25, False, "left")

        # Bottom track: Layer 1 (Upstream Lean 4 Executable Policy Kernel)
        _rect(ax, 0.8, 1.8, 76.8, 12.6, "#EFF7F5", 0)
        _label(ax, 2.2, 12.7, "Layer 1 · Upstream executable evidence policies (Lean 4.36.0)", TEAL, 4.45, True, "left")
        draw_doc_stack(ax, 7.6, 6.8, mode="quote", scale=0.78)
        _label(ax, 7.6, 2.9, "XML quotes", MUTED, 4.0)
        draw_flow_curve(ax, (12.2, 7.4), (21.2, 7.4), TEAL, tip="arrow", lw=0.95)
        draw_logic_lock_gate(ax, 28.0, 7.4)
        _label(ax, 28.0, 2.9, "Lean 4 kernel", NAVY, 4.1, True)
        draw_flow_curve(ax, (35.2, 7.4), (44.0, 7.4), TEAL, tip="arrow", lw=0.95)
        draw_badge(ax, 47.2, 7.4, passed=True, r=1.85)
        _label(ax, 51.0, 8.6, "Auditable contract", NAVY, 4.45, True, "left")
        _label(ax, 51.0, 5.4, "8 fields · 14,639 works", MUTED, 4.2, False, "left")

        # ---- RIGHT HALF (81..156.8 mm): Tier 1 Route-Scoped Invalidation (LLPS example) ----
        _label(ax, 81.2, 28.6, "Tier 1 · Route-scoped invalidation (worked LLPS rule)", NAVY, 5.15, True, "left")
        # Route 1 lane (invalidated locally by 2,5-HD)
        _rect(ax, 81.2, 16.0, 52.8, 10.2, "#FDF5F3", 0)
        _label(ax, 82.6, 24.4, "Route 1 (LLPS_R2): 1,6-HD + 2,5-HD eq.", RUST, 4.35, True, "left")
        _dot(ax, 86.2, 19.6, 1.55, RUST_LT, RUST, 0.75, z=5)
        draw_flow_curve(ax, (88.1, 19.6), (98.5, 19.6), RUST_MID, tip="arrow", lw=0.85)
        _dot(ax, 100.8, 19.6, 1.55, _WHITE, RUST, 0.75, z=5)
        draw_flow_curve(ax, (102.7, 19.6), (116.5, 19.6), RUST, dashed=True, tip="bar", lw=0.9)
        _label(ax, 109.6, 21.5, "Local veto", RUST, 4.1, True)
        draw_badge(ax, 128.8, 19.6, passed=False, r=1.75)

        # Route 2 lane (isolated & passing)
        _rect(ax, 81.2, 4.2, 52.8, 10.2, "#F0F7F4", 0)
        _label(ax, 82.6, 12.6, "Route 2 (LLPS_R3): SOF mutant + rescue", TEAL, 4.35, True, "left")
        _dot(ax, 86.2, 7.9, 1.55, TEAL_LT, TEAL, 0.75, z=5)
        draw_flow_curve(ax, (88.1, 7.9), (98.5, 7.9), TEAL, tip="arrow", lw=0.9)
        _dot(ax, 100.8, 7.9, 1.55, SAGE_LT, SAGE, 0.75, z=5)
        draw_flow_curve(ax, (102.7, 7.9), (125.8, 7.9), SAGE, tip="arrow", lw=1.0)
        _label(ax, 113.5, 9.8, "Isolated & valid", TEAL, 4.1, True)
        draw_badge(ax, 128.8, 7.9, passed=True, r=1.75)

        # Right-hand OR / Global defeater output valve
        draw_flow_curve(ax, (131.0, 19.6), (138.2, 15.2), SLATE_LT, dashed=True, lw=0.75)
        draw_flow_curve(ax, (131.0, 7.9), (138.2, 12.5), SAGE, tip="arrow", lw=1.05)
        _poly(ax, [(139.0, 8.2), (156.2, 8.2), (156.2, 20.0), (139.0, 20.0)], BG_SOFT, NAVY, 0.75, z=3)
        _label(ax, 147.6, 17.2, "evalSupport", NAVY, 4.45, True)
        _label(ax, 147.6, 13.7, "role-blind", MUTED, 4.15)
        _label(ax, 147.6, 10.3, "Strict pass", SAGE, 4.45, True)
        _label(ax, 81.2, 1.9, "Ablating in vitro LLPS_R1: 58.8% → 3.5% (47/50 purified)", MUTED, 4.15, False, "left")


def render_fig3_v15_multihop_panel_a(ax, w_mm: float = 156.8, h_mm: float = 30.0) -> None:
    """v15 Figure 3 Panel a: Tier 2 two-edge repair (left) + Tier 3 XOR double-cancellation (right)."""
    with _panel(ax, w_mm, h_mm, 30.0):
        _path(ax, [(78.2, 1.4), (78.2, 29.0)], GRID, 0.7)

        # ---- LEFT HALF (0..77 mm): Multi-hop Bottleneck & Two-Edge Counterfactual Repair ----
        _label(ax, 0.8, 28.5, "Tier 2 · Joint edge gating & two-link minimal repair", NAVY, 5.15, True, "left")
        _rect(ax, 0.8, 12.2, 75.8, 14.2, "#F6F9FC", 0)
        y_n = 19.8
        nodes_l = ((9.5, "GSK3B", "I", TEAL, TEAL_LT),
                   (29.0, "NFE2L2", "I", TEAL, TEAL_LT),
                   (48.5, "SLC7A11", "I", TEAL, TEAL_LT),
                   (68.0, "GPX4", "I", NAVY, SLATE_LT))
        # Edge 1 (iv=0, amber dashed)
        draw_flow_curve(ax, (12.8, y_n), (25.5, y_n), RUST, dashed=True, tip="bar", lw=1.0)
        _label(ax, 19.2, y_n + 3.2, "iv = 0", RUST, 4.35, True)
        # Edge 2 (ok, teal solid)
        draw_flow_curve(ax, (32.3, y_n), (45.0, y_n), TEAL, tip="arrow", lw=1.0)
        _label(ax, 38.7, y_n + 3.2, "in vivo", TEAL, 4.25, True)
        # Edge 3 (iv=0, amber dashed)
        draw_flow_curve(ax, (51.8, y_n), (64.5, y_n), RUST, dashed=True, tip="arrow", lw=1.0)
        _label(ax, 58.2, y_n + 3.2, "iv = 0", RUST, 4.35, True)
        for nx, nm, gr, ec, fc in nodes_l:
            _dot(ax, nx, y_n, 2.55, fc, ec, 0.85, z=6)
            _label(ax, nx, y_n, gr, ec, 4.35, True)
            _label(ax, nx, y_n - 4.7, nm, INK, 4.4, True)

        # Bottom summary strip for counterfactual recovery
        _rect(ax, 0.8, 1.8, 36.8, 8.8, "#FDF5F3", 0)
        _label(ax, 2.2, 8.2, "Baseline joint filter:", RUST, 4.3, True, "left")
        _label(ax, 2.2, 4.2, "0 / 146 3-hop paths survive", INK, 4.3, False, "left")
        _rect(ax, 39.2, 1.8, 37.4, 8.8, "#EFF7F5", 0)
        _label(ax, 40.6, 8.2, "Counterfactual 2-link repair:", TEAL, 4.3, True, "left")
        _label(ax, 40.6, 4.2, "Restores 4 / 8 eligible (50%)", NAVY, 4.3, True, "left")

        # ---- RIGHT HALF (80..156.8 mm): Tier 3 Signed Monoid & Endpoint-Invisible Double Cancellation ----
        _label(ax, 80.2, 28.5, "Tier 3 · Endpoint-invisible XOR double cancellation", NAVY, 5.15, True, "left")
        _rect(ax, 80.2, 12.2, 76.0, 14.2, "#FBF7F4", 0)
        nodes_r = ((88.8, "SQSTM1 / DOX", "+", NAVY, SLATE_LT),
                   (110.5, "NFE2L2 hub", "−", AMBER, AMBER_LT),
                   (132.2, "HMOX1 fork", "+", RUST, RUST_LT))
        draw_flow_curve(ax, (92.2, y_n), (107.0, y_n), RUST, dashed=True, tip="arrow", lw=1.0)
        _label(ax, 99.6, y_n + 3.2, "Flip e1 (−1)", RUST, 4.3, True)
        draw_flow_curve(ax, (113.9, y_n), (128.7, y_n), RUST, dashed=True, tip="arrow", lw=1.0)
        _label(ax, 121.3, y_n + 3.2, "Flip e2 (−1)", RUST, 4.3, True)
        for nx, nm, sg, ec, fc in nodes_r:
            _dot(ax, nx, y_n, 2.55, fc, ec, 0.85, z=6)
            _label(ax, nx, y_n, sg, ec, 5.0, True)
            _label(ax, nx, y_n - 4.7, nm, INK, 4.25, True)
        # Endpoint-only vs Stepwise output badges
        draw_flow_curve(ax, (135.2, 20.8), (142.2, 22.4), SAGE, lw=0.85)
        draw_badge(ax, 144.6, 22.8, passed=True, r=1.55)
        _label(ax, 147.0, 22.8, "(−1)×(−1)=+1", MUTED, 3.85, False, "left")
        draw_flow_curve(ax, (135.2, 18.8), (142.2, 16.5), RUST, lw=0.95)
        draw_badge(ax, 144.6, 16.0, passed=False, r=1.55)
        _label(ax, 147.2, 16.0, "XOR caught", RUST, 4.05, True, "left")

        _rect(ax, 80.2, 1.8, 37.0, 8.8, "#F4F6F9", 0)
        _label(ax, 81.6, 8.2, "Endpoint-only check:", MUTED, 4.3, True, "left")
        _label(ax, 81.6, 4.2, "False green light on parity", INK, 4.25, False, "left")
        _rect(ax, 118.8, 1.8, 37.4, 8.8, "#FDF5F3", 0)
        _label(ax, 120.2, 8.2, "Stepwise Lean audit:", RUST, 4.3, True, "left")
        _label(ax, 120.2, 4.2, "Exposes local flips & context", NAVY, 4.25, True, "left")


def render_fig5_v15_triage_panel_a(ax, w_mm: float = 156.8, h_mm: float = 29.0) -> None:
    """v15 Figure 5 Panel a: Claude Conjectures event-list kernel (left) + 3-vendor semantic cliff (right)."""
    with _panel(ax, w_mm, h_mm, 29.0):
        _path(ax, [(78.8, 1.4), (78.8, 28.0)], GRID, 0.7)

        # ---- LEFT HALF (0..77 mm): Prospective Claude Conjectures Event-List Lean Kernel ----
        _label(ax, 0.8, 27.6, "Prospective event-list Lean 4 triage (270 Claude Conjectures)", NAVY, 5.1, True, "left")
        _rect(ax, 0.8, 2.2, 76.2, 23.0, "#F6F9FC", 0)
        draw_doc_stack(ax, 8.0, 15.2, mode="quote", scale=0.92)
        _label(ax, 8.0, 7.6, "270 dossiers", INK, 4.35, True)
        _label(ax, 8.0, 4.4, "0 retracted DOIs", SAGE, 4.15, True)

        draw_flow_curve(ax, (13.4, 15.2), (21.5, 15.2), TEAL, tip="arrow", lw=0.95)
        _poly(ax, [(22.2, 7.8), (47.8, 7.8), (47.8, 22.8), (22.2, 22.8)], _WHITE, NAVY, 0.8, z=3)
        _label(ax, 35.0, 20.1, "ConjectureTriage", NAVY, 4.45, True)
        _label(ax, 35.0, 16.5, "quote-hash dedup", MUTED, 4.15)
        _label(ax, 35.0, 13.1, "pos/neg isolation", MUTED, 4.15)
        _label(ax, 35.0, 9.7, "7 proved laws", TEAL, 4.2, True)

        # Three tier outputs
        tiers_out = ((21.0, "Tier A", "2 (0.7%)", SAGE),
                     (14.0, "Tier B", "134 (49.6%)", AMBER),
                     (7.0,  "Tier C", "134 (49.6%)", RUST))
        for ty, tnm, tct, tcol in tiers_out:
            draw_flow_curve(ax, (48.0, 15.2), (55.5, ty), tcol, tip="arrow", lw=0.9)
            _dot(ax, 57.0, ty, 1.15, tcol, _WHITE, 0.4, z=5)
            _label(ax, 59.4, ty, f"{tnm} · {tct}", tcol if tcol != AMBER else "#8A5305", 4.35, True, "left")

        # ---- RIGHT HALF (81..156.8 mm): Fixed-Kernel 3-Vendor Semantic Boundary Audit ----
        _label(ax, 80.8, 27.6, "Fixed rules, varying upstream extractors (1,470-item audit)", NAVY, 5.1, True, "left")
        _rect(ax, 80.8, 2.2, 75.4, 23.0, "#FBF7F4", 0)
        # Left input: Identical XML + Prompts
        _poly(ax, [(82.2, 9.2), (98.8, 9.2), (98.8, 20.2), (82.2, 20.2)], _WHITE, SLATE, 0.7, z=3)
        _label(ax, 90.5, 16.8, "Identical IR", NAVY, 4.3, True)
        _label(ax, 90.5, 13.5, "& prompts", MUTED, 4.15)
        _label(ax, 90.5, 10.6, "9 domains", TEAL, 4.1, True)

        # Three vendor lanes
        v_lanes = ((20.6, "DeepSeek-1217", "census 1,470", TEAL),
                   (14.2, "Devin SWE-2.1", "census 1,470", NAVY),
                   (7.8,  "GPT-6.3-Astra", "HT n = 100", SAGE))
        for vy, vnm, vsub, vcol in v_lanes:
            draw_flow_curve(ax, (99.0, 14.7), (106.2, vy), vcol, tip="arrow", lw=0.85)
            _dot(ax, 107.6, vy, 1.1, vcol, _WHITE, 0.4, z=5)
            _label(ax, 109.8, vy + 0.85, vnm, INK, 4.3, True, "left")
            _label(ax, 109.8, vy - 1.45, vsub, MUTED, 3.95, False, "left")
            draw_flow_curve(ax, (131.5, vy), (138.0, 14.2), vcol, tip="arrow" if vy == 14.2 else None, lw=0.8)

        # Fixed Lean gate -> Semantic Cliff output
        _poly(ax, [(138.6, 8.2), (155.2, 8.2), (155.2, 20.4), (138.6, 20.4)], _WHITE, RUST, 0.8, z=3)
        _label(ax, 146.9, 17.6, "Fixed Lean", NAVY, 4.3, True)
        _label(ax, 146.9, 14.2, "98.3% RCD", TEAL, 4.2, True)
        _label(ax, 146.9, 10.8, "73.3% Open", RUST, 4.2, True)
        _label(ax, 82.2, 3.8, "Isolates semantic drift without masking it behind prose", MUTED, 4.05, False, "left")


def _check_layout(ax, renderer):
    """Compare untrimmed extents, including stroke widths, in display space."""
    from itertools import combinations

    unit = renderer.points_to_pixels(72 / 25.4)
    bounds = ax.bbox
    errors = []
    if any(abs(size / unit - span) > .001 for size, span in
           ((bounds.width, ax.get_xlim()[1]), (bounds.height, ax.get_ylim()[1]))):
        errors.append("Axes are not at 1:1 mm scale")
    labels = [(t.get_text(), t.get_window_extent(renderer).padded(.1*unit)) for t in ax.texts]
    for name, box in labels:
        if not bounds.contains(*box.min) or not bounds.contains(*box.max):
            errors.append(f"Label outside panel: {name}")
    for (a, box), (b, other) in combinations(labels, 2):
        if box.overlaps(other):
            errors.append(f"Adjacent labels: {a} / {b}")
    for patch in ax.patches:
        path = patch.get_transform().transform_path(patch.get_path())
        stroke = renderer.points_to_pixels(patch.get_linewidth())/2 if patch.get_edgecolor()[3] else 0
        ext = path.get_extents().padded(stroke)
        if not bounds.padded(.001).contains(*ext.min) or not bounds.padded(.001).contains(*ext.max):
            errors.append(f"Artwork outside panel: {ax.transData.inverted().transform_bbox(ext)}")
        for name, box in labels:
            if not ext.overlaps(box):
                continue
            # Text may sit within a tinted lane, cell or node, never over its outline.
            if path.intersects_bbox(box.padded(stroke), filled=False):
                where = ax.transData.inverted().transform_bbox(ext)
                errors.append(f"{name} touches artwork at {where.extents.round(2)} mm")
    return errors


def _preview():
    """Render the four real axes at print scale and fail on layout or font errors."""
    import logging
    import warnings
    from matplotlib import font_manager

    class FontGuard(logging.Handler):
        def emit(self, record):
            raise RuntimeError(record.getMessage())

    panels = ((render_fig1_panel_a, 30.), (render_fig3_panel_a, 28.5),
              (render_fig4_panel_a, 35.), (render_fig5_panel_a, 24.5))
    gap = 5.
    height = sum(h for _, h in panels) + gap*(len(panels)+1)
    output = "/tmp/schematics_preview.png"
    style.apply_nature_rcparams()
    logger = logging.getLogger("matplotlib.font_manager")
    guard = FontGuard(logging.WARNING)
    logger.addHandler(guard)
    fig = plt.figure(figsize=(style.W_IN, height/25.4), dpi=300, facecolor=_WHITE)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            y = height
            errors = []
            for draw, h in panels:
                y -= gap+h
                ax = fig.add_axes([.5 - _WIDTH/(2*style.W_MM), y/height,
                                   _WIDTH/style.W_MM, h/height])
                draw(ax)
                # Reject silent substitution as well as missing-glyph warnings.
                for label in ax.texts:
                    path = font_manager.findfont(label.get_fontproperties(), fallback_to_default=False)
                    face = font_manager.get_font(path)
                    chars = set(label.get_text()) - {"\n"}
                    if face.family_name != "Arial" or not all(face.get_char_index(ord(c)) for c in chars):
                        raise ValueError(f"Arial coverage failed for {label.get_text()!r}")
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            for ax, (draw, _) in zip(fig.axes, panels):
                errors.extend(f"{draw.__name__}: {msg}" for msg in _check_layout(ax, renderer))
            fig.savefig(output, dpi=300)
            if errors:
                raise AssertionError("\n".join(errors))
            print(f"{output} | 164 mm, 300 dpi | {sum(len(ax.texts) for ax in fig.axes)} labels"
                  " | 0 layout errors | 0 font/glyph warnings")
    finally:
        logger.removeHandler(guard)
        plt.close(fig)


if __name__ == "__main__":
    _preview()
