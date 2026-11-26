
import sqlite3
import sys
from pathlib import Path


# --------------------------------------------------
# PATHS AND CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATABASE_PATH = (
    PROJECT_ROOT / "backend" / "database" / "seva_connect.db"
)

BACKUP_DIR = (
    PROJECT_ROOT / "backend" / "database" / "backups"
)

MIGRATION_VERSION = 1


# --------------------------------------------------
# NEW COLUMNS FOR EXISTING SCHEMES TABLE
# --------------------------------------------------

NEW_COLUMNS = {
    "alternate_name": "TEXT",
    "jurisdiction_level": "TEXT DEFAULT 'Unknown'",
    "applicable_states": "TEXT DEFAULT '[]'",
    "applicable_districts": "TEXT DEFAULT '[]'",
    "department": "TEXT",
    "category": "TEXT",
    "application_mode": "TEXT DEFAULT 'Unknown'",
    "application_url": "TEXT",
    "data_reuse_status": "TEXT DEFAULT 'unknown'",
    "last_verified_at": "TEXT",
}


# --------------------------------------------------
# NEW STRUCTURED TABLES
# --------------------------------------------------

CREATE_TABLES = [

    """
    CREATE TABLE IF NOT EXISTS scheme_eligibility_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_id INTEGER NOT NULL,
        rule_type TEXT NOT NULL,
        operator TEXT,
        rule_value TEXT,
        unit TEXT,
        condition_text TEXT NOT NULL,
        is_mandatory INTEGER DEFAULT 1,
        verification_status TEXT DEFAULT
            'pending_official_verification',
        source_id INTEGER,
        display_order INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (scheme_id)
            REFERENCES schemes(id)
            ON DELETE CASCADE
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS scheme_benefits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_id INTEGER NOT NULL,
        benefit_type TEXT,
        title TEXT NOT NULL,
        description TEXT,
        amount REAL,
        percentage REAL,
        currency TEXT DEFAULT 'INR',
        frequency TEXT,
        conditions TEXT,
        verification_status TEXT DEFAULT
            'pending_official_verification',
        source_id INTEGER,
        display_order INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (scheme_id)
            REFERENCES schemes(id)
            ON DELETE CASCADE
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS scheme_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_id INTEGER NOT NULL,
        document_name TEXT NOT NULL,
        is_mandatory INTEGER DEFAULT 1,
        conditions TEXT,
        notes TEXT,
        source_id INTEGER,
        display_order INTEGER DEFAULT 0,
        verification_status TEXT DEFAULT
            'pending_official_verification',

        FOREIGN KEY (scheme_id)
            REFERENCES schemes(id)
            ON DELETE CASCADE
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS scheme_application_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_id INTEGER NOT NULL,
        step_number INTEGER NOT NULL,
        title TEXT,
        instructions TEXT NOT NULL,
        application_url TEXT,
        source_id INTEGER,
        verification_status TEXT DEFAULT
            'pending_official_verification',

        FOREIGN KEY (scheme_id)
            REFERENCES schemes(id)
            ON DELETE CASCADE,

        UNIQUE (scheme_id, step_number)
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS scheme_faqs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_id INTEGER NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        display_order INTEGER DEFAULT 0,
        source_id INTEGER,

        FOREIGN KEY (scheme_id)
            REFERENCES schemes(id)
            ON DELETE CASCADE
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS scheme_sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_id INTEGER NOT NULL,
        source_title TEXT,
        source_url TEXT NOT NULL,
        source_type TEXT DEFAULT 'unknown',
        publisher TEXT,
        publication_date TEXT,
        fetched_at TEXT,
        last_verified_at TEXT,
        content_hash TEXT,
        licence_name TEXT,
        reuse_permission_status TEXT DEFAULT 'unknown',
        source_reliability TEXT DEFAULT 'unassessed',
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (scheme_id)
            REFERENCES schemes(id)
            ON DELETE CASCADE
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS scheme_review_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_id INTEGER NOT NULL,
        field_name TEXT,
        previous_value TEXT,
        new_value TEXT,
        review_action TEXT NOT NULL,
        reviewer TEXT,
        review_note TEXT,
        reviewed_at TEXT DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (scheme_id)
            REFERENCES schemes(id)
            ON DELETE CASCADE
    )
    """,
]


# --------------------------------------------------
# INDEXES
# --------------------------------------------------

CREATE_INDEXES = [

    """
    CREATE INDEX IF NOT EXISTS idx_eligibility_scheme
    ON scheme_eligibility_rules(scheme_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_benefits_scheme
    ON scheme_benefits(scheme_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_documents_scheme
    ON scheme_documents(scheme_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_steps_scheme
    ON scheme_application_steps(scheme_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_faqs_scheme
    ON scheme_faqs(scheme_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_sources_scheme
    ON scheme_sources(scheme_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_review_scheme
    ON scheme_review_history(scheme_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_schemes_jurisdiction
    ON schemes(jurisdiction_level)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_schemes_category
    ON schemes(category)
    """,
]


