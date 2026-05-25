import duckdb
from pathlib import Path
from itertools import islice

BATCH_SIZE = 10
src = Path("data")
dst = Path("data_parquet")

con = duckdb.connect()

# Group CSVs by subfolder, then batch within each
folders = {p for p in src.rglob("*.csv") if not p.name.startswith(".")}
by_folder = {}
for f in folders:
    by_folder.setdefault(f.parent, []).append(f)

for folder, files in by_folder.items():
    files = sorted(files)
    rel_folder = folder.relative_to(src)
    out_dir = dst / rel_folder
    out_dir.mkdir(parents=True, exist_ok=True)

    it = iter(files)
    batch_num = 0
    while batch := list(islice(it, BATCH_SIZE)):
        out_file = out_dir / f"batch_{batch_num:04d}.parquet"
        file_list = [str(f) for f in batch]
        placeholders = ", ".join(f"'{f}'" for f in file_list)
        con.execute(f"""
            COPY (SELECT * FROM read_csv_auto([{placeholders}], union_by_name=true))
            TO '{out_file}' (FORMAT PARQUET)
        """)
        print(f"  {rel_folder}/batch_{batch_num:04d}.parquet  ({len(batch)} files)")
        batch_num += 1

con.close()
print(f"\nDone. Output: {dst}/")
