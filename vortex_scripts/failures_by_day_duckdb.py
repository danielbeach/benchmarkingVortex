import time
from pathlib import Path

import duckdb
import pyarrow as pa
import vortex

start = time.perf_counter()

src = Path("data_vortex")
tables = []

for vortex_file in sorted(src.rglob("*.vortex")):
    vf = vortex.open(str(vortex_file))
    arr = vf.scan(["date", "failure"]).read_all()
    chunked = arr.to_arrow_array()
    tables.append(
        pa.Table.from_batches(
            [pa.RecordBatch.from_struct_array(chunk) for chunk in chunked.chunks]
        )
    )

combined = pa.concat_tables(tables)

con = duckdb.connect()
con.register("transactions", combined)
results = con.execute("""
    SELECT date, COUNT(*) AS failures
    FROM transactions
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
