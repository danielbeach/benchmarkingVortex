import time
import polars as pl

start = time.perf_counter()

results = (
    pl.scan_csv("data/**/*.csv", ignore_errors=True)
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
