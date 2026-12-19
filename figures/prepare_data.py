"""Write data/catalog-bounds.csv: one row per STATS-CEB join with its size under each Table 1 catalog.

Run from a checkout of the equijoin-certificates repository (or set EQUIJOIN_REPO). Needs NumPy and SciPy.
"""
import csv
import io
import json
import os
import sys
from pathlib import Path
from statistics import median
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("EQUIJOIN_REPO") or HERE.parent)
sys.path.insert(0, str(REPO / "packing"))
import bounds  # noqa: E402  (the repository's own solver)

BUDGET = 10_000_000
ROOT = "validation-data/"
with ZipFile(REPO / "packing" / "supplement.zip") as archive:
    with archive.open(ROOT + "inputs/filtered-key-frequencies.jsonl") as stream:
        catalogs = {r["input_id"]: bounds.summary(dict(map(tuple, r["key_frequency_pairs"])), 24)
                    for r in map(json.loads, stream)}                       # 24 named values, three counters
    with archive.open(ROOT + "results/bounds/filtered-comparison.csv") as stream:
        stored = {r["case_id"]: r for r in csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8"))}
with (REPO / "evidence" / "all-cases.csv").open(newline="", encoding="utf-8") as stream:
    cases = list(csv.DictReader(stream))

table = []
for case in cases:
    heads, tails = zip(*(catalogs[i] for i in case["input_ids"].split("|")))
    names = bounds.binary(heads, tails) if len(heads) == 2 else bounds.bounds(heads, tails, node_limit=200)["upper"]
    table.append(dict(case_id=case["case_id"], inputs=len(heads), full=int(bool(case["full_lines"])),
                      observed=int(case["actual"]), names_only=names,
                      degrees_only=int(stored[case["case_id"]]["anonymous"]),
                      packing_witness=int(case["original_lower"]), packing_bound=int(case["original_upper"])))

# Table 1 of the paper, recomputed: median bound/observed (all, full) and certified joins (all, full)
EXPECTED = {"names_only": (4.38, 77.13, 1095, 15), "degrees_only": (2.79, 63.45, 1158, 18),
            "packing_bound": (2.54, 39.95, 1177, 18)}
for column, expected in EXPECTED.items():
    full = [r for r in table if r["full"]]
    got = (round(median(r[column] / r["observed"] for r in table), 2),
           round(median(r[column] / r["observed"] for r in full), 2),
           sum(r[column] <= BUDGET for r in table), sum(r[column] <= BUDGET for r in full))
    assert got == expected, (column, got, expected)
    print(column, got)

out = Path(os.environ.get("FIG_DATA") or HERE / "data")
out.mkdir(parents=True, exist_ok=True)
with (out / "catalog-bounds.csv").open("w", newline="", encoding="utf-8") as stream:
    writer = csv.DictWriter(stream, fieldnames=list(table[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(table)
print(len(table), "joins written")
