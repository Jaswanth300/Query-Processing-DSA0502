"""Task 11 (Part 1): Integrate CSV, JSON, and XML into the SQLite database."""

import csv
import json
import sqlite3
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from config import DB_PATH, OUTPUTS_DIR
from schema import create_database


def run_integration(db_path: Path = DB_PATH) -> dict:
    conn = create_database(db_path)

    # 1. Seed Departments & Doctors
    depts = ["Cardiology", "ENT", "Orthopaedics", "Paediatrics", "General Medicine"]
    dept_map = {}
    for idx, name in enumerate(depts, start=1):
        conn.execute("INSERT INTO DEPARTMENT VALUES (?, ?)", (idx, name))
        dept_map[name] = idx

    doctors = [
        ("D-11", "Dr. S. Meena", 1),
        ("D-12", "Dr. R. Krishnan", 2),
        ("D-13", "Dr. A. Nair", 3),
        ("D-14", "Dr. P. Lakshmi", 4),
        ("D-15", "Dr. V. Sundar", 5),
    ]
    conn.executemany("INSERT INTO DOCTOR VALUES (?, ?, ?)", doctors)

    # 2. Load Patients and Visits from clean_visits.csv
    patient_visits = {}
    visits_loaded = 0
    with open(OUTPUTS_DIR / "csv" / "clean_visits.csv", "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pid = row["patient_id"]
            if pid not in patient_visits:
                conn.execute(
                    "INSERT INTO PATIENT VALUES (?, ?, ?, ?, ?, ?)",
                    (pid, row["full_name"], row["gender"], row["dob"] or None, row["phone"] or None, row["visit_date"]),
                )
                patient_visits[pid] = []
            dept_id = dept_map.get(row["department"])
            fee = float(row["fee_paid"]) if row["fee_paid"] else None
            try:
                cur = conn.execute(
                    "INSERT INTO VISIT (patient_id, doctor_id, department_id, visit_date, fee_amount) VALUES (?, ?, ?, ?, ?)",
                    (pid, None, dept_id, row["visit_date"], fee),
                )
                visits_loaded += 1
                patient_visits[pid].append((cur.lastrowid, row["visit_date"]))
            except sqlite3.IntegrityError:
                pass

    def match_visit(pid: str, target_date: str) -> tuple[str, int | None]:
        if pid not in patient_visits:
            return "orphan", None
        candidates = patient_visits[pid]
        td = datetime.strptime(target_date, "%Y-%m-%d")
        within_7d = [
            (abs((td - datetime.strptime(vd, "%Y-%m-%d")).days), vid)
            for vid, vd in candidates
            if abs((td - datetime.strptime(vd, "%Y-%m-%d")).days) <= 7
        ]
        if not within_7d:
            return "matched_patient_no_recent_visit", candidates[0][0]
        within_7d.sort()
        if len(within_7d) > 1 and within_7d[0][0] == within_7d[1][0]:
            return "ambiguous", within_7d[0][1]
        return "matched", within_7d[0][1]

    # 3. Integrate Lab Results (JSON)
    lab_stats = {"matched": 0, "orphan": 0, "ambiguous": 0}
    with open(OUTPUTS_DIR / "json" / "lab_results_flat.json", "r", encoding="utf-8") as f:
        lab_rows = json.load(f)

    seen_reports = set()
    labs_loaded = 0
    for r in lab_rows:
        rid = r["report_id"]
        pid = r["patient_id"]
        if rid not in seen_reports:
            status_link, vid = match_visit(pid, r["collected_date"])
            if status_link == "orphan":
                lab_stats["orphan"] += 1
                continue
            elif status_link == "ambiguous":
                lab_stats["ambiguous"] += 1
            else:
                lab_stats["matched"] += 1
            conn.execute(
                "INSERT INTO LAB_REPORT VALUES (?, ?, ?, ?, ?)",
                (rid, vid, pid, r["collected_date"], "FINAL"),
            )
            seen_reports.add(rid)
        if rid in seen_reports:
            conn.execute(
                "INSERT INTO LAB_RESULT (report_id, test_code, value_num, unit, flag) VALUES (?, ?, ?, ?, ?)",
                (rid, r["test_code"], r["value_num"], r["unit"], r["flag"]),
            )
            labs_loaded += 1

    # 4. Integrate Pharmacy Dispensing (XML)
    rx_stats = {"matched": 0, "orphan": 0, "ambiguous": 0}
    tree = ET.parse(OUTPUTS_DIR / "xml" / "dispensing_clean.xml")
    rx_loaded = 0
    rx_items_loaded = 0
    for disp in tree.getroot().findall("dispense"):
        rx_id = disp.attrib["id"]
        pid = disp.attrib["patient_id"]
        disp_date = disp.attrib["date"]
        tot = float(disp.findtext("total"))
        status_link, vid = match_visit(pid, disp_date)
        if status_link == "orphan":
            rx_stats["orphan"] += 1
            continue
        elif status_link == "ambiguous":
            rx_stats["ambiguous"] += 1
        else:
            rx_stats["matched"] += 1

        conn.execute("INSERT INTO PRESCRIPTION VALUES (?, ?, ?, ?, ?)", (rx_id, vid, pid, disp_date, tot))
        rx_loaded += 1
        for it in disp.findall("./items/item"):
            try:
                conn.execute(
                    "INSERT INTO RX_ITEM VALUES (?, ?, ?, ?)",
                    (rx_id, it.attrib["drug_code"], int(it.attrib["qty"]), float(it.attrib["unit_price"])),
                )
                rx_items_loaded += 1
            except sqlite3.IntegrityError:
                pass

    conn.commit()
    conn.close()

    summary = {
        "patients_loaded": len(patient_visits),
        "visits_loaded": visits_loaded,
        "lab_reports_loaded": len(seen_reports),
        "lab_results_loaded": labs_loaded,
        "prescriptions_loaded": rx_loaded,
        "rx_items_loaded": rx_items_loaded,
        "lab_linkage": lab_stats,
        "rx_linkage": rx_stats,
    }
    (OUTPUTS_DIR / "exports" / "integration_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    print("=== Task 11: Integration Summary ===")
    print(json.dumps(run_integration(), indent=2))


if __name__ == "__main__":
    main()
