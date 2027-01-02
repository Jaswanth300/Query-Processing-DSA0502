"""Online Shopping Multi-Format Data Wrangling (CSV, JSON, XML)."""

import csv
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "outputs"


def create_sample_sources() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Website customer & purchase records (CSV)
    (DATA_DIR / "website_customers.csv").write_text(
        'customer_id,name,email,phone,purchase_date,product,amount\n'
        'C101,"Ananya Rao",ananya@mail.com,98400 11223,14/12/2026,Wireless Mouse,"1,299.00"\n'
        'C102,Karthik M,,9840022334,2026-12-15,USB-C Hub,899\n'
        'C101,"Ananya Rao",ananya@mail.com,98400 11223,14/12/2026,Wireless Mouse,"1,299.00"\n'
        'C103,"Sharma, Vikram",vikram@mail.com,9791133445,16-Dec-2026,Laptop Stand,NA\n',
        encoding="utf-8",
    )

    # 2. Mobile application purchases (JSON)
    mobile_data = [
        {
            "cust_ref": "101",
            "full_name": "ananya rao",
            "contact": {"phone": "+91-9840011223", "email": "ANANYA@MAIL.COM"},
            "order": {"item": "Keyboard", "price": "2499 INR", "date": "2026-12-18"},
        },
        {
            "cust_ref": "C104",
            "full_name": "Meera Nair",
            "contact": {"phone": None, "email": "meera@mail.com"},
            "order": {"item": "Webcam", "price": 1799, "date": "19/12/2026"},
        },
    ]
    (DATA_DIR / "mobile_orders.json").write_text(json.dumps(mobile_data, indent=2), encoding="utf-8")

    # 3. Customer feedback system (XML)
    (DATA_DIR / "feedback.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<feedbacks>\n'
        '  <entry customer_id="C101" date="2026-12-19"><rating>5</rating><comment>Fast delivery</comment></entry>\n'
        '  <entry customer_id="102" date="19.12.2026"><rating>4</rating><comment>Good packaging</comment></entry>\n'
        '  <entry customer_id="C103" date="2026-12-20"><rating>pending</rating><comment></comment></entry>\n'
        '</feedbacks>\n',
        encoding="utf-8",
    )


def norm_id(raw: str) -> str:
    m = re.search(r"(\d+)", raw.strip())
    return f"C{int(m.group(1))}" if m else raw.strip().upper()


def norm_date(raw: str) -> str | None:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(raw.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def norm_phone(raw: str | None) -> str | None:
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    return digits if len(digits) == 10 else None


def norm_amount(raw) -> float | None:
    if raw is None:
        return None
    s = str(raw).replace("INR", "").replace(",", "").strip()
    if not s or s.upper() == "NA":
        return None
    try:
        return round(float(s), 2)
    except ValueError:
        return None


def wrangle_all() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    customers = {}
    purchases = []
    seen_csv = set()
    duplicates_removed = 0

    # 1. Parse & Clean CSV
    with open(DATA_DIR / "website_customers.csv", "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cid = norm_id(row["customer_id"])
            key = (cid, row["purchase_date"], row["product"])
            if key in seen_csv:
                duplicates_removed += 1
                continue
            seen_csv.add(key)

            name = row["name"].strip()
            if "," in name:
                p = [x.strip() for x in name.split(",", 1)]
                name = f"{p[1]} {p[0]}"

            customers[cid] = {
                "customer_id": cid,
                "name": name.title(),
                "email": row["email"].strip().lower() or None,
                "phone": norm_phone(row["phone"]),
            }
            purchases.append({
                "customer_id": cid,
                "source": "Website (CSV)",
                "date": norm_date(row["purchase_date"]),
                "product": row["product"].strip(),
                "amount_inr": norm_amount(row["amount"]),
            })

    # 2. Parse & Clean JSON
    for rec in json.loads((DATA_DIR / "mobile_orders.json").read_text(encoding="utf-8")):
        cid = norm_id(rec["cust_ref"])
        contact = rec.get("contact", {})
        customers.setdefault(cid, {
            "customer_id": cid,
            "name": rec["full_name"].strip().title(),
            "email": (contact.get("email") or "").strip().lower() or None,
            "phone": norm_phone(contact.get("phone")),
        })
        order = rec["order"]
        purchases.append({
            "customer_id": cid,
            "source": "Mobile App (JSON)",
            "date": norm_date(order["date"]),
            "product": order["item"].strip(),
            "amount_inr": norm_amount(order["price"]),
        })

    # 3. Parse & Clean XML
    feedbacks = []
    tree = ET.parse(DATA_DIR / "feedback.xml")
    for entry in tree.getroot().findall("entry"):
        cid = norm_id(entry.attrib["customer_id"])
        rating_raw = (entry.findtext("rating") or "").strip()
        rating = int(rating_raw) if rating_raw.isdigit() and 1 <= int(rating_raw) <= 5 else None
        feedbacks.append({
            "customer_id": cid,
            "date": norm_date(entry.attrib["date"]),
            "rating": rating,
            "comment": (entry.findtext("comment") or "").strip() or None,
        })

    unified = {
        "summary": {
            "unique_customers": len(customers),
            "total_clean_purchases": len(purchases),
            "duplicates_removed": duplicates_removed,
            "feedback_entries": len(feedbacks),
        },
        "customers": list(customers.values()),
        "purchases": purchases,
        "feedbacks": feedbacks,
    }
    (OUT_DIR / "unified_customer_data.json").write_text(json.dumps(unified, indent=2), encoding="utf-8")
    return unified


def main() -> None:
    create_sample_sources()
    result = wrangle_all()
    print("=== Unified Online Shopping Wrangled Output ===")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
