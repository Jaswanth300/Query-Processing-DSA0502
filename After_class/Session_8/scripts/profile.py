"""Profile generated CSV, JSON, and XML datasets and log defect rates for Task 5."""

import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


def classify_date_format(val: str) -> str:
    if not val:
        return "missing"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
        return "YYYY-MM-DD"
    if re.fullmatch(r"\d{2}-\d{2}-\d{4}", val):
        return "DD-MM-YYYY"
    if re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", val):
        return "DD.MM.YYYY"
    if re.fullmatch(r"\d{4}/\d{2}/\d{2}", val):
        return "YYYY/MM/DD"
    if re.fullmatch(r"\d{2}-[A-Za-z]{3}-\d{4}", val):
        return "DD-Mon-YYYY"
    return "other"


def canonical_pid(raw: str) -> str:
    return raw.lstrip("P") if raw else ""


def profile_csv(csv_path: Path):
    rows = []
    malformed = 0
    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if len(row) != len(header) or not row[0].strip():
                malformed += 1
                continue
            rows.append(dict(zip(header, row)))

    total = len(rows) + malformed
    missing = {col: sum(1 for r in rows if not r[col].strip() or r[col].strip() == "NA") for col in header}
    row_tuples = [tuple(r.values()) for r in rows]
    duplicates = len(row_tuples) - len(set(row_tuples))
    unique_patients = {canonical_pid(r["patient_id"]) for r in rows}
    genders = Counter(r["gender"] for r in rows)
    depts = Counter(r["department"] for r in rows)
    date_styles = Counter(classify_date_format(r["visit_date"]) for r in rows)
    id_styles = Counter("P-prefix" if r["patient_id"].startswith("P") else "numeric" for r in rows)

    return {
        "total_records": total,
        "valid_shape_rows": len(rows),
        "malformed": malformed,
        "unique_patients": len(unique_patients),
        "patient_id_set": unique_patients,
        "duplicates": duplicates,
        "missing": missing,
        "genders": dict(genders),
        "departments": dict(depts),
        "date_styles": dict(date_styles),
        "id_styles": dict(id_styles),
    }


def profile_json(json_path: Path, source_a_pids: set):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    malformed = 0
    missing = Counter()
    statuses = Counter()
    id_styles = Counter()
    linked = 0
    test_counts = []

    for rec in data:
        if not isinstance(rec, dict) or not rec.get("lab_report_id") or not isinstance(rec.get("tests"), list) or not rec["tests"]:
            malformed += 1
            continue
        pref = rec.get("patient_ref", "")
        if not pref:
            missing["patient_ref"] += 1
        else:
            id_styles["P-prefix" if str(pref).startswith("P") else "numeric"] += 1
            if canonical_pid(str(pref)) in source_a_pids:
                linked += 1
        if "ordered_by" not in rec:
            missing["ordered_by"] += 1
        if not rec.get("status"):
            missing["status"] += 1
        statuses[rec.get("status") or "<missing>"] += 1
        test_counts.append(len(rec["tests"]))
        for t in rec["tests"]:
            if t.get("ref_range") is None:
                missing["tests[].ref_range"] += 1

    return {
        "total_records": len(data),
        "malformed": malformed,
        "avg_tests": round(sum(test_counts) / len(test_counts), 2) if test_counts else 0,
        "linked_pct": round(100 * linked / len(data), 1),
        "missing": dict(missing),
        "statuses": dict(statuses),
        "id_styles": dict(id_styles),
    }


def profile_xml(xml_path: Path, source_a_pids: set):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    dispenses = root.findall("dispense")

    malformed = 0
    missing = Counter()
    id_styles = Counter()
    date_styles = Counter()
    linked = 0
    item_counts = []

    for d in dispenses:
        pat = d.find("patient")
        if not d.attrib.get("date") or pat is None or not pat.attrib.get("id"):
            malformed += 1
            continue
        pid = pat.attrib["id"]
        id_styles["P-prefix" if pid.startswith("P") else "numeric"] += 1
        date_styles[classify_date_format(d.attrib.get("date", ""))] += 1
        if canonical_pid(pid) in source_a_pids:
            linked += 1
        if d.find("total") is None:
            missing["total"] += 1
        items = d.findall("./items/item")
        item_counts.append(len(items))
        for it in items:
            if not it.attrib.get("qty", "").isdigit():
                missing["non_numeric_qty"] += 1

    return {
        "total_records": len(dispenses),
        "malformed": malformed,
        "min_max_items": (min(item_counts), max(item_counts)) if item_counts else (0, 0),
        "linked_pct": round(100 * linked / len(dispenses), 1),
        "missing": dict(missing),
        "date_styles": dict(date_styles),
        "id_styles": dict(id_styles),
    }


def main():
    parser = argparse.ArgumentParser(description="Profile generated datasets for Task 5.")
    parser.add_argument("--data-dir", type=Path, required=True, help="Directory with generated files")
    args = parser.parse_args()

    csv_prof = profile_csv(args.data_dir / "source_a_opd.csv")
    json_prof = profile_json(args.data_dir / "source_b_labs.json", csv_prof["patient_id_set"])
    xml_prof = profile_xml(args.data_dir / "source_c_pharmacy.xml", csv_prof["patient_id_set"])

    csv_out = {k: v for k, v in csv_prof.items() if k != "patient_id_set"}
    print("=== SOURCE A (CSV) ===")
    print(json.dumps(csv_out, indent=2))
    print("\n=== SOURCE B (JSON) ===")
    print(json.dumps(json_prof, indent=2))
    print("\n=== SOURCE C (XML) ===")
    print(json.dumps(xml_prof, indent=2))


if __name__ == "__main__":
    main()
