"""Task 9: Parse, validate totals, and rewrite pharmacy XML cleanly."""

import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from config import OUTPUTS_DIR, SOURCE_C_XML
from utils import normalise_patient_id, parse_date


def run_xml_wrangler(input_xml: Path = SOURCE_C_XML, out_dir: Path = OUTPUTS_DIR / "xml") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    tree = ET.parse(input_xml)
    root = tree.getroot()

    clean_root = ET.Element("pharmacy_dispensing", branch=root.attrib.get("branch", "Hospital-B"))
    flat_items = []
    issues = []
    mismatches = []

    for disp in root.findall("dispense"):
        rx_id = disp.attrib.get("id", "")
        disp_date = parse_date(disp.attrib.get("date"))
        pat_el = disp.find("patient")
        pid = normalise_patient_id(pat_el.attrib.get("id")) if pat_el is not None else None

        if not rx_id or not disp_date or not pid:
            issues.append({"rx_id": rx_id, "issue": "MISSING_DATE_OR_PATIENT"})
            continue

        items_el = disp.find("items")
        if items_el is None or not list(items_el):
            issues.append({"rx_id": rx_id, "issue": "EMPTY_ITEMS"})
            continue

        recomputed_total = 0.0
        valid_items = []
        for it in items_el.iter("item"):
            code = it.attrib.get("drug_code", "").strip()
            try:
                qty = int(it.attrib.get("qty", ""))
                unit_price = float(it.attrib.get("unit_price", ""))
                if qty <= 0 or unit_price < 0 or not code:
                    raise ValueError("Invalid item attributes")
            except ValueError:
                issues.append({"rx_id": rx_id, "issue": f"BAD_ITEM_{code or 'UNKNOWN'}"})
                continue
            recomputed_total += qty * unit_price
            valid_items.append((code, (it.text or "").strip(), qty, unit_price))

        if not valid_items:
            continue

        tot_el = disp.find("total")
        stated_total = None
        if tot_el is not None and tot_el.text:
            try:
                stated_total = float(tot_el.text.strip())
            except ValueError:
                stated_total = None

        if stated_total is None:
            issues.append({"rx_id": rx_id, "issue": "MISSING_TOTAL"})
        else:
            diff = abs(stated_total - recomputed_total)
            if diff > 0.01:
                mismatches.append({"rx_id": rx_id, "stated": stated_total, "recomputed": round(recomputed_total, 2), "diff": round(diff, 2)})

        c_disp = ET.SubElement(clean_root, "dispense", id=rx_id, date=disp_date, patient_id=pid)
        c_items = ET.SubElement(c_disp, "items")
        for code, dname, qty, price in valid_items:
            it_node = ET.SubElement(c_items, "item", drug_code=code, qty=str(qty), unit_price=f"{price:.2f}")
            it_node.text = dname
            flat_items.append({
                "rx_id": rx_id,
                "dispensed_on": disp_date,
                "patient_id": pid,
                "drug_code": code,
                "drug_name": dname,
                "qty": qty,
                "unit_price": f"{price:.2f}",
                "line_total": f"{qty * price:.2f}",
            })
        c_tot = ET.SubElement(c_disp, "total", currency="INR")
        c_tot.text = f"{recomputed_total:.2f}"

    clean_tree = ET.ElementTree(clean_root)
    ET.indent(clean_tree, space="  ")
    clean_tree.write(out_dir / "dispensing_clean.xml", encoding="utf-8", xml_declaration=True)

    with open(out_dir / "dispensing_items.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["rx_id", "dispensed_on", "patient_id", "drug_code", "drug_name", "qty", "unit_price", "line_total"],
        )
        writer.writeheader()
        writer.writerows(flat_items)

    # Safe failure demo on malformed XML
    malformed_error = ""
    try:
        ET.fromstring("<pharmacy_dispensing><dispense id='bad'></pharmacy_dispensing>")
    except ET.ParseError as exc:
        malformed_error = f"{type(exc).__name__}: {exc}"

    summary = {
        "total_dispenses_in": len(root.findall("dispense")),
        "clean_dispenses_out": len(clean_root.findall("dispense")),
        "clean_items_out": len(flat_items),
        "issues_logged": len(issues),
        "total_mismatches": len(mismatches),
        "largest_discrepancy": max((m["diff"] for m in mismatches), default=0.0),
        "malformed_parse_error": malformed_error,
    }
    (out_dir / "xml_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    print("=== Task 9: XML Wrangler Summary ===")
    print(json.dumps(run_xml_wrangler(), indent=2))


if __name__ == "__main__":
    main()
