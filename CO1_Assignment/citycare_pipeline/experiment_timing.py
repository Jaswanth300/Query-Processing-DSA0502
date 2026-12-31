"""Task 4: Benchmark standardising 150 mixed-format dates in Python."""

import random
import time
from utils import parse_date


def build_mixed_dates(n: int = 150, seed: int = 42) -> list[str]:
    rng = random.Random(seed)
    samples = [
        "14/03/1985",
        "2026-10-03",
        "03-10-2026",
        "2026/10/05",
        "05-Oct-2026",
        "31.12.1999",
        "bad-date",
        "",
    ]
    return [rng.choice(samples) for _ in range(n)]


def main() -> None:
    dates = build_mixed_dates(150)
    timings = []
    parsed_count = 0
    unparseable_count = 0

    for _ in range(5):
        t0 = time.perf_counter()
        results = [parse_date(d) for d in dates]
        elapsed_ms = (time.perf_counter() - t0) * 1000
        timings.append(elapsed_ms)
        parsed_count = sum(1 for r in results if r is not None)
        unparseable_count = sum(1 for r in results if r is None)

    avg_ms = sum(timings) / len(timings)
    print(f"Total values: {len(dates)} | Parsed: {parsed_count} | Unparseable: {unparseable_count}")
    print(f"5-run timings (ms): {[round(t, 4) for t in timings]}")
    print(f"Average time: {avg_ms:.4f} ms")


if __name__ == "__main__":
    main()