# --------------------------------------------------
# BACKUP CHECK
# --------------------------------------------------

def check_backup():
    backups = list(BACKUP_DIR.glob("seva_connect_before_migration_*.db"))

    if not backups:
        raise RuntimeError(
            "No pre-migration backup found. "
            "Create and verify a database backup first."
        )

    return backups


# --------------------------------------------------
# DATABASE INSPECTION
# --------------------------------------------------

def get_existing_columns(connection):
    rows = connection.execute(
        "PRAGMA table_info(schemes)"
    ).fetchall()

    return {row[1] for row in rows}


def get_table_count(connection, table_name):
    return connection.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()[0]


# --------------------------------------------------
# MIGRATION
# --------------------------------------------------

def migrate(connection):
    connection.execute("PRAGMA foreign_keys = ON")

    version = connection.execute(
        "PRAGMA user_version"
    ).fetchone()[0]

    if version >= MIGRATION_VERSION:
        print("Migration already applied.")
        return

    if version != 0:
        raise RuntimeError(
            f"Unexpected migration version: {version}"
        )

    columns = get_existing_columns(connection)

    if not columns:
        raise RuntimeError(
            "The schemes table does not exist."
        )

    print("\nAdding missing columns...")

    for column_name, column_definition in NEW_COLUMNS.items():

        if column_name in columns:
            print(f"Already exists: {column_name}")
            continue

        connection.execute(
            f"""
            ALTER TABLE schemes
            ADD COLUMN {column_name} {column_definition}
            """
        )

        print(f"Added: {column_name}")

    print("\nCreating structured tables...")

    for statement in CREATE_TABLES:
        connection.execute(statement)

    print("Seven structured tables created or confirmed.")

    print("\nCreating indexes...")

    for statement in CREATE_INDEXES:
        connection.execute(statement)

    print("Indexes created or confirmed.")

    # Validate foreign-key relationships.
    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if violations:
        raise RuntimeError(
            f"Foreign-key validation failed: {violations}"
        )

    # Record successful migration version.
    connection.execute(
        f"PRAGMA user_version = {MIGRATION_VERSION}"
    )


# --------------------------------------------------
# VERIFICATION
# --------------------------------------------------

def verify_database(connection):

    print("\n========== MIGRATION VERIFICATION ==========")

    print(
        "Database version:",
        connection.execute("PRAGMA user_version").fetchone()[0]
    )

    tables = [
        "announcements",
        "offices",
        "services",
        "schemes",
        "scheme_eligibility_rules",
        "scheme_benefits",
        "scheme_documents",
        "scheme_application_steps",
        "scheme_faqs",
        "scheme_sources",
        "scheme_review_history",
    ]

    for table in tables:
        count = get_table_count(connection, table)
        print(f"{table}: {count} records")

    columns = get_existing_columns(connection)

    print("\nNew scheme columns:")

    for column in NEW_COLUMNS:
        print(f"{column}: {'OK' if column in columns else 'MISSING'}")

    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("\nForeign-key violations:", len(violations))

    if violations:
        raise RuntimeError("Database verification failed.")

    print("\nMigration verification completed.")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    dry_run = "--apply" not in sys.argv

    if not DATABASE_PATH.exists():
        raise SystemExit("Database not found.")

    backups = check_backup()

    print("Database:", DATABASE_PATH)
    print("Backup available:", len(backups))
    print("Mode:", "DRY RUN" if dry_run else "APPLY")

    if dry_run:

        connection = sqlite3.connect(
            f"file:{DATABASE_PATH.as_posix()}?mode=ro",
            uri=True
        )

        try:
            print("\nExisting scheme records:",
                  get_table_count(connection, "schemes"))

            print("\nPlanned new columns:")
            for column in NEW_COLUMNS:
                print("-", column)

            print("\nPlanned structured tables:")
            for table in [
                "scheme_eligibility_rules",
                "scheme_benefits",
                "scheme_documents",
                "scheme_application_steps",
                "scheme_faqs",
                "scheme_sources",
                "scheme_review_history",
            ]:
                print("-", table)

            print("\nNo database changes were made.")

        finally:
            connection.close()

        return

    connection = sqlite3.connect(str(DATABASE_PATH))

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # One atomic migration transaction.
        connection.execute("BEGIN IMMEDIATE")

        migrate(connection)

        connection.commit()

        verify_database(connection)

        print("\nMIGRATION SUCCESSFUL")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()
