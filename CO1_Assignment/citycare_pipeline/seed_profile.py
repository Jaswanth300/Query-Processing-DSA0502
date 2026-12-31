"""Task 1: Profile the 6-row CSV seed sample (<=40 lines)."""

import csv
from pathlib import Path

SEED_CSV = """patient_id,full_name,gender,dob,phone,visit_date,department,fee_paid
P1001,"Ravi Kumar",M,14/03/1985,9840012345,2026-10-03,Cardiology,"1,200.50"
P1002,Anitha S,Female,1990-07-21,,03-10-2026,ENT,850
P1003,"Mohammed, Irfan",m,05/11/1978,98400 56789,2026-10-04,Orthopaedics,₹ 1500
P1001,Ravi Kumar,M,14/03/1985,9840012345,2026-10-03,Cardiology,"1,200.50"
P1005,,F,31-12-1999,9791123456,2026/10/05,Paediatrics,600
P1006,Karthik R,Male,,9444098765,05-Oct-2026,General Medicine,NA
"""


def main() -> None:
    rows = list(csv.DictReader(SEED_CSV.strip().splitlines()))
    for col in rows[0]:
        missing = sum(1 for r in rows if not r[col].strip() or r[col].strip() == "NA")
        distinct = len({r[col].strip() for r in rows if r[col].strip()})
        print(f"{col:12s} | missing={missing} | distinct={distinct}")


if __name__ == "__main__":
    main()
