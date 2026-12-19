"""Figure 4: decoding two rank blocks from their recorded maxima and sums.

The decoder gives every rank of a block the next block's maximum (one in the last block) and fills the
earliest ranks up to the block's own maximum until the recorded sum is reached.
"""
from itertools import accumulate

import style as S

OBSERVED, BLOCKS = [4, 4, 4, 3, 2], [(0, 2), (2, 5)]
records = [(max(OBSERVED[a:b]), sum(OBSERVED[a:b])) for a, b in BLOCKS]
decoded = []
for n, ((a, b), (top, total)) in enumerate(zip(BLOCKS, records)):
    low = records[n + 1][0] if n + 1 < len(BLOCKS) else 1
    block, spare = [low] * (b - a), total - low * (b - a)
    for i in range(b - a):
        add = min(top - low, spare)
        block[i] += add
        spare -= add
    decoded += block
assert records == [(4, 8), (4, 9)] and decoded == [4, 4, 4, 4, 1]
assert [(max(decoded[a:b]), sum(decoded[a:b])) for a, b in BLOCKS] == records
cum_obs, cum_dec = list(accumulate(OBSERVED)), list(accumulate(decoded))
assert all(d >= o for d, o in zip(cum_dec, cum_obs)) and cum_obs[-1] == cum_dec[-1]

H, Y, AH = 1.52, 0.445, 0.720
f = S.Figure(S.COL_W, H)
N = len(OBSERVED)


def cells(x, seq, letter, title, moved=None, ghost=None):
    ax = f.axes(x, Y, 0.90, AH)
    for r, d in enumerate(seq, 1):
        for level in range(1, d + 1):
            hot = (r, level) == moved
            ax.add_patch(S.Rectangle((r - 0.42, level - 0.93), 0.84, 0.86, lw=S.LW_THIN, zorder=2,
                                     facecolor=S.WITNESS["mid"] if hot else S.RESIDUAL["light"],
                                     edgecolor=S.WITNESS["dark"] if hot else S.RESIDUAL["mid"]))
    if ghost:
        ax.add_patch(S.Rectangle((ghost[0] - 0.42, ghost[1] - 0.93), 0.84, 0.86, lw=0.55, ls=S.DASH, zorder=2,
                                 facecolor="white", edgecolor=S.WITNESS["dark"]))
    ax.set(xlim=(0.4, N + 0.6), ylim=(0, 4.05), xticks=range(1, N + 1), yticks=range(5))
    f.xlabel(ax, "Residual rank")
    ax.grid(False)
    ax.tick_params(axis="x", length=0, pad=4.0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    unit = 0.90 / (N + 0.2)
    for n, ((a, b), (top, total)) in enumerate(zip(BLOCKS, records), 1):     # recorded statistics per block
        x0, x1 = x + (a + 0.16) * unit, x + (b + 0.04) * unit
        yb = Y + AH + 0.045
        f.line([x0, x0, x1, x1], [yb - 0.022, yb, yb, yb - 0.022], color=S.INK2, lw=S.LW)
        f.text((x0 + x1) / 2, yb + 0.160, f"max {top}")
        f.text((x0 + x1) / 2, yb + 0.062, f"sum {total}")
    f.caption(x + 0.45, letter, title)
    return ax, unit


hot_from, hot_to = (5, 2), (4, 4)
axa, unit = cells(0.275, OBSERVED, "a", "Observed", moved=hot_from)
axb, _ = cells(1.335, decoded, "b", "Decoded", moved=hot_to, ghost=hot_from)
f.ylabel(axa, "Degree", 0.195)
axb.set_yticklabels([])
axb.add_patch(S.FancyArrowPatch((5.05, 2.05), (4.52, 3.50), connectionstyle="arc3,rad=0.38", arrowstyle="-|>",
                                mutation_scale=5, lw=0.7, color=S.WITNESS["dark"], zorder=5))

ax = f.axes(2.585, Y, 0.735, AH + 0.235)
ranks = range(1, N + 1)
ax.plot(ranks, cum_dec, color=S.WITNESS["dark"], marker="s", ms=3.2, mew=0, zorder=3, label="decoded")
ax.plot(ranks, cum_obs, color=S.RESIDUAL["dark"], marker="o", ms=3.0, mfc="white", mew=0.7, lw=0.8, zorder=4,
        label="observed")
ax.set(xlim=(0.6, N + 0.4), ylim=(0, 19.5), xticks=range(1, N + 1), yticks=(0, 4, 8, 12, 16))
f.xlabel(ax, "Residual rank")
f.ylabel(ax, "Prefix sum", 0.245)
ax.text(3.72, 17.2, "+1", fontsize=S.FS_S, ha="center", va="center", color=S.WITNESS["text"])
ax.legend(loc="lower right", bbox_to_anchor=(0.97, 0.035), handlelength=1.1)
f.caption(2.585 + 0.735 / 2 - 0.04, "c", "Prefix sums")

f.save("fig4_block_decoding")
