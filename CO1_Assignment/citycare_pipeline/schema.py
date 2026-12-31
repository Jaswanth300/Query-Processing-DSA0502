"""Task 10: Implement hardened CityCare SQLite schema and test constraints."""

import sqlite3
from pathlib import Path

from config import DB_PATH

DDL_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS DEPARTMENT (
    department_id INTEGER PRIMARY KEY,
    department_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS DOCTOR (
    doctor_id VARCHAR(10) PRIMARY KEY,
    doctor_name VARCHAR(80) NOT NULL,
    department_id INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES DEPARTMENT(department_id)
);

CREATE TABLE IF NOT EXISTS PATIENT (
    patient_id VARCHAR(12) PRIMARY KEY,
    full_name VARCHAR(80) NOT NULL,
    gender CHAR(1) NOT NULL CHECK (gender IN ('M', 'F', 'O', 'U')),
    date_of_birth DATE,
    phone VARCHAR(15),
    registered_on DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS VISIT (
    visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id VARCHAR(12) NOT NULL,
    doctor_id VARCHAR(10),
    department_id INTEGER NOT NULL,
    visit_date DATE NOT NULL,
    fee_amount DECIMAL(8,2) CHECK (fee_amount IS NULL OR fee_amount >= 0),
    visit_mode VARCHAR(12) NOT NULL DEFAULT 'IN_PERSON' CHECK (visit_mode IN ('IN_PERSON', 'TELE')),
    UNIQUE (patient_id, visit_date, department_id),
    FOREIGN KEY (patient_id) REFERENCES PATIENT(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES DOCTOR(doctor_id),
    FOREIGN KEY (department_id) REFERENCES DEPARTMENT(department_id)
);

CREATE TABLE IF NOT EXISTS LAB_REPORT (
    report_id VARCHAR(20) PRIMARY KEY,
    visit_id INTEGER,
    patient_id VARCHAR(12) NOT NULL,
    collected_at DATETIME NOT NULL,
    status VARCHAR(15) NOT NULL DEFAULT 'UNKNOWN',
    FOREIGN KEY (visit_id) REFERENCES VISIT(visit_id),
    FOREIGN KEY (patient_id) REFERENCES PATIENT(patient_id)
);

CREATE TABLE IF NOT EXISTS LAB_RESULT (
    result_id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id VARCHAR(20) NOT NULL,
    test_code VARCHAR(10) NOT NULL,
    value_num REAL,
    unit VARCHAR(15),
    flag VARCHAR(10) NOT NULL CHECK (flag IN ('LOW', 'NORMAL', 'HIGH', 'UNKNOWN')),
    FOREIGN KEY (report_id) REFERENCES LAB_REPORT(report_id)
);

CREATE TABLE IF NOT EXISTS PRESCRIPTION (
    rx_id VARCHAR(12) PRIMARY KEY,
    visit_id INTEGER,
    patient_id VARCHAR(12) NOT NULL,
    dispensed_on DATE NOT NULL,
    total_amount DECIMAL(8,2) NOT NULL CHECK (total_amount >= 0),
    FOREIGN KEY (visit_id) REFERENCES VISIT(visit_id),
    FOREIGN KEY (patient_id) REFERENCES PATIENT(patient_id)
);

CREATE TABLE IF NOT EXISTS RX_ITEM (
    rx_id VARCHAR(12) NOT NULL,
    drug_code VARCHAR(10) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(6,2) NOT NULL CHECK (unit_price >= 0),
    PRIMARY KEY (rx_id, drug_code),
    FOREIGN KEY (rx_id) REFERENCES PRESCRIPTION(rx_id)
);
"""


def create_database(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.executescript(DDL_SQL)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def test_constraints() -> list[tuple[str, str]]:
    conn = create_database(Path(":memory:"))
    conn.execute("INSERT INTO DEPARTMENT VALUES (1, 'Cardiology')")
    conn.execute("INSERT INTO DOCTOR VALUES ('D-11', 'Dr. S. Meena', 1)")
    conn.execute("INSERT INTO PATIENT VALUES ('P1001', 'Ravi Kumar', 'M', '1985-03-14', '9840012345', '2026-10-03')")
    conn.execute("INSERT INTO VISIT (patient_id, doctor_id, department_id, visit_date, fee_amount) VALUES ('P1001', 'D-11', 1, '2026-10-03', 1200.50)")
    conn.execute("INSERT INTO PRESCRIPTION VALUES ('RX-88001', 1, 'P1001', '2026-10-03', 90.00)")
    conn.commit()

    invalid_tests = [
        ("Duplicate PK (PATIENT)", "INSERT INTO PATIENT VALUES ('P1001', 'Dup', 'M', NULL, NULL, '2026-10-03')"),
        ("Invalid gender CHECK", "INSERT INTO PATIENT VALUES ('P1002', 'Bad Gender', 'X', NULL, NULL, '2026-10-03')"),
        ("FK violation (VISIT unknown patient)", "INSERT INTO VISIT (patient_id, doctor_id, department_id, visit_date, fee_amount) VALUES ('P9999', 'D-11', 1, '2026-10-03', 500)"),
        ("Negative fee CHECK", "INSERT INTO VISIT (patient_id, doctor_id, department_id, visit_date, fee_amount) VALUES ('P1001', 'D-11', 1, '2026-10-04', -100)"),
        ("Zero quantity CHECK (RX_ITEM)", "INSERT INTO RX_ITEM VALUES ('RX-88001', 'AMX500', 0, 4.50)"),
    ]

    results = []
    for label, sql in invalid_tests:
        try:
            conn.execute(sql)
            results.append((label, "UNEXPECTEDLY_ACCEPTED"))
        except sqlite3.IntegrityError as exc:
            results.append((label, f"sqlite3.IntegrityError: {exc}"))
    conn.close()
    return results


def main() -> None:
    print("=== Task 10: Schema Constraint Violation Tests ===")
    for label, msg in test_constraints():
        print(f"  [{label}] -> {msg}")


if __name__ == "__main__":
    main()
