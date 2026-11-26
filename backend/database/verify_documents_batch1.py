
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime

DB = Path("backend/database/seva_connect.db")
BACKUP_DIR = Path("backend/database/backups")

if not DB.exists():
    raise FileNotFoundError(f"Database not found: {DB}")

BACKUP_DIR.mkdir(parents=True, exist_ok=True)

backup = BACKUP_DIR / (
    f"seva_connect_before_batch1_{datetime.now():%Y%m%d_%H%M%S}.db"
)
shutil.copy2(DB, backup)

conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys = ON")

def add_source(scheme_id, title, url):
    existing = conn.execute(
        """
        SELECT id FROM scheme_sources
        WHERE scheme_id = ? AND source_url = ?
        """,
        (scheme_id, url)
    ).fetchone()

    if existing:
        return existing[0]

    cursor = conn.execute(
        """
        INSERT INTO scheme_sources
        (scheme_id, source_title, source_url, source_type,
         publisher, fetched_at, reuse_permission_status,
         source_reliability, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            scheme_id,
            title,
            url,
            "government_scheme_portal",
            "MyScheme",
            datetime.now().isoformat(timespec="seconds"),
            "unknown",
            "government_portal_listing",
            "Source listing checked; current department guidelines "
            "still require confirmation."
        )
    )
    return cursor.lastrowid


def upsert_document(scheme_id, source_id, name, category,
                    conditions=None, notes=None, mandatory=1):

    existing = conn.execute(
        """
        SELECT id FROM scheme_documents
        WHERE scheme_id = ? AND lower(trim(document_name)) = lower(trim(?))
        ORDER BY id LIMIT 1
        """,
        (scheme_id, name)
    ).fetchone()

    verification = "pending_official_verification"

    if existing:
        conn.execute(
            """
            UPDATE scheme_documents
            SET document_category = ?,
                is_mandatory = ?,
                conditions = ?,
                notes = ?,
                source_id = ?,
                verification_status = ?
            WHERE id = ?
            """,
            (
                category, mandatory, conditions, notes,
                source_id, verification, existing[0]
            )
        )
    else:
        conn.execute(
            """
            INSERT INTO scheme_documents
            (scheme_id, document_name, document_category,
             is_mandatory, conditions, notes, source_id,
             verification_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                scheme_id, name, category, mandatory,
                conditions, notes, source_id, verification
            )
        )


# --------------------------------------------------
# SCHEME 3: DIRECT LOANS FOR BUSINESS ENTERPRISE
# --------------------------------------------------

source3 = add_source(
    3,
    "Direct Loans For Business Enterprise - MyScheme",
    "https://www.myscheme.gov.in/schemes/dlbe"
)

# Documents listed while applying
scheme3_supporting = [
    "Aadhaar residential proof",
    "Caste Certificate",
    "Income Certificate",
    "Project report / profile of activities from CA",
    "Quotations",
    "Self-declaration form",
]

for name in scheme3_supporting:
    upsert_document(
        3, source3, name, "supporting",
        notes="Listed by MyScheme under documents required while applying. "
              "Confirm the latest KMDC instructions."
    )

# Property/security-dependent documents
scheme3_conditional = [
    (
        "Lease deed / partition deed / release deed / gift deed / "
        "rental agreement / sale deed",
        "Submit the applicable property ownership, lease or transfer "
        "document for the property offered as mortgage security."
    ),
    (
        "Relevant licences for mortgaged property",
        "Where licences are applicable to the property proposed "
        "to be mortgaged."
    ),
    (
        "Building Khata extract or certificate / land mutation copy",
        "Building Khata documents for buildings, or mutation records "
        "for land, as applicable."
    ),
    (
        "Phodi / partition deed and RTC / Pahani",
        "Where applicable to revenue land."
    ),
    (
        "Encumbrance Certificate (EC) / Form 15",
        "Property verification, where applicable."
    ),
    (
        "Up-to-date property tax receipts",
        "For the property offered as security, where applicable."
    ),
    (
        "Guidance value certificate",
        "Property valuation documentation, where applicable."
    ),
    (
        "Family NOC with family tree",
        "Where family consent is required to pledge the title deed."
    ),
    (
        "Building valuation report / certificate",
        "Where a building is offered as security."
    ),
]

for name, condition in scheme3_conditional:
    upsert_document(
        3, source3, name, "conditional",
        conditions=condition,
        notes="Property-related document listed by MyScheme. "
              "Applicability depends on the security offered."
    )

# Documents listed after selection
scheme3_after_selection = [
    "Committee Approval Order",
    "Affidavit from Applicant",
    "Joint Affidavit from Beneficiary and Guarantor",
    "Demand Promissory Note (DPN)",
    "Hypothecation and Mortgage Deed",
    "Letter of Repayment",
    "Letter of Guarantee",
    "Loan Agreement",
    "Consideration Receipt",
    "Acknowledgment of Debt from Borrower",
    "Acknowledgment of Debt from Guarantor",
    "Memorandum of Deposit of Title Deeds / Equitable Mortgage Deed",
    "Blood Relations Power of Attorney"
]

for name in scheme3_after_selection:
    upsert_document(
        3, source3, name, "additional_mention",
        conditions="After selection; the Power of Attorney is applicable "
                   "where property is not in the applicant's name.",
        notes="MyScheme lists this under documents required after selection, "
              "not the initial application checklist."
    )


# --------------------------------------------------
# SCHEME 15: SELF EMPLOYMENT SCHEME
# --------------------------------------------------

source15 = add_source(
    15,
    "Self Employment Scheme - MyScheme",
    "https://www.myscheme.gov.in/schemes/ses"
)

scheme15_supporting = [
    "Income certificate",
    "Aadhaar card",
    "Beneficiary's latest two passport-size photographs",
    "Caste and income certificate",
    "Project report of the industry activity",
    "Copy of the bank passbook",
]

for name in scheme15_supporting:
    upsert_document(
        15, source15, name, "supporting",
        notes="Mentioned in the MyScheme document list or FAQ. "
              "Confirm the latest KMDC instructions."
    )

upsert_document(
    15, source15,
    "Application form",
    "additional_mention",
    conditions=None,
    notes="Application submission requirement; not an identity "
          "or supporting attachment.",
    mandatory=0
)

conn.commit()

# Final report
for scheme_id in (3, 15):
    result = conn.execute(
        """
        SELECT document_category, COUNT(*)
        FROM scheme_documents
        WHERE scheme_id = ?
        GROUP BY document_category
        ORDER BY document_category
        """,
        (scheme_id,)
    ).fetchall()

    print(f"\nScheme {scheme_id}:")
    for category, count in result:
        print(f"  {category}: {count}")

    pending = conn.execute(
        """
        SELECT COUNT(*) FROM scheme_documents
        WHERE scheme_id = ?
        AND verification_status = 'pending_official_verification'
        """,
        (scheme_id,)
    ).fetchone()[0]

    print(f"  Pending official verification: {pending}")

print("\nBatch 1 integration completed.")
print(f"Backup created: {backup}")

conn.close()
