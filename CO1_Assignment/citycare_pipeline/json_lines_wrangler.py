"""Day-4 D3: Streaming line-by-line JSONL wrangler for Source D (telemedicine)."""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from config import OUTPUTS_DIR, SOURCE_D_JSONL
from utils import normalise_patient_id

IST = timezone(timedelta(hours=5, minutes=30))


def parse_euro_fee(raw: str | None) -> float | None:
    if not raw:
        return None
    cleaned = raw.replace("INR", "").strip()
    cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        val = float(cleaned)
        return round(val, 2) if val >= 0 else None
    except ValueError:
        return None


def convert_utc_to_ist(ts: str | None) -> str | None:
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        return dt.astimezone(IST).isoformat()
    except ValueError:
        return None


def run_jsonl_wrangler(input_jsonl: Path = SOURCE_D_JSONL, out_dir: Path = OUTPUTS_DIR / "day4") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    clean_out = out_dir / "telemedicine_clean.jsonl"
    rej_out = out_dir / "telemedicine_rejected.jsonl"

    total = 0
    accepted = 0
    rejected = 0

    with open(input_jsonl, "r", encoding="utf-8") as fin, \
         open(clean_out, "w", encoding="utf-8") as fclean, \
         open(rej_out, "w", encoding="utf-8") as frej:

        for line_no, line in enumerate(fin, start=1):
            total += 1
            raw_line = line.strip()
            if not raw_line:
                rejected += 1
                frej.write(json.dumps({"line": line_no, "reason": "BLANK_LINE"}) + "\n")
                continue
            try:
                rec = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                rejected += 1
                frej.write(json.dumps({"line": line_no, "reason": f"JSONDecodeError: {exc.msg}"}) + "\n")
                continue

            pat = rec.get("patient") or {}
            nat_id = pat.get("national_id")
            if not rec.get("session_id") or not nat_id or not re.fullmatch(r"PT-\d+", str(nat_id)):
                rejected += 1
                frej.write(json.dumps({"line": line_no, "reason": "INVALID_SESSION_OR_NATIONAL_ID"}) + "\n")
                continue

            ist_time = convert_utc_to_ist(rec.get("start_time"))
            if not ist_time:
                rejected += 1
                frej.write(json.dumps({"line": line_no, "reason": "INVALID_START_TIME"}) + "\n")
                continue

            try:
                duration = int(rec.get("duration_min"))
            except (TypeError, ValueError):
                duration = None

            name_obj = pat.get("name") or {}
            full_name = f"{name_obj.get('first', '')} {name_obj.get('last', '')}".strip()
            doc = rec.get("doctor") or {}

            flat = {
                "session_id": rec["session_id"],
                "national_id": nat_id,
                "legacy_id": normalise_patient_id(pat.get("legacy_id")),
                "patient_name": full_name,
                "start_time_ist": ist_time,
                "duration_min": duration,
                "fee_inr": parse_euro_fee(rec.get("consultation_fee")),
                "doctor_id": doc.get("doctor_id"),
                "speciality": doc.get("speciality"),
                "prescribed_count": len(rec.get("prescribed") or []),
            }
            fclean.write(json.dumps(flat) + "\n")
            accepted += 1

    summary = {"total_lines": total, "accepted": accepted, "rejected": rejected}
    (out_dir / "jsonl_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    print("=== Day-4 D3: Streaming JSONL Wrangler ===")
    print(json.dumps(run_jsonl_wrangler(), indent=2))


if __name__ == "__main__":
    main()
