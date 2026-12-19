"""Rebuild every figure: python make_all.py (add --data to recompute data/catalog-bounds.csv first)."""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if "--data" in sys.argv or not (HERE / "data" / "catalog-bounds.csv").exists():
    runpy.run_path(str(HERE / "prepare_data.py"), run_name="__main__")
for script in sorted(HERE.glob("fig[1-7]_*.py")):
    runpy.run_path(str(script), run_name="__main__")
    print(script.stem)
