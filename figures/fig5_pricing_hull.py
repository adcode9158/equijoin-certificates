"""Figure 5: the lower hull of all configurations is the slope-ordered merge of the per-input hulls.

Input 1 offers degrees (1, 2, 4) at prices (0, 1, 9), input 2 offers (1, 3) at (0, 2), with unit weight and
denominator. A configuration earns its degree product minus the sum of its prices.
"""
from math import log

import numpy as np
from matplotlib.ticker import FixedLocator, NullLocator

import style as S

OFFER = {1: {1: 0, 2: 1, 4: 9}, 2: {1: 0, 3: 2}}
COL, MARK = {1: S.RESIDUAL, 2: S.OTHER}, {1: "o", 2: "s"}


def lower_hull(points):
    """Vertices of the lower convex hull of (log degree, price)."""
    hull = []
    for p in sorted(points):
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2:]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) > 1e-12:
                break
            hull.pop()
        hull.append(p)
    return hull


edges = []                                                    # (slope, input, degree before, degree after)
for i, offer in OFFER.items():
    h = lower_hull([(log(v), p) for v, p in offer.items()])
    back = {round(log(v), 12): v for v in offer}
    edges += [((q[1] - p[1]) / (q[0] - p[0]), i, back[round(p[0], 12)], back[round(q[0], 12)]) for p, q in zip(h, h[1:])]
edges.sort()
state = {i: min(o) for i, o in OFFER.items()}
path = [tuple(state.values())]
for _, i, _, new in edges:
    state[i] = new
    path.append(tuple(state.values()))
config = {(a, b): (a * b, OFFER[1][a] + OFFER[2][b]) for a in OFFER[1] for b in OFFER[2]}
hull_direct = lower_hull([(log(v), p) for v, p in config.values()])
assert [(round(log(config[c][0]), 9), config[c][1]) for c in path] == [(round(x, 9), y) for x, y in hull_direct]
best = max(config, key=lambda c: config[c][0] - config[c][1])
profit = config[best][0] - config[best][1]
assert path == [(1, 1), (2, 1), (2, 3), (4, 3)] and best == (2, 3) and profit == 3

H, Y, AH = 1.62, 0.445, 1.115
f = S.Figure(S.COL_W, H)


def prepare(ax, ticks, xlim):
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xticklabels([str(t) for t in ticks])
    ax.set(xlim=xlim, ylim=(-1.5, 12.4), yticks=(0, 3, 6, 9, 12))


# ---------------------------------------------------------------- (a) one hull per input
xa, wa = 0.300, 0.930
ax = f.axes(xa, Y, wa, AH)
prepare(ax, (1, 2, 3, 4), (0.84, 4.9))
order = {(i, new): n for n, (_, i, _, new) in enumerate(edges, 1)}
for i, offer in OFFER.items():
    ax.plot(list(offer), list(offer.values()), color=COL[i]["dark"], marker=MARK[i], ms=4.6 if i == 1 else 3.0, mew=0, zorder=3 + i,
            ls="-" if i == 1 else (0, (3.2, 1.2)))
for (_, i, old, new), (dx, dy) in zip(edges, ((-0.04, -0.95), (0.18, 1.25), (-0.13, 0.9))):
    xm, ym = (old * new) ** 0.5, (OFFER[i][old] + OFFER[i][new]) / 2
    ax.text(xm * (1 + dx), ym + dy, str(order[i, new]), fontsize=S.FS_S, ha="center", va="center", color=COL[i]["text"])
ax.text(3.35, 9.6, "input 1", fontsize=S.FS_S, ha="right", va="center", color=COL[1]["text"])
ax.text(3.15, 0.55, "input 2", fontsize=S.FS_S, ha="center", va="center", color=COL[2]["text"])
f.xlabel(ax, "Degree")
f.ylabel(ax, "Price", 0.225)
f.caption(xa + wa / 2, "a", "Hull of each input")

# ---------------------------------------------------------------- (b) all configurations
xb, wb = 1.580, 1.735
ax = f.axes(xb, Y, wb, AH)
prepare(ax, (1, 2, 3, 4, 6, 12), (0.79, 15.2))
xs = np.geomspace(profit + 0.4, 15, 120)
ax.plot(xs, xs - profit, color=S.WITNESS["dark"], lw=0.7, ls=S.DASH, zorder=2)
ax.text(14.6, 0.35, f"product − price = {profit}", fontsize=S.FS_S, ha="right", va="center", color=S.WITNESS["text"])
for n, ((_, i, _, _), p, q) in enumerate(zip(edges, path, path[1:]), 1):
    (x1, y1), (x2, y2) = config[p], config[q]
    ax.plot([x1, x2], [y1, y2], color=COL[i]["dark"], ls="-" if i == 1 else (0, (3.2, 1.2)), zorder=3)
    dx, dy = ((0.98, 0.95), (0.655, 0.30), (0.93, 0.85))[n - 1]
    ax.text((x1 * x2) ** 0.5 * dx, (y1 + y2) / 2 + dy, str(n), fontsize=S.FS_S, ha="center", va="center",
            color=COL[i]["text"])
place = {(1, 1): (0, 4.5, "center", "bottom"), (2, 1): (0, -4.5, "center", "top"), (1, 3): (0, 4.5, "center", "bottom"),
         (4, 1): (5, 0, "left", "center"), (2, 3): (-4.0, 3.5, "right", "bottom"), (4, 3): (-5.5, 0, "right", "center")}
for c, (v, p) in config.items():
    on = c in path
    if c == best:
        ax.plot(v, p, marker="D", ms=5.0, mew=0, color=S.WITNESS["dark"], zorder=6)
    else:
        ax.plot(v, p, marker="o", ms=3.8, mew=0 if on else 0.7, mfc=S.INK if on else "white", mec=S.INK2, zorder=5)
    dx, dy, ha, va = place[c]
    ax.annotate(f"({c[0]}, {c[1]})", (v, p), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                fontsize=S.FS_S, color=S.INK if on else S.INK2)
f.xlabel(ax, "Degree product")
f.ylabel(ax, "Sum of prices", 0.225)
f.caption(xb + wb / 2, "b", "Merged hull of all six choices")

f.save("fig5_pricing_hull")
