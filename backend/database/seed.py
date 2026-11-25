
import csv
import json
from pathlib import Path

from database.db import get_db_connection


# CSV files are stored in backend/database/imports/
IMPORT_FOLDER = Path(__file__).parent / "imports"


def clean(value):
    """Convert empty CSV values into None and trim whitespace."""
    if value is None:
        return None

    value = value.strip()

    return value if value else None


def parse_list(value, separators=(",", ";")):
    """
    Convert comma/semicolon-separated CSV values into a Python list.
    Also supports values that are already valid JSON arrays.
    """
    value = clean(value)

    if not value:
        return []

    try:
        result = json.loads(value)

        if isinstance(result, list):
            return result
    except (json.JSONDecodeError, TypeError):
        pass

    for separator in separators:
        if separator in value:
            return [
                item.strip()
                for item in value.split(separator)
                if item.strip()
            ]

    return [value]


def read_csv_file(filename):
    """Read a CSV file safely, including files with a UTF-8 BOM."""
    filepath = IMPORT_FOLDER / filename

    if not filepath.exists():
        print(f"File not found: {filepath}")
        return []

    with open(filepath, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            print(f"No CSV headers found: {filename}")
            return []

        return list(reader)


def seed_services(connection):
    rows = read_csv_file("services.csv")

    inserted = 0
    skipped = 0

    for row in rows:
        name = clean(row.get("Service Name"))
        category = clean(row.get("Category"))

        if not name or not category:
            skipped += 1
            continue

        existing = connection.execute(
            """
            SELECT id FROM services
            WHERE LOWER(TRIM(name)) = LOWER(?)
            AND LOWER(TRIM(category)) = LOWER(?)
            """,
            (name, category)
        ).fetchone()

        if existing:
            skipped += 1
            continue

        connection.execute(
            """
            INSERT INTO services (
                name,
                category,
                description,
                eligibility,
                required_documents,
                application_steps,
                application_mode,
                official_url,
                department,
                source_url,
                last_verified
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                category,
                clean(row.get("Description")),
                clean(row.get("Eligibility")),
                json.dumps(
                    parse_list(row.get("Required Documents"))
                ),
                json.dumps([]),
                "Unknown",
                clean(row.get("Official Website")),
                None,
                None,
                None
            )
        )

        inserted += 1

    print("Services inserted:", inserted)
    print("Services skipped:", skipped)

    return inserted


def seed_offices(connection):
    rows = read_csv_file("offices.csv")

    inserted = 0
    skipped = 0

    for row in rows:
        office_name = clean(row.get("Office Name"))
        taluk = clean(row.get("Taluk"))

        if not office_name or not taluk:
            skipped += 1
            continue

        existing = connection.execute(
            """
            SELECT id FROM offices
            WHERE LOWER(TRIM(office_name)) = LOWER(?)
            AND LOWER(TRIM(taluk)) = LOWER(?)
            """,
            (office_name, taluk)
        ).fetchone()

        if existing:
            skipped += 1
            continue

        connection.execute(
            """
            INSERT INTO offices (
                office_name,
                taluk,
                address,
                contact_number,
                services_handled,
                official_url,
                source_url,
                last_verified
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                office_name,
                taluk,
                clean(row.get("Address")),
                clean(row.get("Contact Number")),
                json.dumps(
                    parse_list(
                        row.get("Services Handled"),
                        separators=(";",)
                    )
                ),
                clean(row.get("Official URL")),
                clean(row.get("Source URL")),
                clean(row.get("Last Verified"))
            )
        )

        inserted += 1

    print("Offices inserted:", inserted)
    print("Offices skipped:", skipped)

    return inserted


def seed_announcements(connection):
    rows = read_csv_file("announcements.csv")

    inserted = 0
    skipped = 0

    for row in rows:
        title = clean(row.get("Title"))

        if not title:
            skipped += 1
            continue

        published_date = clean(row.get("Published Date"))

        existing = connection.execute(
            """
            SELECT id FROM announcements
            WHERE LOWER(TRIM(title)) = LOWER(?)
            AND published_date IS ?
            """,
            (title, published_date)
        ).fetchone()

        if existing:
            skipped += 1
            continue

        status = (clean(row.get("Status")) or "current").lower()

        if status not in ("current", "expired"):
            status = "current"

        connection.execute(
            """
            INSERT INTO announcements (
                title,
                description,
                published_date,
                deadline,
                official_url,
                source_url,
                status,
                last_verified
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                clean(row.get("Description")),
                published_date,
                clean(row.get("Deadline")),
                clean(row.get("Official URL")),
                clean(row.get("Source URL")),
                status,
                clean(row.get("Last Verified"))
            )
        )

        inserted += 1

    print("Announcements inserted:", inserted)
    print("Announcements skipped:", skipped)

    return inserted


def seed_database():
    connection = get_db_connection()

    try:
        services_added = seed_services(connection)
        offices_added = seed_offices(connection)
        announcements_added = seed_announcements(connection)

        connection.commit()

        print("\nSevaConnect database import completed!")
        print("New services:", services_added)
        print("New offices:", offices_added)
        print("New announcements:", announcements_added)

    except Exception:
        connection.rollback()
        print("Import failed. Database changes were rolled back.")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    seed_database()
