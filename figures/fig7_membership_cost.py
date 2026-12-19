"""Figure 7: what settling a join costs on BIRD and STATS-CEB.

(a) BIRD question 552: badges per user, and the users whose membership can change the decision (Theorem 9).
(b) Shortest certificate (Theorem 8) as the cap on passing keys loosens, 28 held-out joins.
(c) Costs on the 45 held-out joins that need at least one answer, at their histogram/dictionary caps.
(d) Time to decide every join of a stream with the resident traversal, eight rotations.
Set EQUIJOIN_REPO if this folder is not inside the repository.
"""
import csv
import io
import json
import os
from collections import Counter
from pathlib import Path
from statistics import median
from zipfile import ZipFile

import numpy as np

import style as S

REPO = Path(os.environ.get("EQUIJOIN_REPO") or Path(__file__).resolve().parent.parent)
EVIDENCE = REPO / "evidence"
PILOT, SHARED = {"formula_1", "financial"}, "codebase_community"      # pilot schemas; schema shared with STATS
BUDGET = 100


def read(path):
    with open(path, newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


H, Y, AH = 1.80, 0.475, 1.065
f = S.Figure(S.TXT_W, H)

# ---------------------------------------------------------------- (a) pivotal users of question 552
with ZipFile(REPO / "packing" / "supplement.zip") as archive:
    with archive.open("validation-data/inputs/filtered-key-frequencies.jsonl") as stream:
        badges = json.loads(stream.readline())                            # input-0001: badges per user, unfiltered
assert (badges["table"], badges["column"], badges["predicate"]) == ("badges", "UserId", "TRUE")
weights = sorted((c for _, c in badges["key_frequency_pairs"]), reverse=True)


def pivotal(cap):
    """Keys i with a set T of fewer than `cap` other keys such that BUDGET - w_i < w(T) <= BUDGET."""
    have, total = Counter(weights), 0
    for w, copies in have.items():
        reach = {0}                                                       # masses of at most cap - 1 other keys
        for _ in range(cap - 1):
            reach |= {m + v for m in reach for v, c in have.items() if m + v <= BUDGET and (v != w or c > 1)}
        total += copies * any(BUDGET - w < m for m in reach)
    return total


caps = {1: pivotal(1), 2: pivotal(2)}
assert caps == {1: 18, 2: 5727} and weights[19] == 95
xa, wa = 0.395, 1.215
ax = f.axes(xa, Y, wa, AH)
ax.set(xscale="log", yscale="log", xlim=(0.8, 10 ** 4.75), ylim=(0.75, 10 ** 3.15))
S.log_ticks(ax.xaxis, (0, 1, 2, 3, 4), minor=False)
S.log_ticks(ax.yaxis, (0, 1, 2, 3), minor=False)
ax.fill_between([0.8, caps[2]], 0.1, 1e4, color=S.WITNESS["light"], lw=0, zorder=0)
ax.fill_between([0.8, caps[1]], 0.1, 1e4, color=S.WITNESS["mid"], lw=0, zorder=0, alpha=0.85)
rank = np.arange(1, len(weights) + 1)
keep = [0] + [i for i in range(1, len(weights)) if weights[i] != weights[i - 1] or weights[i] != weights[min(i + 1, len(weights) - 1)]]
keep = sorted(set(keep) | {len(weights) - 1})
ax.plot(rank[keep], np.array(weights)[keep], color=S.RESIDUAL["dark"], lw=1.0, zorder=3)
ax.axhline(BUDGET, color=S.INK, lw=0.6, zorder=2)
ax.plot(20, 95, marker="o", ms=3.8, mfc="white", mec=S.RESIDUAL["dark"], mew=0.8, zorder=5)
ax.annotate("passing user,\n95 badges", (20, 95), xytext=(10 ** 1.95, 10 ** 2.22), fontsize=S.FS_S, ha="left", va="bottom",
            linespacing=0.95, arrowprops=dict(arrowstyle="-", lw=0.5, color=S.INK2, shrinkA=1, shrinkB=2.5, relpos=(0, 0.25)))
ax.text(10 ** 0.56, 10 ** 0.27, f"cap 1:\n{caps[1]}", fontsize=S.FS_S, ha="center", va="center", color=S.WITNESS["text"], linespacing=0.95)
ax.text(10 ** 2.12, 10 ** 0.27, f"cap 2:\n{caps[2]:,}", fontsize=S.FS_S, ha="center", va="center", color=S.WITNESS["text"], linespacing=0.95)
ax.text(10 ** 4.65, 10 ** 1.80, "budget 100", fontsize=S.FS_S, ha="right", va="center")
f.xlabel(ax, "User rank by badges")
f.ylabel(ax, "Badges", 0.275)
f.caption(xa + wa / 2, "a", "Pivotal users, question 552")

# ---------------------------------------------------------------- (b) shortest certificate by cap
held = [r for r in read(EVIDENCE / "acquisition" / "rounding.csv") if r["dataset"] not in PILOT and int(r["exact"]) > 0]
STEPS = ("exact", "one_extra", "ten_extra", "no_count")
curves = [(r["dataset"], r["question"], [int(r[s]) for s in STEPS]) for r in held]
med = lambda rows: [median(c[k] for *_, c in rows) for k in range(4)]
other = [c for c in curves if c[0] != SHARED]
assert len(curves) == 28 and med(curves) == [1, 35, 1174.5, 17715] and med(other) == [1, 3, 4, 9.5] and len(other) == 10
xb, wb = 2.020, 1.395
ax = f.axes(xb, Y, wb, AH)
ax.set(yscale="log", xlim=(-0.32, 3.42), ylim=(10 ** -1.2, 10 ** 6.35))
S.log_ticks(ax.yaxis, (0, 1, 2, 3, 4, 5), minor=False)
for name, question, c in curves:
    star = question == "552"
    col = S.OURS if name == SHARED else S.OTHER
    ax.plot(range(4), c, color=S.INK if star else col["mid"], lw=0.9 if star else 0.55, ls=S.DASH if star else "-",
            zorder=4 if star else 2)
for rows, col, mark in ((curves, S.OURS, "o"), (other, S.OTHER, "s")):
    ax.plot(range(4), med(rows), color=col["dark"], lw=1.2, marker=mark, ms=3.6, mew=0, zorder=5)
for rows, col, y in ((curves, S.OURS, 10 ** 5.85), (other, S.OTHER, 10 ** -0.70)):       # medians
    for k, v in enumerate(med(rows)):
        ax.text(k, y, f"{v:,g}" if v < 1000 or v % 1 else f"{v:,.0f}", fontsize=S.FS_S, ha="center", va="center",
                color=col["text"])
ax.text(-0.22, 10 ** 4.95, "question 552", fontsize=S.FS_S, ha="left", va="center")
ax.set_xticks(range(4), ["$m$", "$m$ + 1", "$m$ + 10", "none"])
f.xlabel(ax, "Cap on passing keys")
f.ylabel(ax, "Answers needed", 0.280)
f.caption(xb + wb / 2, "b", "Shortest certificate, 28 joins")
x = xb - 0.12
for s, col, mark, width in (("all 28", S.OURS, "o", 0.50), ("10 outside Stack Exchange", S.OTHER, "s", 1)):
    y = Y + AH + 0.130
    f.line([x, x + 0.200], [y, y], color=col["dark"], lw=1.2)
    f.c.plot(x + 0.100, y, marker=mark, ms=3.6, mew=0, color=col["dark"], zorder=3)
    f.text(x + 0.240, y, s, ha="left")
    x += width + 0.24

# ---------------------------------------------------------------- (c) distribution of costs on the difficult joins
hard = [r for r in read(EVIDENCE / "discovery" / "online-budget.csv") if r["db"] not in PILOT and int(r["offline_at_m"]) > 0]
assert len(hard) == 45
xc, wc = 3.800, 1.250
ax = f.axes(xc, Y, wc, AH)
ax.set(xscale="log", xlim=(0.8, 10 ** 5.1), ylim=(0, 47), yticks=(0, 15, 30, 45))
S.log_ticks(ax.xaxis, (0, 1, 2, 3, 4, 5), minor=False)
ax.axvline(64, color=S.INK, lw=0.6, zorder=2)
for column, col, dash, at64, (tx, ty), s in (
        ("offline_combined", S.OURS, "-", 36, (10 ** 1.97, 19.5), "certificate"),
        ("actual_descending_combined", S.RESIDUAL, (0, (3.2, 1.2)), 27, (10 ** 1.97, 14.0), "heaviest first"),
        ("worst_combined", S.WITNESS, (0, (1.2, 1.0)), 24, (10 ** 1.97, 8.5), "worst case")):
    v = np.sort([int(r[column]) for r in hard])
    assert (v <= 64).sum() == at64
    xs, n = np.unique(np.maximum(v, 0.8), return_counts=True)
    ax.step(np.r_[0.8, xs, 1e6], np.r_[0, np.cumsum(n), 45], where="post", color=col["dark"], ls=dash, lw=1.0, zorder=4)
    ax.plot(64, at64, marker="o", ms=3.0, mew=0, color=col["dark"], zorder=5)
    ax.text(tx, ty, f"{s}: {at64}", fontsize=S.FS_S, ha="left", va="center", color=col["text"])
ax.text(10 ** 1.97, 3.0, "within 64", fontsize=S.FS_S, ha="left", va="center")
f.xlabel(ax, "Membership answers")
f.ylabel(ax, "Joins settled", 0.215)
f.caption(xc + wc / 2 - 0.02, "c", "Cost on 45 joins")

# ---------------------------------------------------------------- (d) time to decide
summary = {(r["cohort"], r["policy"]): r for r in read(REPO / "experiments/fresh_join/multiway_joins/summary.csv")}
xd, wd = 5.700, S.TXT_W - 5.700 - 0.045
ax = f.axes(xd, Y, wd, AH)
POLICIES = [("head_resume", "Heavy keys\nfirst", S.OURS), ("natural_resume", "Key order", S.RESIDUAL),
            ("indexed_keys", "Index scan,\nreject only", S.OTHER)]
for n, (policy, _, col) in enumerate(POLICIES):
    for cohort, mark, dy in (("full", "o", -0.17), ("subplan", "s", 0.17)):
        r = summary[cohort, policy]
        mid, lo, hi = (float(r[k]) for k in ("median_ms", "min_ms", "max_ms"))
        shown = f"{mid:,.0f}"
        ax.plot([lo, hi], [n + dy] * 2, color=col["dark"], lw=0.8, zorder=3)
        ax.plot(mid, n + dy, marker=mark, ms=4.0, mew=0.8, mfc=col["dark"] if cohort == "full" else "white",
                mec=col["dark"], zorder=4)
        side = 1 if mid < 1000 else -1
        ax.text((hi if side > 0 else lo) * 1.18 ** side, n + dy, shown, fontsize=S.FS_S, ha="left" if side > 0 else "right",
                va="center")
ax.set(xscale="log", xlim=(20, 2600), ylim=(2.55, -0.55))
S.log_ticks(ax.xaxis, (2, 3), minor=False)
ax.set_xticks([30, 100, 300, 1000], ["30", "100", "300", "1,000"])
ax.set_yticks(range(3), [p[1] for p in POLICIES], linespacing=0.95)
ax.tick_params(axis="y", length=0)
ax.grid(False, axis="y")
y, x = Y + AH + 0.130, xd - 0.30
for mark, face, s, width in (("o", S.INK2, "86 full joins", 0.80), ("s", "white", "1,519 others", 0)):
    f.c.plot(x, y, marker=mark, ms=4.0, mew=0.8, mfc=face, mec=S.INK2)
    f.text(x + 0.075, y, s, ha="left")
    x += width
f.xlabel(ax, "Stream time (ms)")
f.caption(xd + wd / 2 - 0.15, "d", "Deciding every join")

f.save("fig7_membership_cost")
