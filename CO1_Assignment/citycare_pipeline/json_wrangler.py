"""Task 8: Inspect, flatten, and flag nested laboratory JSON reports."""

import json
from collections import Counter, defaultdict
from pathlib import Path

from config import OUTPUTS_DIR, SOURCE_B_JSON
from utils import normalise_patient_id


def walk_schema(obj, prefix: str = "", paths: dict | None = None) -> dict:
    if paths is None:
        paths = defaultdict(set)
    if isinstance(obj, dict):
        for k, v in obj.items():
            nxt = f"{prefix}.{k}" if prefix else k
            paths[nxt].add(type(v).__name__)
            walk_schema(v, nxt, paths)
    elif isinstance(obj, list):
        nxt = f"{prefix}[]"
        for item in obj:
            walk_schema(item, nxt, paths)
    return paths


def compute_flag(value_num: float | None, ref_range: dict | None) -> str:
    if value_num is None or not isinstance(ref_range, dict):
        return "UNKNOWN"
    low = ref_range.get("low")
    high = ref_range.get("high")
    if low is None or high is None:
        return "UNKNOWN"
    if value_num < low:
        return "LOW"
    if value_num > high:
        return "HIGH"
    return "NORMAL"


def run_json_wrangler(input_json: Path = SOURCE_B_JSON, out_dir: Path = OUTPUTS_DIR / "json") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    # Demonstrate json.loads on a sample string as well as json.load on file
    _ = json.loads('{"sample": "ok", "count": 1}')
    with open(input_json, "r", encoding="utf-8") as f:
        reports = json.load(f)

    paths = defaultdict(set)
    for rec in reports:
        walk_schema(rec, "", paths)

    flat_rows = []
    exceptions = []
    flag_by_test = defaultdict(Counter)

    for idx, rec in enumerate(reports):
        if not isinstance(rec, dict):
            exceptions.append({"index": idx, "reason": "NON_DICT_RECORD", "record": rec})
            continue
        report_id = rec.get("lab_report_id")
        pid = normalise_patient_id(str(rec.get("patient_ref"))) if rec.get("patient_ref") else None
        collected_at = rec.get("collected_at")
        tests = rec.get("tests")

        if not report_id or not pid or not collected_at or not isinstance(tests, list) or not tests:
            exceptions.append({"index": idx, "report_id": report_id, "reason": "MISSING_REQUIRED_KEYS_OR_TESTS"})
            continue

        for t in tests:
            if not isinstance(t, dict) or not t.get("code"):
                exceptions.append({"index": idx, "report_id": report_id, "reason": "MALFORMED_TEST_ENTRY"})
                continue
            raw_val = t.get("value")
            try:
                val_num = float(raw_val) if raw_val is not None else None
            except (TypeError, ValueError):
                val_num = None
            flag = compute_flag(val_num, t.get("ref_range"))
            flag_by_test[t["code"]][flag] += 1
            flat_rows.append({
                "report_id": report_id,
                "patient_id": pid,
                "collected_date": str(collected_at)[:10],
                "test_code": t["code"],
                "value_num": val_num,
                "unit": t.get("unit") or "",
                "flag": flag,
            })

    with open(out_dir / "lab_results_flat.json", "w", encoding="utf-8") as f:
        json.dump(flat_rows, f, indent=2, ensure_ascii=False)
    with open(out_dir / "lab_exceptions.json", "w", encoding="utf-8") as f:
        json.dump(exceptions, f, indent=2, ensure_ascii=False)

    summary = {
        "total_reports": len(reports),
        "flattened_tests": len(flat_rows),
        "exceptions": len(exceptions),
        "key_paths": {k: sorted(v) for k, v in sorted(paths.items())},
        "flag_rates": {
            code: {flag: round(100 * cnt / sum(counts.values()), 1) for flag, cnt in counts.items()}
            for code, counts in sorted(flag_by_test.items())
        },
    }
    (out_dir / "json_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    summary = run_json_wrangler()
    print("=== Task 8: JSON Wrangler Summary ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
