"""Figure 2: overview of the method on a worked example.

Every number drawn here is computed below: the largest compatible join by enumerating the packings,
the shortest certificate and the pivotal keys by enumerating all labelings within the cap.
"""
from itertools import combinations, permutations, product
from math import prod

import style as S

# ---------------------------------------------------------------- example data
INPUTS = [  # listed keys, then residual (unlisted) keys; key names of the latter are not recorded
    ({"a": 6, "b": 4}, {"p": 2, "c": 1, "q": 1}),
    ({"a": 5, "c": 3}, {"s": 3, "b": 1}),
    ({"b": 4, "d": 3}, {"t": 3, "a": 2}),
]
KEYS = "abcd"
observed = sum(prod((h | r).get(k, 0) for h, r in INPUTS) for k in "abcdpqst")

# largest compatible join: assign residual entries to the named keys an input omits (leftovers share fresh keys)
supplies = [sorted(r.values(), reverse=True) for _, r in INPUTS]
options = []
for (h, _), sup in zip(INPUTS, supplies):
    free = [k for k in KEYS if k not in h] + ["fresh", "private1", "private2"]
    options.append([dict(zip(ks, sup)) for ks in permutations(free, len(sup))])
best = max(product(*options), key=lambda pick: sum(
    prod((h | p).get(k, 0) for (h, _), p in zip(INPUTS, pick)) for k in (*KEYS, "fresh")))
rows = {k: [(h | p).get(k, 0) for (h, _), p in zip(INPUTS, best)] for k in KEYS}
largest = sum(prod(v) for v in rows.values())
assert (observed, largest) == (76, 153)

# membership queries on a dimension join: known weights, at most CAP keys pass, key 1 (weight 76) is the one that does
W, CAP, BUDGET, PASS = [130, 76, 60, 40, 25, 20, 10, 5], 2, 100, {1}
worlds = [set(c) for r in range(CAP + 1) for c in combinations(range(len(W)), r)]
fits = lambda world: sum(W[i] for i in world) <= BUDGET
pivotal = [i for i in range(len(W)) if any(i not in w and len(w) < CAP and fits(w) != fits(w | {i}) for w in worlds)]
certificate = next(q for k in range(len(W)) for q in combinations(range(len(W)), k)
                   if all(fits(w) for w in worlds if all((i in w) == (i in PASS) for i in q)))
assert (len(certificate), len(pivotal)) == (4, 5) and sum(W[i] for i in PASS) == observed

# ---------------------------------------------------------------- frames and flow
H = 1.88
f = S.Figure(S.TXT_W, H)
Y0, Y1 = 0.215, H - 0.01
XA, XB, XC, XD = (0.005, 2.125), (2.315, 3.865), (4.055, 5.365), (5.555, S.TXT_W - 0.005)
for x0, x1 in (XA, XB, XC, XD):
    f.rect(x0, Y0, x1 - x0, Y1 - Y0, ec=S.RULE, lw=S.LW)
mid = 1.06
for left, right, y in ((XA, XB, mid), (XB, XC, mid), (XC, XD, 0.655)):
    f.arrow((left[1] + 0.025, y), (right[0] - 0.025, y), lw=0.9, head=6)
for (x0, x1), letter, title in ((XA, "a", "Per-input catalogs (§2, §5)"), (XB, "b", "Integer packing (§3, §4)"),
                                (XC, "c", "Certificate (§6)"), (XD, "d", "Membership queries (§7)")):
    f.caption((x0 + x1) / 2, letter, title)
TOP = Y1 - 0.105

# ---------------------------------------------------------------- (a) inputs and their catalogs
f.text(0.56, TOP, "Filtered input", color=S.INK2)
f.text(1.605, TOP, "Catalog", color=S.INK2)
UNIT, BW, PITCH = 0.034, 0.088, 0.130
for n, ((h, r), yc) in enumerate(zip(INPUTS, (1.425, 0.945, 0.465)), 1):
    base = yc - 0.120
    f.text(0.105, yc - 0.02, f"$R_{n}$", size=S.FS)
    for i, (k, v, listed) in enumerate([(k, v, 1) for k, v in h.items()] + [(k, v, 0) for k, v in r.items()]):
        x = 0.265 + i * PITCH + (0.05 if not listed else 0)
        col = S.LISTED if listed else S.RESIDUAL
        f.rect(x, base, BW, v * UNIT, fc=col["light"] if listed else "white", ec=col["dark"],
               ls="-" if listed else S.DASH, z=2)
        f.text(x + BW / 2, base + v * UNIT + 0.052, str(v))
        f.text(x + BW / 2, base - 0.082, f"${k}$", color=S.INK if listed else S.INK3, va="baseline")
    f.line([0.235, 0.985], [base, base], color=S.INK2, lw=S.LW, z=3)
    f.arrow((1.005, yc), (1.095, yc), head=4)
    for j, (k, v) in enumerate(h.items()):
        f.cell(1.605 + (j - 0.5) * 0.5075, yc + 0.095, 0.4675, 0.150, f"${k}$   {v}", "listed")
    m, d, u = sum(r.values()), len(r), max(r.values())
    f.cell(1.605, yc - 0.095, 0.975, 0.150, f"{m} rows, {d} keys, max {u}", "residual")

# ---------------------------------------------------------------- (b) packing of residual entries
x0 = XB[0]
cols = [x0 + 0.345, x0 + 0.655, x0 + 0.965]
xp = XB[1] - 0.085
for n, x in enumerate(cols, 1):
    f.text(x, TOP, f"$R_{n}$", size=S.FS)
