"""Figure 6: what per-input catalogs can certify on STATS-CEB.

(a) 86 full queries: observed size and the size of a witness database with the same catalogs.
(b) 1,605 joins: upper bound / observed size by number of inputs, for three 51-word catalogs.
(c) 86 full queries: how many each catalog certifies as the row budget varies.
(d) 86 full queries: released estimates / observed size, the median, and the counts below the witness and the observed size.
prepare_data.py writes data/catalog-bounds.csv. Set EQUIJOIN_REPO if this folder is not inside the repository.
"""
import csv
import os
from pathlib import Path

import numpy as np

import style as S

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("EQUIJOIN_REPO") or HERE.parent)
DATA = Path(os.environ.get("FIG_DATA") or HERE / "data")
BUDGET = 10_000_000


def read(path):
    with open(path, newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


joins = read(DATA / "catalog-bounds.csv")
estimates = [r for r in read(REPO / "evidence" / "published-estimates.csv") if r["first"] == "1"]
for r in joins:
    r.update({k: int(r[k]) for k in r if k != "case_id"})
full = [r for r in joins if r["full"]]
assert (len(joins), len(full), len(estimates)) == (1605, 86, 86)

H, Y, AH = 1.80, 0.475, 1.065
f = S.Figure(S.TXT_W, H)
CATALOGS = [("names_only", "names only", S.LISTED, (0, (3.2, 1.2))), ("degrees_only", "degrees only", S.RESIDUAL, (0, (1.2, 1.0))),
            ("packing_bound", "names and degrees (ours)", S.OURS, "-")]

# ---------------------------------------------------------------- (a) observed size and compatible witness
xa, wa = 0.395, 1.170
ax = f.axes(xa, Y, wa, AH)
ax.set(xscale="log", yscale="log", xlim=(10 ** 2, 10 ** 10.7), ylim=(10 ** 3.5, 10 ** 13.3))
S.log_ticks(ax.xaxis, (3, 5, 7, 9), minor=False)
S.log_ticks(ax.yaxis, (5, 7, 9, 11), minor=False)
ax.fill_between([1e2, BUDGET], 1e3, BUDGET, color=S.OURS["light"], lw=0, zorder=0)
ax.fill_between([1e2, BUDGET], BUDGET, 1e14, color=S.WITNESS["light"], lw=0, zorder=0)
ax.plot([10 ** 4.7, 1e11], [10 ** 4.7, 1e11], color=S.FAINT, lw=0.6, ls=S.DOT, zorder=1)
ax.axvline(BUDGET, color=S.INK, lw=0.6, zorder=1)
ax.axhline(BUDGET, color=S.INK, lw=0.6, zorder=1)
GROUPS = [(lambda r: r["observed"] > BUDGET, "s", S.RESIDUAL, 27), (lambda r: r["packing_bound"] <= BUDGET, "o", S.OURS, 18),
          (lambda r: r["observed"] <= BUDGET < r["packing_witness"], "^", S.WITNESS, 41)]
for test, mark, col, n in GROUPS:
    pts = [(r["observed"], r["packing_witness"]) for r in full if test(r)]
    assert len(pts) == n
    open_ = mark == "s"
    ax.scatter(*zip(*pts), s=9 if open_ else 10, marker=mark, facecolor="white" if open_ else col["dark"],
               edgecolor=col["dark"] if open_ else "white", linewidth=0.55 if open_ else 0.3, zorder=3)
ax.text(10 ** 2.15, 10 ** 12.8, "not certified: 41", fontsize=S.FS_S, ha="left", va="center", color=S.WITNESS["text"])
ax.text(10 ** 2.15, 10 ** 4.0, "certified: 18", fontsize=S.FS_S, ha="left", va="center", color=S.OURS["text"])
ax.text(10 ** 10.55, 10 ** 5.2, "over\nbudget:\n27", fontsize=S.FS_S, ha="right", va="center", color=S.RESIDUAL["text"],
        linespacing=0.95)
f.xlabel(ax, "Observed join size")
f.ylabel(ax, "Compatible witness size", 0.315)
f.caption(xa + wa / 2, "a", "Full queries, 10M-row budget")


# ---------------------------------------------------------------- box plots
def box(ax, pos, values, width, col, vertical=True):
    """Quartile box, whiskers at the 5th and 95th percentiles, remaining points as dots."""
    v = np.log10(np.asarray(values, dtype=float))
    lo, q1, med, q3, hi = 10 ** np.quantile(v, (0.05, 0.25, 0.5, 0.75, 0.95))
    out = [x for x in values if x < lo * (1 - 1e-9) or x > hi * (1 + 1e-9)]
    draw = (lambda a, b, **k: ax.plot(a, b, **k)) if vertical else (lambda a, b, **k: ax.plot(b, a, **k))
    for a, b in ((lo, q1), (q3, hi)):
        draw([pos, pos], [a, b], color=col["dark"], lw=0.6, zorder=3)
    for e in (lo, hi):
        draw([pos - width * 0.28, pos + width * 0.28], [e, e], color=col["dark"], lw=0.6, zorder=3)
    xy, wh = ((pos - width / 2, q1), (width, q3 - q1)) if vertical else ((q1, pos - width / 2), (q3 - q1, width))
    ax.add_patch(S.Rectangle(xy, *wh, facecolor=col["mid"], edgecolor=col["dark"], lw=0.6, zorder=4))
    draw([pos - width / 2, pos + width / 2], [med, med], color=S.INK, lw=1.1, zorder=5)
    draw([pos] * len(out), out, ls="none", marker="o", ms=1.3, mew=0, color=col["dark"], alpha=0.55, zorder=2)
    return med


# ---------------------------------------------------------------- (b) tightness by number of inputs
xb, wb = 1.965, 1.430
ax = f.axes(xb, Y, wb, AH)
ax.set(yscale="log", xlim=(1.5, 5.5), ylim=(10 ** -0.25, 10 ** 9.2))
S.log_ticks(ax.yaxis, (0, 2, 4, 6, 8), minor=False)
ax.set_xticks([2, 3, 4, 5])
ax.grid(False, axis="x")
ax.tick_params(axis="x", length=0)
for x in (2.5, 3.5, 4.5):
    ax.axvline(x, color=S.GRID, lw=S.LW_THIN, zorder=0)
for arity in (2, 3, 4, 5):
    for k, (column, _, col, _) in enumerate(CATALOGS):
        box(ax, arity + (k - 1) * 0.27, [r[column] / r["observed"] for r in joins if r["inputs"] == arity], 0.215, col)
f.xlabel(ax, "Number of inputs")
f.ylabel(ax, "Bound / observed", 0.280)
f.caption(xb + wb / 2, "b", "Bound tightness, 1,605 joins")

# ---------------------------------------------------------------- (c) certified queries by budget
xc, wc = 3.790, 1.000
ax = f.axes(xc, Y, wc, AH)
grid = np.logspace(3, 11, 1201)
count = lambda key: np.array([sum(r[key] <= b for r in full) for b in grid])
fits, ours = count("observed"), count("packing_bound")
assert (count("packing_witness") == ours).all()            # every gap below is explained by a witness above the budget
ax.fill_between(grid, ours, fits, color=S.WITNESS["light"], lw=0, zorder=1)
ax.plot(grid, fits, color=S.INK2, lw=0.8, zorder=3)
for column, _, col, dash in CATALOGS:
    ax.plot(grid, count(column), color=col["dark"], lw=0.9, ls=dash, zorder=4)
at = int(np.argmin(abs(grid - BUDGET)))
assert (fits[at], ours[at]) == (59, 18)
ax.annotate("", (BUDGET, 59), (BUDGET, 18), arrowprops=dict(arrowstyle="<|-|>", mutation_scale=4.5, lw=0.6, shrinkA=0,
                                                           shrinkB=0, color=S.WITNESS["dark"]), zorder=5)
ax.text(10 ** 7.18, 48, "41", fontsize=S.FS_S, ha="left", va="center", color=S.WITNESS["text"])
ax.text(10 ** 6.15, 52, "result fits", fontsize=S.FS_S, ha="right", va="center", color=S.INK2)
ax.set(xscale="log", xlim=(1e3, 1e11), ylim=(0, 90), yticks=(0, 20, 40, 60, 80))
S.log_ticks(ax.xaxis, (3, 5, 7, 9, 11), minor=False)
f.xlabel(ax, "Row budget")
f.ylabel(ax, "Full queries", 0.215)
f.caption(xc + wc / 2 - 0.02, "c", "Certified by budget")

# shared key of (b) and (c)
x = xb + 0.015
for (_, name, col, dash), width in zip(CATALOGS, (0.760, 0.860, 1.4)):
    y = Y + AH + 0.130
    f.rect(x, y - 0.034, 0.105, 0.072, fc=col["mid"], ec=col["dark"], lw=0.6)
    f.line([x + 0.130, x + 0.330], [y, y], color=col["dark"], lw=0.9, ls=dash)
    f.text(x + 0.370, y, name, ha="left")
    x += width + 0.14

# ---------------------------------------------------------------- (d) released estimators
xd, wd = 5.410, 0.700
ax = f.axes(xd, Y, wd, AH)
METHODS = [("profile", "Ours", S.OURS, "39.95", 0, 0), ("safebound", "SafeBound", S.OTHER, "16.58", 41, 0),
           ("lpbound", "LpBound", S.OTHER, "15.32", 40, 0), ("corr_exact", "CorrBound-e", S.SAGE, "1.26", 81, 0),
           ("corr_lowrank15000", "CorrBound-d", S.SAGE, "2.18", 81, 0), ("corr_sketch512", "CorrBound-s", S.SAGE, "4.51", 71, 11)]
ax.set(xscale="log", xlim=(10 ** -1.1, 10 ** 9), ylim=(len(METHODS) - 0.45, -0.55))
S.log_ticks(ax.xaxis, (0, 4, 8), minor=False)
ax.axvline(1, color=S.INK, lw=0.6, zorder=1)
cx = (xd + wd + 0.195, xd + wd + 0.500, xd + wd + 0.785)
for n, (column, name, col, *printed) in enumerate(METHODS):                      # last three: the printed numbers
    ratio = [float(r[column]) / int(r["truth"]) for r in estimates]
    box(ax, n, ratio, 0.56, col, vertical=False)
    got = [sum(float(r[column]) < int(r[key]) - 1 for r in estimates) for key in ("profile_witness", "truth")]
    assert got == printed[1:] and abs(np.median(ratio) - float(printed[0])) < 0.0051, (name, np.median(ratio), got)
    y = Y + AH * (1 - (n + 0.55) / (len(METHODS) + 0.10))
    for x, v in zip(cx, printed):
        f.text(x, y, str(v), color=S.INK if v else S.INK3)
ax.set_yticks(range(len(METHODS)), [m[1] for m in METHODS])
ax.tick_params(axis="y", length=0)
ax.grid(False, axis="y")
yh = Y + AH + 0.070
for x, s in zip(cx, ("med.", "wit.", "obs.")):
    f.text(x, yh, s, color=S.INK2)
f.text((cx[1] + cx[2]) / 2, yh + 0.115, "# below", color=S.INK2)
f.line([cx[1] - 0.095, cx[2] + 0.105], [yh + 0.060] * 2, color=S.FAINT, lw=S.LW_THIN)
f.xlabel(ax, "Estimate / observed")
f.caption(xd + 0.45, "d", "Released estimators")

f.save("fig6_stats_ceb")
