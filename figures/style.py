"""Shared style for every figure: one typeface, one type scale, one palette, one set of line weights.

All positions are given in inches, so panels in a row share exact edges and baselines.
"""
import os
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from matplotlib.textpath import text_to_path

# ---------------------------------------------------------------- geometry (PVLDB / acmart sigconf)
COL_W = 241.14 / 72      # \columnwidth, inches
TXT_W = 506.295 / 72     # \textwidth, inches

# ---------------------------------------------------------------- palette
# light = panel tints, mid = fills, dark = lines and markers, text = coloured text (contrast > 4.5:1)
ROSE     = dict(light="#FBE5E4", mid="#E6B7B4", dark="#BA7775", text="#814342")
APRICOT  = dict(light="#FDE9DA", mid="#EFC7A5", dark="#AB723C", text="#794C20")
SAGE     = dict(light="#E6EFDE", mid="#C7D8B2", dark="#74885B", text="#4D6034")
TEAL     = dict(light="#DCEFEC", mid="#98C9C4", dark="#27706B", text="#18655F")
SLATE    = dict(light="#E1E9F1", mid="#9EB0C5", dark="#334A63", text="#435A75")
LAVENDER = dict(light="#EEE8F9", mid="#CDC0E3", dark="#836FA2", text="#604D7D")

# one meaning per hue, in every figure
LISTED   = ROSE       # listed keys; the catalog that keeps only names
RESIDUAL = SLATE      # residual degrees; the catalog that keeps only degrees; observed values
OURS     = TEAL       # certified; names and degrees together; shortest certificate
WITNESS  = APRICOT    # compatible witness; worst case over feasible inputs
OTHER    = LAVENDER   # linear relaxation; comparison group

INK, INK2, INK3 = "#222222", "#5A5A5A", "#757575"     # text: primary, secondary, de-emphasised (> 4.5:1)
FAINT = "#A8A8A8"                                          # de-emphasised lines only
FRAME, GRID, RULE = "#8A8A8A", "#E9E9E9", "#C9C9C9"

# ---------------------------------------------------------------- type and line weights
FS, FS_S = 8.0, 7.0                    # labels and panel captions; ticks, legends and annotations
LW, LW_THIN, LW_DATA = 0.5, 0.4, 0.9
DASH, DOT = (0, (2.4, 1.5)), (0, (1, 1.5))


def _font():
    """Times New Roman where installed; Liberation Serif has the same advance widths."""
    for folder in filter(None, (os.environ.get("TIMES_DIR"), r"C:\Windows\Fonts",
                                "/System/Library/Fonts/Supplemental", "/usr/share/fonts/truetype/msttcorefonts")):
        for path in Path(folder).glob("[tT]imes*.ttf") if Path(folder).is_dir() else ():
            fm.fontManager.addfont(str(path))
    names = {f.name for f in fm.fontManager.ttflist}
    for name in ("Times New Roman", "Liberation Serif"):
        if name in names:
            if name != "Times New Roman":
                print("style: Times New Roman not found, using", name)
            return name
    raise RuntimeError("Install Times New Roman or set TIMES_DIR to the folder that holds times.ttf")


FONT = _font()
mpl.rcParams.update({
    "font.family": FONT, "font.size": FS, "text.color": INK,
    "mathtext.fontset": "custom", "mathtext.fallback": "stix",
    "mathtext.rm": FONT, "mathtext.it": f"{FONT}:italic", "mathtext.bf": f"{FONT}:bold",
    "mathtext.sf": FONT, "mathtext.tt": FONT, "mathtext.cal": f"{FONT}:italic",
    "axes.labelsize": FS, "axes.titlesize": FS, "xtick.labelsize": FS_S, "ytick.labelsize": FS_S,
    "legend.fontsize": FS_S, "axes.labelcolor": INK, "axes.labelpad": 2.0,
    "axes.linewidth": LW, "axes.edgecolor": FRAME, "axes.axisbelow": True,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": LW_THIN, "grid.linestyle": "-",
    "xtick.color": FRAME, "ytick.color": FRAME, "xtick.labelcolor": INK, "ytick.labelcolor": INK,
    "xtick.major.width": LW_THIN, "ytick.major.width": LW_THIN, "xtick.minor.width": 0.3, "ytick.minor.width": 0.3,
    "xtick.major.size": 2.2, "ytick.major.size": 2.2, "xtick.minor.size": 1.3, "ytick.minor.size": 1.3,
    "xtick.major.pad": 1.8, "ytick.major.pad": 1.8, "xtick.direction": "out", "ytick.direction": "out",
    "lines.linewidth": LW_DATA, "lines.solid_capstyle": "butt", "patch.linewidth": LW,
    "legend.frameon": False, "legend.handlelength": 1.3, "legend.handletextpad": 0.4,
    "legend.borderaxespad": 0.0, "legend.borderpad": 0.0, "legend.labelspacing": 0.25, "legend.columnspacing": 1.1,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none", "savefig.bbox": None,
})


