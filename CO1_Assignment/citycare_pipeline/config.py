"""Task 2: Central configuration for CityCare data-wrangling pipeline."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
STAGED_DIR = BASE_DIR / "data" / "staged"
CURATED_DIR = BASE_DIR / "data" / "curated"
OUTPUTS_DIR = BASE_DIR / "outputs"
LOGS_DIR = BASE_DIR / "logs"

SOURCE_A_CSV = RAW_DIR / "source_a_opd.csv"
SOURCE_B_JSON = RAW_DIR / "source_b_labs.json"
SOURCE_C_XML = RAW_DIR / "source_c_pharmacy.xml"
SOURCE_D_JSONL = RAW_DIR / "source_d_telemedicine.jsonl"

DB_PATH = CURATED_DIR / "citycare.db"

EXPECTED_DATE_FORMATS = (
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d.%m.%Y",
    "%Y/%m/%d",
    "%d-%b-%Y",
)

CANONICAL_CSV_COLUMNS = [
    "patient_id",
    "full_name",
    "gender",
    "dob",
    "phone",
    "visit_date",
    "department",
    "fee_paid",
]

QUALITY_THRESHOLDS = {
    "min_completeness_pct": 95.0,
    "min_date_validity_pct": 98.0,
    "max_duplicate_pct": 0.0,
    "min_id_consistency_pct": 95.0,
    "min_total_accuracy_pct": 98.0,
}
