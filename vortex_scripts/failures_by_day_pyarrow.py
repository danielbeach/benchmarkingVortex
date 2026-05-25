import time
from collections import defaultdict
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import vortex

start = time.perf_counter()

src = Path("data_vortex")
counts: dict[str, int] = defaultdict(int)

for vortex_file in sorted(src.rglob("*.vortex")):
    vf = vortex.open(str(vortex_file))
    arr = vf.scan(["date", "failure"]).read_all()
    chunked = arr.to_arrow_array()
    table = pa.Table.from_batches(
        [pa.RecordBatch.from_struct_array(chunk) for chunk in chunked.chunks]
    )
    filtered = table.filter(pc.equal(table["failure"], 1))
    for val in filtered["date"].to_pylist():
        counts[str(val)] += 1

results = sorted(counts.items())
elapsed = time.perf_counter() - start

print(f"{'Date':<12} {'Failures':>8}")
print("-" * 22)
for date, count in results:
    print(f"{date:<12} {count:>8}")
print("-" * 22)
print(f"\nTotal failure days: {len(results)}")
print(f"Runtime: {elapsed:.3f}s")