class Figure:
    """A figure whose drawing canvas and axes are both addressed in inches from the lower left."""

    def __init__(self, width, height):
        self.w, self.h = width, height
        self.fig = plt.figure(figsize=(width, height))
        self.c = self.fig.add_axes([0, 0, 1, 1], zorder=0)
        self.c.set(xlim=(0, width), ylim=(0, height))
        self.c.axis("off")

    # ---- canvas
    def text(self, x, y, s, size=FS_S, color=INK, ha="center", va="center", **kw):
        return self.c.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, **kw)

    def line(self, xs, ys, color=RULE, lw=LW, ls="-", z=1, **kw):
        return self.c.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, **kw)[0]

    def rect(self, x, y, w, h, fc="none", ec="none", lw=LW, ls="-", z=1):
        return self.c.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, ls=ls, zorder=z))

    def arrow(self, p, q, color=INK2, lw=0.7, head=5, rad=0.0, ls="-", z=4):
        return self.c.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=head, lw=lw, color=color, ls=ls,
                                                shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}", zorder=z))

    def cell(self, xc, yc, w, h, s, kind, size=FS_S):
        """One count. listed: name and count recorded; residual: identity not recorded; placed: residual
        entry put on a named key by the witness; absent: the input does not contain the key."""
        fc, ec, ls, tc = {
            "listed":   (LISTED["light"], LISTED["dark"], "-", INK),
            "residual": ("white", RESIDUAL["dark"], DASH, INK),
            "placed":   (WITNESS["light"], WITNESS["dark"], DASH, INK),
            "absent":   ("white", "#DDDDDD", "-", INK3),
        }[kind]
        self.rect(xc - w / 2, yc - h / 2, w, h, fc=fc, ec=ec, ls=ls, lw=LW if kind != "residual" else 0.55, z=2)
        self.text(xc, yc - 0.006, s, size=size, color=tc, zorder=3)

    def caption(self, x, letter, s, y=0.045):
        """Panel caption centred on x. Plain text, so every caption in a row shares one exact baseline."""
        parts = [(f"({letter})", "bold"), (s, "normal")]
        widths = [text_to_path.get_text_width_height_descent(t, fm.FontProperties(family=FONT, weight=w, size=FS), False)[0] / 72
                  for t, w in parts]
        x -= (sum(widths) + 0.028) / 2
        for (t, weight), dx in zip(parts, (0, widths[0] + 0.028)):
            self.text(x + dx, y, t, size=FS, ha="left", va="baseline", fontweight=weight)

    # ---- data panels
    def axes(self, x, y, w, h, **kw):
        ax = self.fig.add_axes([x / self.w, y / self.h, w / self.w, h / self.h], zorder=2, **kw)
        return ax

    def xlabel(self, ax, s, y=0.205):
        """Axis label on a baseline shared by the whole row."""
        b = ax.get_position()
        return self.text((b.x0 + b.x1) / 2 * self.w, y, s, size=FS, va="baseline")

    def ylabel(self, ax, s, gap, **kw):
        """Rotated axis label centred on the axes, `gap` inches left of them."""
        b = ax.get_position()
        return self.text(b.x0 * self.w - gap, (b.y0 + b.y1) / 2 * self.h, s, size=FS, rotation=90, **kw)

    def save(self, name, folder=None):
        out = Path(folder or os.environ.get("FIG_OUT") or Path(__file__).resolve().parent)
        out.mkdir(parents=True, exist_ok=True)
        path = out / f"{name}.pdf"
        self.fig.savefig(path, metadata={"Title": name, "Creator": None, "CreationDate": None})
        return path


def log_ticks(axis, decades, label_every=1, minor=True):
    """Decade ticks written as powers of ten."""
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter
    import math
    axis.set_major_locator(FixedLocator([10.0 ** k for k in decades]))
    keep = set(list(decades)[::label_every])
    axis.set_major_formatter(FuncFormatter(
        lambda v, _: "" if round(math.log10(v)) not in keep else
        ("1" if round(math.log10(v)) == 0 else r"$10^{%d}$" % round(math.log10(v)))))
    axis.set_minor_formatter(NullFormatter())
    if not minor:
        axis.set_minor_locator(FixedLocator([]))
