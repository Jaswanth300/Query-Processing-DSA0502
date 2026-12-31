"""Task 5 & Day-4: Generate realistic dirty CSV, JSON, XML, and optional JSONL datasets."""

import argparse
import csv
import json
import random
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

from config import RAW_DIR

FIRST_NAMES = [
    "Ravi", "Anitha", "Mohammed", "Priya", "Karthik", "Sneha", "Arjun",
    "Meera", "Vikram", "Divya", "Suresh", "Lakshmi", "Rahul", "Kavya",
]
LAST_NAMES = ["Kumar", "Nair", "Irfan", "Reddy", "Rao", "Sharma", "Iyer", "Menon"]
DEPARTMENTS = ["Cardiology", "ENT", "Orthopaedics", "Paediatrics", "General Medicine"]
DOCTORS = [
    ("D-11", "Dr. S. Meena", "Cardiology"),
    ("D-12", "Dr. R. Krishnan", "ENT"),
    ("D-13", "Dr. A. Nair", "Orthopaedics"),
    ("D-14", "Dr. P. Lakshmi", "Paediatrics"),
    ("D-15", "Dr. V. Sundar", "General Medicine"),
]
TESTS = [
    ("HB", "Haemoglobin", "g/dL", 13.0, 17.0),
    ("GLU-F", "Fasting Glucose", "mg/dL", 70.0, 110.0),
    ("TSH", "Thyroid Stimulating Hormone", "mIU/L", 0.4, 4.0),
    ("CHOL", "Total Cholesterol", "mg/dL", 120.0, 200.0),
]
DRUGS = [
    ("AMX500", "Amoxicillin 500mg", 4.5),
    ("PCM650", "Paracetamol 650mg", 2.25),
    ("CTZ10", "Cetirizine 10mg", 3.0),
    ("MET500", "Metformin 500mg", 5.5),
    ("ATO10", "Atorvastatin 10mg", 6.0),
]


def format_date_mixed(d: date, rng: random.Random) -> str:
    style = rng.choice(["iso", "dmy_dash", "dmy_dot", "slash", "mon"])
    if style == "iso":
        return d.strftime("%Y-%m-%d")
    if style == "dmy_dash":
        return d.strftime("%d-%m-%Y")
    if style == "dmy_dot":
        return d.strftime("%d.%m.%Y")
    if style == "slash":
        return d.strftime("%Y/%m/%d")
    return d.strftime("%d-%b-%Y")


def format_patient_id(num_id: int, rng: random.Random) -> str:
    return f"P{num_id}" if rng.random() < 0.6 else str(num_id)


def generate_source_a(out_dir: Path, rng: random.Random) -> list[int]:
    patient_nums = list(range(1001, 1161))  # 160 unique patients
    rows = []

    for i in range(190):
        pid_num = patient_nums[i] if i < len(patient_nums) else rng.choice(patient_nums)
        pid = format_patient_id(pid_num, rng)
        fname = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        if rng.random() < 0.15:
            fname = f"{rng.choice(LAST_NAMES)}, {rng.choice(FIRST_NAMES)}"

        gender = rng.choice(["M", "F", "Male", "Female", "m", "f", ""])
        dob = format_date_mixed(date(1965, 1, 1) + timedelta(days=rng.randint(0, 14000)), rng)
        if rng.random() < 0.10:
            dob = ""
        phone = f"98{rng.randint(10000000, 99999999)}"
        if rng.random() < 0.10:
            phone = ""
        visit_date = format_date_mixed(date(2026, 10, 1) + timedelta(days=rng.randint(0, 29)), rng)
        dept = rng.choice(DEPARTMENTS)
        if rng.random() < 0.10:
            dept = ""

        fee_val = rng.choice([500, 600, 850, 1200.50, 1500])
        fee_str = rng.choice([str(fee_val), f"₹ {fee_val}", f"{fee_val:,.2f}", "NA", ""])
        rows.append([pid, fname, gender, dob, phone, visit_date, dept, fee_str])

    for dup in rng.sample(rows[:160], 12):
        rows.append(list(dup))

    csv_path = out_dir / "source_a_opd.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["patient_id", "full_name", "gender", "dob", "phone", "visit_date", "department", "fee_paid"])
        writer.writerows(rows)
        f.write("MALFORMED_ROW_ONLY_TWO_COLS,bad\n")
        f.write("P9999,Broken,M,1990-01-01,999,2026-10-01,ENT,500,EXTRA_COL1,EXTRA_COL2\n")
        f.write(",,,,,,,\n")
        f.write("BAD_ID,MissingCols,M,1992-05-05\n")
        f.write("P9998;semicolon;delimited;row\n")
    return patient_nums


