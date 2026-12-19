"""Figure 1: one pair of catalogs, two compatible databases, and what the catalogs decide.

R lists a with count 100, S lists b with count 100, and each has one unlisted key with count 1.
The compatible databases have join sizes 0, 1, 100 and 200, found by enumeration below.
"""
from itertools import product

import style as S

# ---- every placement of the two unlisted keys: on the other input's listed key, on a shared fresh key, or private
sizes = set()
for r_key, s_key in product(("b", "shared", "private_r"), ("a", "shared", "private_s")):
    r, s = {"a": 100, r_key: 1}, {"b": 100, s_key: 1}
    sizes.add(sum(r[k] * s[k] for k in r.keys() & s.keys()))
assert sizes == {0, 1, 100, 200}

f = S.Figure(S.COL_W, 1.46)
CW, CH, STEP = 0.285, 0.150, 0.166
ROWS = [0.968 - i * STEP for i in range(4)]

# ---- recorded catalogs
y = 1.352
f.text(0.03, y, "Catalogs", ha="left", size=S.FS)
for x, name, key in ((0.80, "R", "a"), (2.17, "S", "b")):
    f.text(x, y, f"${name}$", size=S.FS)
    f.cell(x + 0.33, y, 0.42, CH, f"${key}$   100", "listed")
    f.cell(x + 0.86, y, 0.56, CH, "unlisted   1", "residual")
f.line([0.03, S.COL_W - 0.03], [1.235, 1.235], color=S.RULE, lw=S.LW_THIN)


def database(x0, rows, size, letter, title):
    xr, xs, xp = x0 + 0.275, x0 + 0.605, x0 + 0.925
    f.text(xr, 1.128, "$R$", size=S.FS)
    f.text(xs, 1.128, "$S$", size=S.FS)
    f.text(xp, 1.128, "rows", ha="right", color=S.INK2)
    for yy, (key, (r, kr), (s, ks)) in zip(ROWS, rows):
        f.text(x0 + 0.06, yy, f"${key}$", size=S.FS)
        f.cell(xr, yy, CW, CH, r, kr)
        f.cell(xs, yy, CW, CH, s, ks)
        f.text(xp, yy, str(int(r) * int(s)), ha="right", color=S.INK if int(r) * int(s) else S.INK3)
    f.line([x0 + 0.02, xp], [0.372, 0.372], color=S.INK2, lw=S.LW_THIN)
    f.text(x0 + 0.02, 0.288, "Join size", ha="left")
    f.text(xp, 0.288, str(size), ha="right")
    f.caption(x0 + 0.47, letter, title)


f.text(1.14, 0.585, "Here $R$’s unlisted key", ha="left", color=S.INK2)
f.text(1.14, 0.470, "is $b$ and $S$’s is $a$", ha="left", color=S.INK2)
A0, L, R_ = ("0", "absent"), ("100", "listed"), ("1", "residual")
database(0.03, [("a", L, A0), ("b", A0, L), ("u", R_, A0), ("v", A0, R_)], 0, "a", "Private keys")
P = ("1", "placed")
database(1.12, [("a", L, P), ("b", P, L)], 200, "b", "Crossed keys")

# ---- verdict by budget
ax = f.axes(2.29, 0.372, 1.00, 0.745)
ax.set(xlim=(-11, 214), ylim=(-0.42, 1.62))
for yy, budget in ((0.90, 150), (-0.10, 200)):
    ok = max(sizes) <= budget
    col = S.OURS if ok else S.WITNESS
    ax.barh(yy, budget + 11, left=-11, height=0.26, color=S.OURS["light"], zorder=1)
    ax.plot([budget] * 2, [yy - 0.22, yy + 0.22], color=S.INK, lw=0.8, zorder=3)
    for v in sorted(sizes):
        inside = v <= budget
        ax.plot(v, yy, marker="o" if inside else "^", ms=3.4 if inside else 4.2, mew=0, zorder=4, clip_on=False,
                color=(S.OURS if inside else S.WITNESS)["dark"])
    ax.text(-11, yy + 0.43, f"Budget {budget}", fontsize=S.FS_S, ha="left", va="center")
    ax.text(214, yy + 0.43, "certified" if ok else "not certified", fontsize=S.FS_S, ha="right", va="center",
            color=col["text"])
ax.set_xticks([0, 100, 200])
ax.set_yticks([])
ax.grid(False)
for side in ("left", "right", "top"):
    ax.spines[side].set_visible(False)
f.caption(2.79, "c", "Possible join sizes")

f.save("fig1_same_catalogs")
