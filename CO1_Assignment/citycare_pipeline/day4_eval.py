"""Day-4 D1 & D2: Measure original json.load failure vs streaming line-by-line performance."""

import json
import time
import tracemalloc

from config import OUTPUTS_DIR, SOURCE_D_JSONL
from json_lines_wrangler import run_jsonl_wrangler


def main() -> None:
    # 1. D1: Feed Source D into original json.load approach
    try:
        with open(SOURCE_D_JSONL, "r", encoding="utf-8") as f:
            json.load(f)
        d1_obs = "Unexpectedly succeeded"
    except json.JSONDecodeError as exc:
        d1_obs = f"{type(exc).__name__}: {exc}"

    # 2. D2: Measure streaming line-by-line time and peak memory
    tracemalloc.start()
    t0 = time.perf_counter()
    summary = run_jsonl_wrangler()
    elapsed_ms = (time.perf_counter() - t0) * 1000
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    report = {
        "d1_original_json_load_error": d1_obs,
        "d2_streaming_time_ms": round(elapsed_ms, 2),
        "d2_streaming_peak_kb": round(peak_bytes / 1024, 2),
        "d3_summary": summary,
    }
    (OUTPUTS_DIR / "day4" / "day4_benchmark.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("=== Day-4 D1/D2 Benchmark ===")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