def generate_source_b(out_dir: Path, patient_nums: list[int], rng: random.Random) -> None:
    reports = []
    for idx in range(1, 96):
        pid_num = rng.choice(patient_nums) if idx <= 65 else rng.randint(5001, 5999)
        pid_ref = format_patient_id(pid_num, rng)
        doc_id, doc_name, dept = rng.choice(DOCTORS)
        n_tests = rng.randint(1, 4)
        test_list = []
        for code, name, unit, low, high in rng.sample(TESTS, n_tests):
            val = "pending" if rng.random() < 0.12 else round(rng.uniform(low * 0.8, high * 1.15), 2)
            ref_range = None if rng.random() < 0.12 else {"low": low, "high": high}
            test_list.append({"code": code, "name": name, "value": val, "unit": unit, "ref_range": ref_range})

        report = {
            "lab_report_id": f"LR-202610-{idx:04d}",
            "patient_ref": pid_ref,
            "collected_at": f"2026-10-{rng.randint(1, 28):02d}T{rng.randint(8, 17):02d}:30:00+05:30",
            "tests": test_list,
            "status": rng.choice(["FINAL", "IN_PROGRESS", ""]),
        }
        if rng.random() >= 0.10:
            report["ordered_by"] = {"doctor_id": doc_id, "name": doc_name, "department": dept}
        reports.append(report)

    reports.extend([
        {"lab_report_id": "LR-BAD-1", "patient_ref": None, "tests": "not-a-list"},
        {"lab_report_id": "", "tests": []},
        {"patient_ref": "P1001", "collected_at": "invalid-date", "tests": [{"code": "HB"}]},
        {"lab_report_id": "LR-BAD-4", "tests": None, "status": 12345},
        {"corrupt": True},
    ])

    with open(out_dir / "source_b_labs.json", "w", encoding="utf-8") as f:
        json.dump(reports, f, indent=2)


def generate_source_c(out_dir: Path, patient_nums: list[int], rng: random.Random) -> None:
    root = ET.Element("pharmacy_dispensing", branch="Hospital-B")
    for idx in range(1, 96):
        pid_num = rng.choice(patient_nums) if idx <= 65 else rng.randint(6001, 6999)
        pid_ref = format_patient_id(pid_num, rng)
        disp_date = format_date_mixed(date(2026, 10, 1) + timedelta(days=rng.randint(0, 29)), rng)

        disp = ET.SubElement(root, "dispense", id=f"RX-{88000 + idx}", date=disp_date)
        ET.SubElement(disp, "patient", id=pid_ref, name=f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}")
        items_el = ET.SubElement(disp, "items")

        total_calc = 0.0
        for code, dname, price in rng.sample(DRUGS, rng.randint(1, 5)):
            qty = rng.randint(1, 15)
            total_calc += qty * price
            qty_str = "two" if rng.random() < 0.08 else str(qty)
            it = ET.SubElement(items_el, "item", drug_code=code, qty=qty_str, unit_price=f"{price:.2f}")
            it.text = dname

        if rng.random() >= 0.12:
            tot_el = ET.SubElement(disp, "total", currency="INR")
            tot_el.text = f"{total_calc:.2f}"

    for bad_idx in range(1, 6):
        bad_disp = ET.SubElement(root, "dispense", id=f"RX-BAD-{bad_idx}", date="")
        if bad_idx % 2 == 0:
            ET.SubElement(bad_disp, "patient", id="", name="")
        items_el = ET.SubElement(bad_disp, "items")
        bad_it = ET.SubElement(items_el, "item", drug_code="", qty="-5", unit_price="abc")
        bad_it.text = "Malformed Item"

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out_dir / "source_c_pharmacy.xml", encoding="utf-8", xml_declaration=True)


def generate_source_d_jsonl(out_dir: Path, patient_nums: list[int], rng: random.Random, count: int = 20000) -> None:
    """Day-4 Challenge: Generate >=20,000 telemedicine JSONL sessions with injected defects."""
    jsonl_path = out_dir / "source_d_telemedicine.jsonl"
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for i in range(1, count - 99):
            legacy = f"P{rng.choice(patient_nums)}" if rng.random() >= 0.10 else None
            doc_id, _, dept = rng.choice(DOCTORS)
            fee_val = rng.choice([750.0, 1250.0, 1500.0])
            fee_str = None if rng.random() < 0.06 else f"{fee_val:,.2f} INR".replace(",", ".")
            if fee_str and fee_val >= 1000:
                fee_str = "1.250,00 INR" if fee_val == 1250.0 else "1.500,00 INR"
            elif fee_str:
                fee_str = "750,00 INR"

            rec = {
                "session_id": f"TM-2026-{i:06d}",
                "patient": {
                    "national_id": f"PT-{i % 1500:06d}",
                    "legacy_id": legacy,
                    "name": {"first": rng.choice(FIRST_NAMES), "last": rng.choice(LAST_NAMES)},
                },
                "start_time": f"2026-11-{rng.randint(1, 28):02d}T{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}:00Z",
                "duration_min": str(rng.randint(10, 45)),
                "consultation_fee": fee_str,
                "prescribed": (
                    [{"drug": rng.choice(DRUGS)[1], "qty": None if rng.random() < 0.06 else rng.randint(1, 10)}]
                    if rng.random() < 0.7 else []
                ),
            }
            if rng.random() >= 0.06:
                rec["doctor"] = {"doctor_id": doc_id, "speciality": dept}
            f.write(json.dumps(rec) + "\n")

        for j in range(100):
            f.write(f'{{"broken_json": {j}, "missing_brace": true\n')


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate dirty datasets for CityCare.")
    parser.add_argument("--out-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--include-day4", action="store_true")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    patient_nums = generate_source_a(args.out_dir, rng)
    generate_source_b(args.out_dir, patient_nums, rng)
    generate_source_c(args.out_dir, patient_nums, rng)
    if args.include_day4:
        generate_source_d_jsonl(args.out_dir, patient_nums, rng, count=20000)
    print(f"Generated raw datasets in {args.out_dir} (seed={args.seed}, day4={args.include_day4})")


if __name__ == "__main__":
    main()
