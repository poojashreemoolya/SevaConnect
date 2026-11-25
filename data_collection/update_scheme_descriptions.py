
import json
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATASET = BASE / "data_collection" / "karnataka_json_v2"
DB = BASE / "backend" / "database" / "seva_connect.db"


def main():
    files = sorted(DATASET.glob("*.json"))

    if len(files) != 22:
        raise ValueError(
            f"Expected 22 JSON files, found {len(files)}. Update cancelled."
        )

    descriptions = {}

    # Read and validate all processed JSON files first.
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))

        source_file = data.get("source_file")
        description = data.get("description")

        if not source_file or not isinstance(description, str):
            raise ValueError(f"Missing source_file or description: {path.name}")

        if len(description) > 180:
            raise ValueError(
                f"Description exceeds 180 characters: {path.name}"
            )

        if source_file in descriptions:
            raise ValueError(f"Duplicate source_file: {source_file}")

        descriptions[source_file] = description

    connection = sqlite3.connect(DB)

    try:
        before_schemes = connection.execute(
            "SELECT COUNT(*) FROM schemes"
        ).fetchone()[0]

        before_services = connection.execute(
            "SELECT COUNT(*) FROM services"
        ).fetchone()[0]

        if before_schemes != 22 or before_services != 80:
            raise ValueError(
                f"Unexpected database counts: "
                f"{before_schemes} schemes, {before_services} services. "
                "Update cancelled."
            )

        # Confirm every JSON file matches exactly one existing scheme.
        for source_file in descriptions:
            matches = connection.execute(
                "SELECT COUNT(*) FROM schemes WHERE source_file = ?",
                (source_file,)
            ).fetchone()[0]

            if matches != 1:
                raise ValueError(
                    f"Expected one database match for {source_file}, "
                    f"found {matches}. Update cancelled."
                )

        # Create a separate backup before modifying the database.
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = DB.with_name(
            f"seva_connect_before_description_update_{timestamp}.db"
        )
        shutil.copy2(DB, backup)

        connection.execute("BEGIN")

        updated = 0

        for source_file, description in descriptions.items():
            cursor = connection.execute(
                """
                UPDATE schemes
                SET description = ?
                WHERE source_file = ?
                """,
                (description, source_file)
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    f"Unexpected update count for {source_file}"
                )

            updated += cursor.rowcount

        after_schemes = connection.execute(
            "SELECT COUNT(*) FROM schemes"
        ).fetchone()[0]

        after_services = connection.execute(
            "SELECT COUNT(*) FROM services"
        ).fetchone()[0]

        long_descriptions = connection.execute(
            """
            SELECT COUNT(*) FROM schemes
            WHERE LENGTH(description) > 180
            """
        ).fetchone()[0]

        if (
            updated != 22
            or after_schemes != 22
            or after_services != 80
            or long_descriptions != 0
        ):
            raise ValueError(
                "Verification failed. Database changes will be rolled back."
            )

        connection.commit()

        print("\nDESCRIPTION UPDATE SUCCESSFUL")
        print("=" * 40)
        print("Descriptions updated:", updated)
        print("Schemes in database:", after_schemes)
        print("Services in database:", after_services)
        print("Descriptions over 180 characters:", long_descriptions)
        print("Backup created:", backup)

    except Exception:
        connection.rollback()
        print("Update failed. Database changes were rolled back.")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()
