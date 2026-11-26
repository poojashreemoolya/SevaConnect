
import sqlite3
from pathlib import Path
from datetime import datetime

DB = Path("backend/database/seva_connect.db")

conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys = ON")

sources = [
    (
        2,
        "Bhagyalakshmi Scheme - Scheme Reference",
        "https://cdnbbsr.s3waas.gov.in/s3ec02640258597cbc50037072712f964c/uploads/2025/07/2025071013.pdf",
        "secondary_reference",
        "S3WaaS-hosted scheme compilation",
        "Secondary reference only; verify current requirements with "
        "the Karnataka Women and Child Development Department."
    ),
    (
        4,
        "Ganga Kalyana Scheme - Scheme Reference",
        "https://cdnbbsr.s3waas.gov.in/s3ec02640258597cbc50037072712f964c/uploads/2025/07/2025071013.pdf",
        "secondary_reference",
        "S3WaaS-hosted scheme compilation",
        "Contains an older application deadline. Do not treat its "
        "application dates or document list as current."
    ),
    (
        5,
        "Devadasi Children's Marriage Applicant Manual",
        "https://swdservices.karnataka.gov.in/SWIncentive/Documents/DevaDasichildrensmarriageApplicantManual.pdf",
        "government_applicant_manual",
        "Karnataka Social Welfare Services",
        "Government-hosted applicant manual. Check the latest "
        "department instructions before confirming requirements."
    ),
    (
        6,
        "Incentive for Simple Marriage - Reference Listing",
        "https://public.app/government-schemes/state/karnataka/nodal_department_c9c50fdf/iftsm",
        "third_party_reference",
        "Public App",
        "Third-party reference only. Confirm the current application "
        "route and requirements with the Social Welfare Department."
    )
]

now = datetime.now().isoformat(timespec="seconds")

for scheme_id, title, url, source_type, publisher, notes in sources:
    exists = conn.execute(
        """
        SELECT id FROM scheme_sources
        WHERE scheme_id = ? AND source_url = ?
        """,
        (scheme_id, url)
    ).fetchone()

    if exists:
        print(f"Already registered: Scheme {scheme_id}")
        continue

    conn.execute(
        """
        INSERT INTO scheme_sources
        (
            scheme_id, source_title, source_url, source_type,
            publisher, fetched_at, reuse_permission_status,
            source_reliability, notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            scheme_id, title, url, source_type,
            publisher, now, "unknown",
            "pending_review", notes
        )
    )

    print(f"Registered source for scheme {scheme_id}: {title}")

# Only Scheme 5 has a government-hosted applicant manual.
conn.execute(
    """
    UPDATE schemes
    SET official_source_url = ?
    WHERE id = 5
    """,
    (sources[2][2],)
)

conn.commit()

print("\nBatch 2 source registration completed.")
print("All document verification statuses remain unchanged.")

conn.close()
