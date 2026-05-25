import duckdb
import vortex.io
from pathlib import Path

src = Path("data_parquet")
dst = Path("data_vortex")

con = duckdb.connect()

parquet_files = sorted(src.rglob("*.parquet"))

for parquet_file in parquet_files:
    rel = parquet_file.relative_to(src)
    out_file = dst / rel.with_suffix(".vortex")
    out_file.parent.mkdir(parents=True, exist_ok=True)

    arrow_table = con.execute(f"SELECT * FROM read_parquet('{parquet_file}')").arrow()
    vortex.io.write(arrow_table, str(out_file))
    print(f"  {rel} -> {out_file.relative_to(dst)}")

con.close()
print(f"\nDone. Output: {dst}/")
