import time
import duckdb

start = time.perf_counter()

con = duckdb.connect()
results = con.execute("""
    SELECT date, COUNT(*) AS failures
    FROM read_csv('data/**/*.csv', header=true, ignore_errors=true)
    WHERE failure = 1
    GROUP BY date
    ORDER BY date
""").fetchall()

elapsed = time.perf_counter() - start

print(f"{'Date':<12} {'Failures':>8}")
print("-" * 22)
for row in results:
    print(f"{str(row[0]):<12} {row[1]:>8}")
print("-" * 22)
print(f"\nTotal failure days: {len(results)}")
print(f"Runtime: {elapsed:.3f}s")
