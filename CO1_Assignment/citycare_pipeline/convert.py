"""Task 11 (Part 2): Export integrated SQLite data to JSON/CSV/XML, round-trip test, and benchmark."""

import csv
import json
import sqlite3
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from config import DB_PATH, OUTPUTS_DIR


def run_conversions(db_path: Path = DB_PATH, out_dir: Path = OUTPUTS_DIR / "exports") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    # 1. Export patient_summary.json
    patients = [dict(r) for r in conn.execute("SELECT * FROM PATIENT ORDER BY patient_id").fetchall()]
    for p in patients:
        pid = p["patient_id"]
        p["visits"] = [dict(v) for v in conn.execute("SELECT visit_id, department_id, visit_date, fee_amount FROM VISIT WHERE patient_id=?", (pid,)).fetchall()]
        p["lab_reports"] = [dict(l) for l in conn.execute("SELECT report_id, collected_at, status FROM LAB_REPORT WHERE patient_id=?", (pid,)).fetchall()]
        p["prescriptions"] = [dict(rx) for rx in conn.execute("SELECT rx_id, dispensed_on, total_amount FROM PRESCRIPTION WHERE patient_id=?", (pid,)).fetchall()]

    json_path = out_dir / "patient_summary.json"
    json_path.write_text(json.dumps(patients, indent=2), encoding="utf-8")

    # 2. Export visits_flat.csv
    visits = [
        dict(r)
        for r in conn.execute(
            "SELECT v.visit_id, v.patient_id, p.full_name, d.department_name, v.visit_date, v.fee_amount "
            "FROM VISIT v JOIN PATIENT p ON v.patient_id = p.patient_id "
            "JOIN DEPARTMENT d ON v.department_id = d.department_id ORDER BY v.visit_id"
        ).fetchall()
    ]
    csv_path = out_dir / "visits_flat.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(visits[0].keys()))
        writer.writeheader()
        writer.writerows(visits)

    # 3. Export dispensing_report.xml
    root = ET.Element("dispensing_report")
    for rx in conn.execute("SELECT * FROM PRESCRIPTION ORDER BY rx_id").fetchall():
        node = ET.SubElement(root, "prescription", rx_id=rx["rx_id"], patient_id=rx["patient_id"], date=rx["dispensed_on"])
        tot = ET.SubElement(node, "total_amount")
        tot.text = f"{rx['total_amount']:.2f}"
    xml_path = out_dir / "dispensing_report.xml"
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)
    conn.close()

    # 4. Round-trip test: CSV -> JSON -> CSV
    with open(csv_path, "r", encoding="utf-8") as f:
        orig_rows = list(csv.DictReader(f))
    rt_json = out_dir / "visits_roundtrip.json"
    rt_csv = out_dir / "visits_roundtrip.csv"
    rt_json.write_text(json.dumps(orig_rows, indent=2), encoding="utf-8")
    loaded_rows = json.loads(rt_json.read_text(encoding="utf-8"))
    with open(rt_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(loaded_rows[0].keys()))
        writer.writeheader()
        writer.writerows(loaded_rows)
    with open(rt_csv, "r", encoding="utf-8") as f:
        roundtrip_rows = list(csv.DictReader(f))
    roundtrip_identical = (orig_rows == roundtrip_rows)

    # 5. Benchmark parse times (5-run average)
    def bench_csv():
        with open(csv_path, "r", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def bench_json():
        return json.loads(json_path.read_text(encoding="utf-8"))

    def bench_xml():
        return ET.parse(xml_path).getroot()

    timings = {}
    for label, fn in [("CSV", bench_csv), ("JSON", bench_json), ("XML", bench_xml)]:
        runs = []
        for _ in range(5):
            t0 = time.perf_counter()
            fn()
            runs.append((time.perf_counter() - t0) * 1000)
        timings[label] = round(sum(runs) / len(runs), 4)

    summary = {
        "file_sizes_bytes": {
            "patient_summary.json": json_path.stat().st_size,
            "visits_flat.csv": csv_path.stat().st_size,
            "dispensing_report.xml": xml_path.stat().st_size,
        },
        "avg_parse_ms": timings,
        "roundtrip_identical": roundtrip_identical,
    }
    (out_dir / "conversion_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    print("=== Task 11: Conversion & Round-Trip Summary ===")
    print(json.dumps(run_conversions(), indent=2))


if __name__ == "__main__":
    main()
