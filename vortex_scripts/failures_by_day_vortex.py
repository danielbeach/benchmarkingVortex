import time
from collections import defaultdict
from pathlib import Path

import pyarrow.compute as pc
import vortex
import vortex.expr as ve

start = time.perf_counter()

src = Path("data_vortex")
counts: dict[str, int] = defaultdict(int)

failure_expr = ve.column("failure") == ve.literal(vortex.int_(64), 1)

for vortex_file in sorted(src.rglob("*.vortex")):
    vf = vortex.open(str(vortex_file))
    arr = vf.scan(["date"], expr=failure_expr).read_all()
    # to_arrow_array() returns a ChunkedArray of struct type; extract the date column
    dates = pc.struct_field(arr.to_arrow_array(), "date")
    for val in dates:
        counts[str(val.as_py())] += 1

results = sorted(counts.items())
elapsed = time.perf_counter() - start

print(f"{'Date':<12} {'Failures':>8}")
print("-" * 22)
for date, count in results:
    print(f"{date:<12} {count:>8}")
print("-" * 22)
print(f"\nTotal failure days: {len(results)}")
print(f"Runtime: {elapsed:.3f}s")
