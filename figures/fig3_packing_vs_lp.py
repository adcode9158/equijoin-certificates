"""Figure 3: the linear relaxation can exceed the integer packing.

Inputs 1-3 each list one key at frequency 2 and have one residual tuple; input 4 lists x, y and z once
and has no residual. An empty dashed cell is an input that does not list the key. A key is an edge between the inputs that omit it. The two optima are enumerated below.
"""
from itertools import product

import numpy as np

import style as S

LISTS = {1: {"z": 2}, 2: {"x": 2}, 3: {"y": 2}, 4: {"x": 1, "y": 1, "z": 1}}
SUPPLY = {1: 1, 2: 1, 3: 1, 4: 0}
EDGE = {k: tuple(i for i in LISTS if k not in LISTS[i]) for k in "xyz"}
GAIN = {k: int(np.prod([LISTS[i][k] for i in LISTS if k in LISTS[i]])) for k in "xyz"}
assert EDGE == {"x": (1, 3), "y": (1, 2), "z": (2, 3)} and set(GAIN.values()) == {2}


def optimum(levels):
    """Best total over the given per-key values; half-integral values suffice for a triangle."""
    ok = [v for v in product(levels, repeat=3)
          if all(sum(x for x, k in zip(v, "xyz") if i in EDGE[k]) <= SUPPLY[i] for i in (1, 2, 3))]
    return max(ok, key=lambda v: (sum(x * GAIN[k] for x, k in zip(v, "xyz")), v))


integer, relaxed = optimum((0, 1)), optimum((0, 0.5, 1))
assert integer == (1, 0, 0) and relaxed == (0.5, 0.5, 0.5)

H = 1.235
f = S.Figure(S.COL_W, H)

# ---------------------------------------------------------------- (a) catalogs
cols = {i: 0.265 + 0.245 * (i - 1) for i in LISTS}
TOP, STEP = H - 0.075, 0.185
f.text(0.085, TOP, "key", color=S.INK2)
for i, x in cols.items():
    f.text(x, TOP, str(i), size=S.FS)
for n, k in enumerate("xyz", 1):
    y = TOP - n * STEP
    f.text(0.085, y, f"${k}$", size=S.FS)
    for i, x in cols.items():
        listed = k in LISTS[i]
        f.cell(x, y, 0.215, 0.152, str(LISTS[i][k]) if listed else "", "listed" if listed else "residual")
y = TOP - 4 * STEP + 0.010
f.line([0.03, 1.115], [y + 0.088] * 2, color=S.INK2, lw=S.LW_THIN)
for i, x in cols.items():
    f.text(x, y - 0.012, str(SUPPLY[i]))
f.text(0.560, y - 0.140, "residual tuples per input", color=S.INK2)
f.caption(0.575, "a", "Catalogs")

# ---------------------------------------------------------------- (b), (c) keys as edges between inputs
R = 0.082
POS = {1: (0.0, 0.305), 2: (-0.345, -0.245), 3: (0.345, -0.245)}
LABEL = {"x": (0.055, 0.045, "left"), "y": (-0.055, 0.045, "right"), "z": (0.0, 0.080, "center")}


def graph(xc, values, colour, letter, title, total):
    yc = H - 0.425
    used = {i: sum(v for v, k in zip(values, "xyz") if i in EDGE[k]) for i in (1, 2, 3)}
    for k, v in zip("xyz", values):
        p, q = (np.array(POS[i]) + (xc, yc) for i in EDGE[k])
        u = (q - p) / np.linalg.norm(q - p)
        p, q = p + u * (R + 0.008), q - u * (R + 0.008)
        f.line([p[0], q[0]], [p[1], q[1]], color=colour["dark"] if v else S.FAINT, lw=1.7 * v if v else 0.6,
               ls="-" if v else S.DASH, z=2)
        dx, dy, ha = LABEL[k]
        m = (p + q) / 2
        s = {0: "0", 0.5: "½", 1: "1"}[v]
        f.text(m[0] + dx, m[1] + dy, f"${k}$ = {s}", ha=ha, color=S.INK if v else S.INK2)
    for i, (dx, dy) in POS.items():
        f.c.add_patch(S.Circle((xc + dx, yc + dy), R, facecolor=colour["light"] if used[i] else "white",
                               edgecolor=colour["dark"] if used[i] else S.FAINT, lw=0.6, zorder=3))
        f.text(xc + dx, yc + dy - 0.004, str(i), size=S.FS, zorder=4)
    f.text(xc, H - 0.900, total)
    f.caption(xc, letter, title)


gain = lambda v: int(sum(x * GAIN[k] for x, k in zip(v, "xyz")))
graph(1.71, integer, S.OURS, "b", "Integer packing", f"1 × 2 = {gain(integer)} rows")
graph(2.78, relaxed, S.OTHER, "c", "Linear relaxation", f"3 × ½ × 2 = {gain(relaxed)} rows")

f.save("fig3_packing_vs_lp")
