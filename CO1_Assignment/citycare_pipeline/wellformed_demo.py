"""Task 6: Demonstrate parse failures on ill-formed CSV, JSON, and XML snippets."""

import csv
import io
import json
import xml.etree.ElementTree as ET


def main() -> None:
    ill_formed = [
        ("CSV", 'P1001,"Unclosed Quote,M,1985-03-14'),
        ("JSON", '{"lab_report_id": "LR-01", "value": 13.2, }'),
        ("XML", '<dispense id="RX-1"><patient id="1001"></dispense>'),
    ]

    print("=== Task 6: Parse Failure Demonstration ===")
    # 1. CSV strict mode check
    try:
        rows = list(csv.reader(io.StringIO(ill_formed[0][1]), strict=True))
        print(f"CSV parsed with unclosed quote warning/rows: {rows}")
    except csv.Error as exc:
        print(f"[CSV]  {type(exc).__name__}: {exc}")

    # 2. JSON trailing comma
    try:
        json.loads(ill_formed[1][1])
    except json.JSONDecodeError as exc:
        print(f"[JSON] {type(exc).__name__}: {exc}")

    # 3. XML mismatched tag
    try:
        ET.fromstring(ill_formed[2][1])
    except ET.ParseError as exc:
        print(f"[XML]  {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
