#!/usr/bin/env python3
"""Shared Swiss-Grid Editorial Typography, Palette & Layout Engine for Paper 3 Main Figures 1–6.

Ensures all 6 Main Figures read as ONE unified Nature / Science publication system:
  - Exact 164 mm (6.457 in) 1:1 print width on A4 (1 pt in Matplotlib == 1 pt on paper)
  - Razor-straight figure-coordinate vertical rails for panel letters (A, B, C...) & titles
  - Unified editorial color semantics across all 6 figures
  - Clean hairline schematic primitives (zero PPT rounded cards or drop shadows)
  - Crisp bottom hairline divider & standardized provenance footer
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, PathPatch, Rectangle
from matplotlib.path import Path

# Physical 1:1 A4 placement width (164 mm)
W_MM = 164.0
W_IN = W_MM / 25.4

# Unified Editorial Color Semantics (Paper 3 Visual Language)
NAVY = "#1B3358"      # Machine-checked / Lean 4 / Core Ledger / Gold Standard
TEAL = "#1F5A7A"      # Mechanistic / Valid Primary / Reference (deepseek-chat)
TEAL_MID = "#4E88A8"  # Secondary mechanistic / Grade II
TEAL_LT = "#DCE9F1"   # Soft tint for mechanistic / kept
SAGE = "#2F6F5E"      # Pass / Repaired / Safe origin / Non-tumour
SAGE_LT = "#D9ECE6"   # Soft tint for pass / non-tumour
RUST = "#A63A24"      # Erosion / Contested Grade Q / Unsafe / Failure / Tumour
RUST_MID = "#C96A53"  # Partial / Secondary failure
RUST_LT = "#F2DDD7"   # Soft tint for warning / Grade Q / unsafe
AMBER = "#C27D16"     # Conflict Grade C / Context / deepseek-reasoner / Warning
AMBER_LT = "#F7E7C6"  # Soft tint for conflict / context
PLUM = "#6C4A7E"      # Secondary domain (Disulfidptosis) / Action-Polarity gap
PLUM_LT = "#E6DCEB"   # Soft tint for Disulfidptosis / Nanomaterials
INK = "#1E242B"       # Primary text & axes
MUTED = "#555F69"     # Secondary labels & footnotes
SLATE = "#7A8794"     # Neutral reference / baselines
SLATE_LT = "#D6DCE2"  # Soft neutral fill / composition
GRID = "#E8ECF0"      # Hairline data grid
BG_SOFT = "#F7F9FB"   # Ultra-subtle tint for schematic bands / masked cells

# Unified Editorial Sequential Heatmap Colormap across ALL Main & ED Figures
PAPER3_HEAT_CMAP = LinearSegmentedColormap.from_list(
    "paper3_editorial_seq",
    ["#F7F9FB", "#DCE9F1", "#7BAAC4", "#1F5A7A", "#1B3358"],
)

# Unified Figure-Coordinate Swiss Grid Rails
RAIL_L = 0.022        # Left column panel-letter vertical rail (A, C, E, G)
RAIL_R = 0.515        # Right column panel-letter vertical rail (B, D, F, H)
TITLE_DX = 0.028      # Exact horizontal gap between panel letter and title
FOOT_Y = 0.008        # Exact bottom baseline for provenance footnote
FOOT_RULE_Y = 0.044   # Crisp hairline separator above footnote


def apply_nature_rcparams() -> None:
    plt.rcParams.update({
        "font.family": "Arial",
        "font.size": 6.5,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.55,
        "ytick.major.width": 0.55,
        "xtick.major.size": 2.3,
        "ytick.major.size": 2.3,
        "xtick.major.pad": 2.0,
        "ytick.major.pad": 2.0,
        "axes.labelsize": 7.0,
        "axes.titlesize": 7.0,
        "axes.titleweight": "normal",
        "legend.fontsize": 6.2,
        "pdf.fonttype": 42,
        "mathtext.fontset": "custom",
        "mathtext.rm": "Arial",
        "mathtext.it": "Arial:italic",
        "mathtext.bf": "Arial:bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
    })


def nature_panel(fig, x_rail: float, y_top: float, letter: str, title: str = "") -> None:
    """Nature-style lowercase bold panel letter + crisp bold-hierarchy editorial title."""
    fig.text(x_rail, y_top, letter.lower(), fontsize=9.2, fontweight="bold", color=INK, ha="left", va="bottom")
    if title:
        fig.text(x_rail + 0.024, y_top + 0.001, title, fontsize=7.0, fontweight="bold", color=INK, ha="left", va="bottom")


def swiss_header(fig, x_rail: float, y_top: float, letter: str, title: str) -> None:
    """Backward-compatible wrapper mapped to Nature lowercase panel lettering."""
    nature_panel(fig, x_rail, y_top, letter, title)


def add_footer(fig, line1: str = "", line2: str = "") -> None:
    """No-op for publication print artwork: provenance lives cleanly in Figure Legends & Source Data."""
    return None


def bezier_ribbon(ax, x0: float, y0_lo: float, y0_hi: float, x1: float, y1_lo: float, y1_hi: float,
                  fc: str, alpha: float = 0.85, zorder: int = 2) -> None:
    xm = 0.5 * (x0 + x1)
    verts = [
        (x0, y0_hi), (xm, y0_hi), (xm, y1_hi), (x1, y1_hi),
        (x1, y1_lo), (xm, y1_lo), (xm, y0_lo), (x0, y0_lo),
        (x0, y0_hi),
    ]
    codes = [
        Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
        Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
        Path.CLOSEPOLY,
    ]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor=fc, edgecolor="white", linewidth=0.35, alpha=alpha, zorder=zorder))


def draw_clean_box(ax, x: float, y: float, w: float, h: float, title: str, subtitle: str = "",
                   fc: str = "white", ec: str = NAVY, tc: str = INK, lw: float = 0.8,
                   title_fs: float = 5.9, sub_fs: float = 5.3, top_accent: str | None = None) -> None:
    """Clean Swiss hairline schematic node (optional subtle top accent hairline, zero PPT clutter)."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2))
    if top_accent:
        ax.add_patch(Rectangle((x, y + h - 0.055 * h), w, 0.055 * h, facecolor=top_accent, edgecolor="none", zorder=3))
    if subtitle:
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center", fontsize=title_fs, fontweight="bold", color=tc, zorder=4)
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center", fontsize=sub_fs, color=MUTED, linespacing=1.18, zorder=4)
    else:
        ax.text(x + w / 2, y + h * 0.50, title, ha="center", va="center", fontsize=title_fs, fontweight="bold", color=tc, zorder=4)


def draw_arrow(ax, x0: float, y0: float, x1: float, y1: float, color: str = INK, lw: float = 0.85,
               ls: str = "-", zorder: int = 5) -> None:
    ax.add_patch(FancyArrowPatch(
        (x0, y0), (x1, y1),
        arrowstyle="-|>,head_length=3.4,head_width=1.8",
        color=color, linewidth=lw, linestyle=ls, zorder=zorder,
    ))
