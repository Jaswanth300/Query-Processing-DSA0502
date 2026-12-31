"""Task 3: Reusable cleaning & standardization utility functions."""

import re
from datetime import datetime
from typing import Optional

from config import EXPECTED_DATE_FORMATS


def normalise_gender(raw: Optional[str]) -> Optional[str]:
    """Map varied gender strings to 'M', 'F', 'O', or None if missing/invalid."""
    if raw is None:
        return None
    cleaned = raw.strip().lower()
    if not cleaned or cleaned in {"na", "n/a", "null", "unknown"}:
        return None
    mapping = {
        "m": "M",
        "male": "M",
        "f": "F",
        "female": "F",
        "o": "O",
        "other": "O",
    }
    return mapping.get(cleaned)


def parse_date(raw: Optional[str]) -> Optional[str]:
    """Parse supported date formats into ISO 8601 (YYYY-MM-DD); return None if invalid."""
    if raw is None:
        return None
    cleaned = raw.strip()
    if not cleaned or cleaned.upper() in {"NA", "NULL", "NONE"}:
        return None
    for fmt in EXPECTED_DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def clean_phone(raw: Optional[str]) -> Optional[str]:
    """Strip non-digits and validate a 10-digit Indian mobile number."""
    if raw is None:
        return None
    digits = re.sub(r"\D", "", raw.strip())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 10 and digits[0] in {"6", "7", "8", "9"}:
        return digits
    return None


def parse_amount(raw: Optional[str]) -> Optional[float]:
    """Parse currency strings like '₹ 1500' or '1,200.50' into float; return None for NA/blank."""
    if raw is None:
        return None
    cleaned = raw.strip()
    if not cleaned or cleaned.upper() in {"NA", "N/A", "NULL", "NONE", "PENDING"}:
        return None
    cleaned = cleaned.replace("₹", "").replace("INR", "").replace(",", "").strip()
    try:
        val = float(cleaned)
        return round(val, 2) if val >= 0 else None
    except ValueError:
        return None


def standardise_name(raw: Optional[str]) -> Optional[str]:
    """Normalize 'Last, First' or irregular spacing/casing into Title Case."""
    if raw is None:
        return None
    cleaned = re.sub(r"\s+", " ", raw.strip())
    if not cleaned or cleaned.upper() in {"NA", "NULL"}:
        return None
    if "," in cleaned:
        parts = [p.strip() for p in cleaned.split(",", 1) if p.strip()]
        if len(parts) == 2:
            cleaned = f"{parts[1]} {parts[0]}"
    return cleaned.title()


def normalise_patient_id(raw: Optional[str]) -> Optional[str]:
    """Convert patient IDs like '1001', 'P1001', 'PT-1001' to canonical 'P1001'."""
    if raw is None:
        return None
    cleaned = raw.strip().upper()
    if not cleaned:
        return None
    if re.fullmatch(r"PT-\d+", cleaned):
        return cleaned
    m = re.fullmatch(r"(?:P|PT[-_]?)?(\d+)", cleaned)
    if m:
        return f"P{int(m.group(1))}"
    return None


def demo() -> None:
    print("=== Task 3 Utility Demonstration ===")
    samples = {
        "normalise_gender": ["M", "Female", "f", "male", ""],
        "parse_date": ["14/03/1985", "2026-10-03", "05-Oct-2026", "31-12-1999", "bad-date"],
        "clean_phone": ["98400 56789", "+91-9840012345", "9791123456", "", "12345"],
        "parse_amount": ["1,200.50", "₹ 1500", "850", "NA", "-50"],
        "standardise_name": ["\"Ravi Kumar\"", "Mohammed, Irfan", "anitha s", "", "  karthik  r "],
    }
    funcs = {
        "normalise_gender": normalise_gender,
        "parse_date": parse_date,
        "clean_phone": clean_phone,
        "parse_amount": parse_amount,
        "standardise_name": standardise_name,
    }
    for fname, vals in samples.items():
        fn = funcs[fname]
        print(f"\n[{fname}]")
        for v in vals:
            print(f"  {v!r:20s} -> {fn(v)!r}")


if __name__ == "__main__":
    demo()