f.text(xp, TOP, "rows", color=S.INK2, ha="right")
y = TOP - 0.175
table = [(k, rows[k]) for k in KEYS]
used = [[p[k] for k in KEYS if k in p] for p in best]
spare = [list(s) for s in supplies]
for s, u in zip(spare, used):
    for v in u:
        s.remove(v)
table.append(("private", [s[0] if s else 0 for s in spare]))
assert all(len(s) <= 1 for s in spare) and sum(map(bool, spare)) < len(spare)
for k, vals in table:
    f.text(x0 + 0.095, y, f"${k}$" if len(k) == 1 else "–", size=S.FS)
    for x, v, (h, _) in zip(cols, vals, INPUTS):
        kind = "listed" if k in h else "absent" if not v else "placed" if len(k) == 1 else "residual"
        f.cell(x, y, 0.275, 0.150, str(v), kind)
    f.text(xp, y, str(prod(vals)), ha="right", color=S.INK if prod(vals) else S.INK3)
    y -= 0.170
f.line([x0 + 0.06, xp], [y + 0.072, y + 0.072], color=S.INK2, lw=S.LW_THIN)
f.text(x0 + 0.06, y - 0.015, "Largest compatible join", ha="left")
f.text(xp, y - 0.015, str(largest), ha="right")
yl = 0.415
for dy, kind, s in ((0.0, "listed", "listed count"), (-0.125, "placed", "residual entry placed on a key")):
    f.cell(x0 + 0.135, yl + dy - 0.005, 0.15, 0.088, "", kind)
    f.text(x0 + 0.255, yl + dy, s, ha="left", color=S.INK2)

# ---------------------------------------------------------------- (c) matching endpoints, verdict by budget
xc = (XC[0] + XC[1]) / 2
xl, xr = XC[0] + 0.075, XC[1] - 0.075
for yy, s in ((TOP, "Witness database"), (TOP - 0.150, "Price upper bound")):
    f.text(xl, yy, s, ha="left")
    f.text(xr, yy, str(largest), ha="right")
f.line([xl, xr], [TOP - 0.245] * 2, color=S.INK2, lw=S.LW_THIN)
ax = f.axes(xl, 0.470, xr - xl, 0.980)
ax.set(xlim=(0, 172), ylim=(-0.42, 1.55))
for yy, budget in ((0.86, 160), (-0.10, BUDGET)):
    ok = largest <= budget
    col = S.OURS if ok else S.WITNESS
    ax.barh(yy, budget, height=0.17, color=S.OURS["light"], zorder=1)
    ax.plot([budget] * 2, [yy - 0.15, yy + 0.15], color=S.INK, lw=0.8, zorder=3)
    ax.plot(observed, yy, marker="o", ms=3.6, mfc="white", mec=S.RESIDUAL["dark"], mew=0.7, zorder=4)
    ax.plot(largest, yy, marker="o" if ok else "^", ms=3.8 if ok else 4.6, mew=0, color=col["dark"], zorder=4)
    ax.text(0, yy + 0.30, f"Budget {budget}", fontsize=S.FS_S, ha="left", va="center")
    ax.text(172, yy + 0.30, "certified" if ok else "not certified", fontsize=S.FS_S, ha="right", va="center",
            color=col["text"])
ax.set_xticks([0, observed, largest], ["0", str(observed), str(largest)])
ax.set_yticks([])
ax.grid(False)
for side in ("left", "right", "top"):
    ax.spines[side].set_visible(False)
px = lambda v: xl + (xr - xl) * v / 172
f.text(px(observed), 0.270, "observed", color=S.INK2)
f.text(px(largest) + 0.015, 0.270, "largest", color=S.INK2)

# ---------------------------------------------------------------- (d) which memberships settle the decision
x0 = XD[0]
f.text((XD[0] + XD[1]) / 2, TOP, "Fact rows per dimension key", color=S.INK2)
BW, PITCH, SCALE, base = 0.118, 0.170, 0.58 / 130, 0.875
bx = [x0 + 0.095 + i * PITCH for i in range(len(W))]
for i, (x, w) in enumerate(zip(bx, W)):
    col = S.WITNESS if i in pivotal else S.RESIDUAL
    f.rect(x, base, BW, w * SCALE, fc=S.WITNESS["mid"] if i in pivotal else S.RESIDUAL["light"], ec=col["dark"], lw=S.LW_THIN, z=2)
    f.text(x + BW / 2, base + w * SCALE + 0.055, str(w))
    asked = i in certificate
    if asked:
        f.rect(x - 0.017, base - 0.148, BW + 0.034, 0.112, fc=S.OURS["light"], ec=S.OURS["dark"], lw=S.LW_THIN, z=2)
    f.text(x + BW / 2, base - 0.094, "yes" if i in PASS else "no",
           color=S.INK if asked or i in PASS else S.INK3, zorder=3)
f.line([x0 + 0.06, XD[1] - 0.06], [base, base], color=S.INK2, lw=S.LW, z=3)
f.text(x0 + 0.075, 0.625, f"Budget {BUDGET}, at most {CAP} keys pass", ha="left")
for yy, fc, ec, s in ((0.475, S.OURS["light"], S.OURS["dark"], f"shortest certificate: {len(certificate)} answers"),
                      (0.335, S.WITNESS["mid"], S.WITNESS["dark"], f"pivotal keys: {len(pivotal)} queries")):
    f.rect(x0 + 0.075, yy - 0.047, 0.15, 0.088, fc=fc, ec=ec, lw=S.LW_THIN)
    f.text(x0 + 0.275, yy, s, ha="left")

f.save("fig2_overview")
