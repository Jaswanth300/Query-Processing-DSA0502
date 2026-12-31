"""Generate realistic dirty CSV, JSON, and XML datasets for Task 5."""

import argparse
import csv
import json
import random
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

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


def generate_source_a(out_dir: Path, rng: random.Random):
    """Generate Source A (OPD Registration & Billing CSV) with >=200 rows."""
    patient_nums = list(range(1001, 1161))  # 160 unique patients (>= 150)
    rows = []

    # 190 normal/varied rows first, then 12 duplicate rows (>= 5%) -> 202 valid-shape rows + 5 malformed
    for i in range(190):
        pid_num = patient_nums[i] if i < len(patient_nums) else rng.choice(patient_nums)
        pid = format_patient_id(pid_num, rng)
        fname = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        if rng.random() < 0.15:
            fname = f"{rng.choice(LAST_NAMES)}, {rng.choice(FIRST_NAMES)}"  # embedded comma

        gender = rng.choice(["M", "F", "Male", "Female", "m", "f", ""])
        dob = format_date_mixed(date(1965, 1, 1) + timedelta(days=rng.randint(0, 14000)), rng)
        phone = f"98{rng.randint(10000000, 99999999)}"
        if rng.random() < 0.10:  # >= 8% missing values in phone
            phone = ""
        visit_date = format_date_mixed(date(2026, 10, 1) + timedelta(days=rng.randint(0, 29)), rng)
        dept = rng.choice(DEPARTMENTS)
        if rng.random() < 0.10:  # >= 8% missing values in dept
            dept = ""

        fee_val = rng.choice([500, 600, 850, 1200.50, 1500])
        fee_str = rng.choice([str(fee_val), f"₹ {fee_val}", f"{fee_val:,.2f}", "NA", ""])
        if rng.random() < 0.10:  # >= 8% missing values in dob
            dob = ""

        rows.append([pid, fname, gender, dob, phone, visit_date, dept, fee_str])

    # Inject >= 5% duplicate rows (12 duplicates)
    for dup in rng.sample(rows[:160], 12):
        rows.append(list(dup))

    csv_path = out_dir / "source_a_opd.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["patient_id", "full_name", "gender", "dob", "phone", "visit_date", "department", "fee_paid"])
        writer.writerows(rows)
        # Inject 5 deliberately malformed rows (wrong column counts / empty / broken delimiter)
        f.write("MALFORMED_ROW_ONLY_TWO_COLS,bad\n")
        f.write("P9999,Broken,M,1990-01-01,999,2026-10-01,ENT,500,EXTRA_COL1,EXTRA_COL2\n")
        f.write(",,,,,,,\n")
        f.write("BAD_ID,MissingCols,M,1992-05-05\n")
        f.write("P9998;semicolon;delimited;row\n")

    return patient_nums


def generate_source_b(out_dir: Path, patient_nums: list, rng: random.Random):
    """Generate Source B (Laboratory JSON) with 100 reports (>=60% linked, 5 malformed)."""
    reports = []
    for idx in range(1, 96):  # 95 structured reports + 5 deliberately malformed = 100
        # 68% linked to Source A, 32% orphans
        pid_num = rng.choice(patient_nums) if idx <= 65 else rng.randint(5001, 5999)
        pid_ref = format_patient_id(pid_num, rng)
        doc_id, doc_name, dept = rng.choice(DOCTORS)
        n_tests = rng.randint(1, 4)  # avg ~2.5 tests (>= 2)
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
        if rng.random() >= 0.10:  # >= 10% missing ordered_by block
            report["ordered_by"] = {"doctor_id": doc_id, "name": doc_name, "department": dept}
        reports.append(report)

    # 5 deliberately malformed JSON records (missing required keys / bad types)
    malformed_reports = [
        {"lab_report_id": "LR-BAD-1", "patient_ref": None, "tests": "not-a-list"},
        {"lab_report_id": "", "tests": []},
        {"patient_ref": "P1001", "collected_at": "invalid-date", "tests": [{"code": "HB"}]},
        {"lab_report_id": "LR-BAD-4", "tests": None, "status": 12345},
        {"corrupt": True},
    ]
    reports.extend(malformed_reports)

    json_path = out_dir / "source_b_labs.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(reports, f, indent=2)


def generate_source_c(out_dir: Path, patient_nums: list, rng: random.Random):
    """Generate Source C (Pharmacy XML) with 100 dispensing records (1-5 items, 5 malformed)."""
    root = ET.Element("pharmacy_dispensing", branch="Hospital-B")
    for idx in range(1, 96):  # 95 valid-structure + 5 deliberately malformed = 100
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

        if rng.random() >= 0.12:  # >= 12% missing total element
            tot_el = ET.SubElement(disp, "total", currency="INR")
            tot_el.text = f"{total_calc:.2f}"

    # 5 deliberately malformed dispensing records
    for bad_idx in range(1, 6):
        bad_disp = ET.SubElement(root, "dispense", id=f"RX-BAD-{bad_idx}", date="")
        if bad_idx % 2 == 0:
            ET.SubElement(bad_disp, "patient", id="", name="")
        items_el = ET.SubElement(bad_disp, "items")
        bad_it = ET.SubElement(items_el, "item", drug_code="", qty="-5", unit_price="abc")
        bad_it.text = "Malformed Item"

    xml_path = out_dir / "source_c_pharmacy.xml"
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description="Generate dirty datasets for Task 5.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)

    patient_nums = generate_source_a(args.out_dir, rng)
    generate_source_b(args.out_dir, patient_nums, rng)
    generate_source_c(args.out_dir, patient_nums, rng)
    print(f"Generated datasets in {args.out_dir} with seed={args.seed}")


if __name__ == "__main__":
    main()
