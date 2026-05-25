import time
import os
import glob

import vortex as vx
import polars as pl

os.environ.setdefault("POLARS_SKIP_CPU_CHECK", "1")

start = time.perf_counter()

files = sorted(glob.glob('data_vortex/**/*.vortex', recursive=True))
lf = pl.concat([
    pl.scan_pyarrow_dataset(vx.open(f).to_dataset())
    for f in files
])

results = (
    lf
    .select("date", "failure")
    .filter(pl.col("failure") == 1)
    .group_by("date")
    .agg(pl.len().alias("failures"))
    .sort("date")
    .collect()
)

elapsed = time.perf_counter() - start

print(f"{'Date':<12} {'Failures':>8}")
print("-" * 22)
for row in results.iter_rows():
    print(f"{str(row[0]):<12} {row[1]:>8}")
print("-" * 22)
print(f"\nTotal failure days: {len(results)}")
print(f"Runtime: {elapsed:.3f}s")
