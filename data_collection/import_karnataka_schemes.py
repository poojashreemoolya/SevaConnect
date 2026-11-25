import json
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATASET = BASE / "data_collection" / "karnataka_final_dataset"
DB = BASE / "backend" / "database" / "seva_connect.db"

LIST_FIELDS = [
    "benefits",
    "eligibility",
    "exclusions",
    "application_process",
    "documents_required",
    "faqs",
    "extraction_warnings",
    "cleaning_warnings",
]

COLUMNS = [
    "scheme_name", "state", "description", "benefits",
    "eligibility", "exclusions", "application_process",
    "documents_required", "faqs", "sources_and_references",
    "source_file", "source_dataset", "verification_status",
    "official_source_url", "extraction_warnings",
    "cleaning_warnings", "manual_review_note",
]

def serialize(value):
    return json.dumps(value, ensure_ascii=False)

def main():
    if not DATASET.is_dir():
        raise SystemExit(f"Dataset folder not found: {DATASET}")

    files = sorted(DATASET.glob("*.json"))

    if len(files) != 22:
        raise SystemExit(
            f"Expected 22 JSON files, found {len(files)}. Import cancelled."
        )

    records = []
    seen_sources = set()

    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))

        if not data.get("scheme_name"):
            raise ValueError(f"Missing scheme_name in {path.name}")

        source_file = data.get("source_file") or path.name

        if source_file in seen_sources:
            raise ValueError(f"Duplicate source_file in dataset: {source_file}")

        seen_sources.add(source_file)

        for field in LIST_FIELDS:
            value = data.get(field)
            if value is None:
                data[field] = []
            elif not isinstance(value, list):
                raise ValueError(
                    f"{field} must be a list in {path.name}"
                )

        record = []
        for column in COLUMNS:
            value = data.get(column)

            if column in LIST_FIELDS:
                value = serialize(value)
            record.append(value)

        records.append(tuple(record))

    placeholders = ", ".join(["?"] * len(COLUMNS))
    column_sql = ", ".join(f'"{c}"' for c in COLUMNS)

    sql = f"""
        INSERT OR IGNORE INTO schemes ({column_sql})
        VALUES ({placeholders})
    """

    connection = sqlite3.connect(DB)

    try:
        connection.execute("BEGIN")

        before = connection.execute(
            "SELECT COUNT(*) FROM schemes"
        ).fetchone()[0]

        cursor = connection.executemany(sql, records)
        inserted = cursor.rowcount

        after = connection.execute(
            "SELECT COUNT(*) FROM schemes"
        ).fetchone()[0]

        connection.commit()

        print("\nSCHEME IMPORT REPORT")
        print("=" * 40)
        print("JSON files processed:", len(records))
        print("New records imported:", inserted)
        print("Already-existing records skipped:", len(records) - inserted)
        print("Schemes before import:", before)
        print("Schemes after import:", after)
        print("Total records added:", after - before)

        pending = connection.execute("""
            SELECT COUNT(*) FROM schemes
            WHERE verification_status = 'pending_official_verification'
        """).fetchone()[0]

        print("Pending official verification:", pending)
        print("Database:", DB)
        print("\nImport completed successfully.")

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

if __name__ == "__main__":
    main()
