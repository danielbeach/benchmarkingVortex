import time
import pyarrow.dataset as ds
import datafusion

start = time.perf_counter()

ctx = datafusion.SessionContext()
ctx.register_dataset("transactions", ds.dataset("data_parquet", format="parquet"))

results = ctx.sql("""
    SELECT date, COUNT(*) AS failures
    FROM transactions
    WHERE failure = 1
    GROUP BY date
    ORDER BY date
""").collect()

elapsed = time.perf_counter() - start

print(f"{'Date':<12} {'Failures':>8}")
print("-" * 22)
for batch in results:
    dates = batch.column(0)
    counts = batch.column(1)
    for i in range(batch.num_rows):
        print(f"{str(dates[i].as_py()):<12} {counts[i].as_py():>8}")
print("-" * 22)
print(f"\nTotal failure days: {sum(b.num_rows for b in results)}")
print(f"Runtime: {elapsed:.3f}s")
