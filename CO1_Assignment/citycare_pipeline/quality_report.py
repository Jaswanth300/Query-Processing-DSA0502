"""Task 12 (Part 2): Compute before-and-after data quality metrics."""

import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from config import OUTPUTS_DIR, SOURCE_A_CSV, SOURCE_B_JSON, SOURCE_C_XML
from utils import normalise_patient_id, parse_date


def compute_quality_metrics() -> dict:
    # BEFORE metrics (raw CSV + raw XML)
    with open(SOURCE_A_CSV, "r", encoding="utf-8") as f:
        raw_rows = list(csv.reader(f))[1:]
    raw_valid_shape = [r for r in raw_rows if len(r) == 8 and any(c.strip() for c in r)]
    before_complete = sum(1 for r in raw_valid_shape if all(r[i].strip() for i in (0, 1, 5, 6)))
    before_valid_dates = sum(1 for r in raw_valid_shape if r[5].strip() and len(r[5].strip()) == 10 and r[5].strip()[4] == "-")
    before_dups = len(raw_valid_shape) - len({tuple(r) for r in raw_valid_shape})

    # AFTER metrics (clean_visits.csv)
    with open(OUTPUTS_DIR / "csv" / "clean_visits.csv", "r", encoding="utf-8") as f:
        clean_rows = list(csv.DictReader(f))
    after_complete = sum(1 for r in clean_rows if all(r[k] for k in ("patient_id", "full_name", "visit_date", "department")))
    after_valid_dates = sum(1 for r in clean_rows if parse_date(r["visit_date"]) == r["visit_date"])
    after_dups = len(clean_rows) - len({(r["patient_id"], r["visit_date"], r["department"]) for r in clean_rows})

    # Consistency (ID match rate before vs after)
    clean_pids = {r["patient_id"] for r in clean_rows}
    raw_pids = {r[0] for r in raw_valid_shape}
    labs = json.loads(SOURCE_B_JSON.read_text(encoding="utf-8"))
    raw_lab_match = sum(1 for l in labs if isinstance(l, dict) and l.get("patient_ref") in raw_pids)
    after_lab_rows = json.loads((OUTPUTS_DIR / "json" / "lab_results_flat.json").read_text(encoding="utf-8"))
    after_lab_reports = {r["report_id"]: r["patient_id"] for r in after_lab_rows}
    after_lab_match = sum(1 for pid in after_lab_reports.values() if pid in clean_pids)

    # XML total accuracy before vs after
    xml_raw = ET.parse(SOURCE_C_XML).getroot().findall("dispense")
    raw_total_ok = sum(1 for d in xml_raw if d.find("total") is not None)
    xml_clean = ET.parse(OUTPUTS_DIR / "xml" / "dispensing_clean.xml").getroot().findall("dispense")
    clean_total_ok = sum(1 for d in xml_clean if d.find("total") is not None)

    metrics = {
        "before": {
            "completeness_pct": round(100 * before_complete / len(raw_rows), 1),
            "iso_date_validity_pct": round(100 * before_valid_dates / len(raw_rows), 1),
            "duplicate_rate_pct": round(100 * before_dups / len(raw_valid_shape), 1),
            "lab_exact_id_match_pct": round(100 * raw_lab_match / len(labs), 1),
            "xml_total_present_pct": round(100 * raw_total_ok / len(xml_raw), 1),
        },
        "after": {
            "completeness_pct": round(100 * after_complete / len(clean_rows), 1),
            "iso_date_validity_pct": round(100 * after_valid_dates / len(clean_rows), 1),
            "duplicate_rate_pct": round(100 * after_dups / len(clean_rows), 1),
            "lab_canonical_id_match_pct": round(100 * after_lab_match / len(after_lab_reports), 1),
            "xml_total_reconciled_pct": round(100 * clean_total_ok / len(xml_clean), 1),
        },
    }
    (OUTPUTS_DIR / "exports" / "quality_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def main() -> None:
    print("=== Task 12: Before vs After Quality Metrics ===")
    print(json.dumps(compute_quality_metrics(), indent=2))


if __name__ == "__main__":
    main()
