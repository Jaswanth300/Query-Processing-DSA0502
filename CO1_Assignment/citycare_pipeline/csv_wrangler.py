"""Task 7: Read, profile, clean, deduplicate, and reconcile Source A (CSV)."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from config import CANONICAL_CSV_COLUMNS, OUTPUTS_DIR, SOURCE_A_CSV
from utils import (
    clean_phone,
    normalise_gender,
    normalise_patient_id,
    parse_amount,
    parse_date,
    standardise_name,
)


def run_csv_wrangler(input_csv: Path = SOURCE_A_CSV, out_dir: Path = OUTPUTS_DIR / "csv") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    clean_rows = []
    rejected_rows = []
    seen_keys = set()
    duplicates_removed = 0
    input_rows = 0
    missing_counts = Counter()
    dept_counts = Counter()
    dept_fees = defaultdict(float)

    with open(input_csv, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        num_cols = len(header)

        for row in reader:
            if not any(cell.strip() for cell in row):
                input_rows += 1
                rejected_rows.append({"raw_row": "|".join(row), "reason": "BLANK_ROW"})
                continue
            input_rows += 1
            if len(row) != num_cols:
                rejected_rows.append({"raw_row": "|".join(row), "reason": f"WRONG_COLUMN_COUNT_{len(row)}"})
                continue

            rec = dict(zip(header, row))
            for col in header:
                if not rec[col].strip() or rec[col].strip().upper() == "NA":
                    missing_counts[col] += 1
            if rec["department"].strip():
                dept_counts[rec["department"].strip()] += 1

            pid = normalise_patient_id(rec["patient_id"])
            name = standardise_name(rec["full_name"])
            gender = normalise_gender(rec["gender"])
            dob = parse_date(rec["dob"])
            phone = clean_phone(rec["phone"])
            visit_date = parse_date(rec["visit_date"])
            dept = rec["department"].strip() or None
            fee = parse_amount(rec["fee_paid"])

            reasons = []
            if not pid:
                reasons.append("INVALID_PATIENT_ID")
            if not name:
                reasons.append("MISSING_FULL_NAME")
            if not visit_date:
                reasons.append("INVALID_VISIT_DATE")
            if not dept:
                reasons.append("MISSING_DEPARTMENT")

            if reasons:
                rejected_rows.append({"raw_row": json.dumps(rec), "reason": ";".join(reasons)})
                continue

            dedup_key = (pid, visit_date, dept)
            if dedup_key in seen_keys:
                duplicates_removed += 1
                continue
            seen_keys.add(dedup_key)

            clean_rec = {
                "patient_id": pid,
                "full_name": name,
                "gender": gender or "U",
                "dob": dob or "",
                "phone": phone or "",
                "visit_date": visit_date,
                "department": dept,
                "fee_paid": f"{fee:.2f}" if fee is not None else "",
            }
            clean_rows.append(clean_rec)
            if fee is not None:
                dept_fees[dept] += fee

    with open(out_dir / "clean_visits.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CANONICAL_CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(clean_rows)

    with open(out_dir / "rejected_visits.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["raw_row", "reason"])
        writer.writeheader()
        writer.writerows(rejected_rows)

    reconciled = input_rows == (len(clean_rows) + len(rejected_rows) + duplicates_removed)
    summary = {
        "input_rows": input_rows,
        "clean_rows": len(clean_rows),
        "rejected_rows": len(rejected_rows),
        "duplicates_removed": duplicates_removed,
        "reconciled": reconciled,
        "unique_patients": len({r["patient_id"] for r in clean_rows}),
        "missing_counts": dict(missing_counts),
        "top_departments": dept_counts.most_common(5),
        "dept_fees": {k: round(v, 2) for k, v in sorted(dept_fees.items())},
    }
    (out_dir / "csv_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    summary = run_csv_wrangler()
    print("=== Task 7: CSV Wrangler Summary ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
