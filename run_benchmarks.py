import subprocess
import re
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

BENCHMARKS = [
    # (label, group, script_path)
    ("DuckDB",      "CSV",     "failures_by_day.py"),
    ("Polars",      "CSV",     "failures_by_day_polars.py"),
    ("DataFusion",  "CSV",     "failures_by_day_datafusion.py"),
    ("DuckDB",      "Parquet", "parquet_scripts/failures_by_day_duckdb.py"),
    ("Polars",      "Parquet", "parquet_scripts/failures_by_day_polars.py"),
    ("DataFusion",  "Parquet", "parquet_scripts/failures_by_day_datafusion.py"),
    ("DuckDB",      "Vortex",  "vortex_scripts/failures_by_day_duckdb.py"),
    ("Polars",      "Vortex",  "vortex_scripts/failures_by_day_polars.py"),
    ("PyArrow",     "Vortex",  "vortex_scripts/failures_by_day_pyarrow.py"),
    ("Vortex",      "Vortex",  "vortex_scripts/failures_by_day_vortex.py"),
]

RUNTIME_RE = re.compile(r"Runtime:\s*([\d.]+)s")

def run_benchmark(script: str) -> float | None:
    result = subprocess.run(
        [sys.executable, script],
        capture_output=True, text=True, cwd=Path(__file__).parent
    )
    if result.returncode != 0:
        print(f"  ERROR in {script}:\n{result.stderr[-500:]}")
        return None
    m = RUNTIME_RE.search(result.stdout)
    if not m:
        print(f"  No runtime found in output of {script}")
        return None
    return float(m.group(1))

def main():
    results = []
    for engine, group, script in BENCHMARKS:
        print(f"Running {group:8s} / {engine:12s} ...", end=" ", flush=True)
        t = run_benchmark(script)
        if t is not None:
            print(f"{t:.3f}s")
        results.append((engine, group, t))

    groups = ["CSV", "Parquet", "Vortex"]
    engines = sorted({e for e, _, _ in results if _ is not None})

    # build matrix: engines x groups
    data: dict[str, dict[str, float | None]] = {e: {} for e in engines}
    for engine, group, t in results:
        data.setdefault(engine, {})[group] = t

    # ── plot ──────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    n_groups = len(groups)
    n_engines = len(engines)
    bar_w = 0.7 / n_engines
    x = np.arange(n_groups)

    colors = ["#e94560", "#0f3460", "#533483", "#b5179e", "#4cc9f0", "#f72585"]

    for i, engine in enumerate(engines):
        vals = [data[engine].get(g) for g in groups]
        offsets = x + (i - n_engines / 2 + 0.5) * bar_w
        bars = ax.bar(
            offsets,
            [v if v is not None else 0 for v in vals],
            width=bar_w * 0.9,
            color=colors[i % len(colors)],
            label=engine,
            alpha=0.9,
            edgecolor="white",
            linewidth=0.4,
        )
        for bar, val in zip(bars, vals):
            if val is not None and val > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.01,
                    f"{val:.2f}s",
                    ha="center", va="bottom",
                    fontsize=7.5, color="white", fontweight="bold",
                )

    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=14, color="white", fontweight="bold")
    ax.set_ylabel("Runtime (seconds)", fontsize=12, color="#aaaaaa")
    ax.set_title("failures_by_day benchmark — CSV vs Parquet vs Vortex", fontsize=15, color="white", pad=18)
    ax.tick_params(colors="#aaaaaa")
    ax.spines["bottom"].set_color("#444")
    ax.spines["left"].set_color("#444")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.yaxis.grid(True, linestyle="--", alpha=0.3, color="#888")
    ax.set_axisbelow(True)
    legend = ax.legend(
        title="Engine", title_fontsize=10,
        fontsize=9, facecolor="#0f3460", edgecolor="#444",
        labelcolor="white",
    )
    legend.get_title().set_color("white")

    plt.tight_layout()
    out = Path(__file__).parent / "benchmark_results.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    print(f"\nChart saved → {out}")
    plt.show()

if __name__ == "__main__":
    main()
