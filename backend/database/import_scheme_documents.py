import sqlite3
from pathlib import Path

DB = Path("backend/database/seva_connect.db")

# Each entry: scheme ID, expected source filename,
# supporting documents, conditional documents, additional mentions.
SCHEMES = {
1: {
"file": "airavata copy_2e47841a.txt",
"support": ["Aadhar card", "Bonafide certificate", "PAN card", "Rashan card", "Passport size photograph", "Driving License", "Category certificate", "Age proof certificate"],
"conditional": [],
"additional": []
},
2: {
"file": "bys_fd25cb38.txt",
"support": ["Birth certificate", "Photograph"],
"conditional": [],
"additional": [
("Application form", "Application instructions; submission form, not a supporting document."),
("Parents' income details", "FAQ; exact proof or certificate format is not specified."),
("Parents' address proof", "FAQ; additional proof mentioned."),
("BPL card", "FAQ; applicability should be checked against current eligibility rules."),
("Family planning certificate", "FAQ; requirement needs official confirmation."),
("Photograph of child with parents", "FAQ; additional photograph mentioned.")
]
},
3: {
"file": "dlbe copy_a5423ab5.txt",
"support": ["Caste Certificate", "Income Certificate"],
"conditional": [
("Lease deed / partition deed / release deed / gift deed / rental agreement / sale deed", "FAQ; property or premises documentation, depending on the case."),
("Relevant licences for mortgaged property", "FAQ; only where applicable to the mortgaged property."),
("Building Khata extract or certificate", "FAQ; where building property is involved."),
("Land mutation copy", "FAQ; where land property is involved."),
("Phodi / partition deed", "FAQ; where applicable to revenue land."),
("RTC / Pahani", "FAQ; where applicable to revenue land."),
("Encumbrance Certificate (EC) / Form 15", "FAQ; property verification, where applicable."),
("Up-to-date property tax receipts", "FAQ; where applicable to the property."),
("Guidance value certificate", "FAQ; property valuation requirement, where applicable."),
("Family NOC with family tree", "FAQ; where family consent is required."),
("Building valuation report / certificate", "FAQ; where building property is offered as security.")
],
"additional": [
("Aadhaar residential proof", "FAQ; residential identity/address proof mention."),
("Project report / profile from CA", "FAQ; project documentation."),
("Quotations", "FAQ; quotations for the proposed business/project."),
("Self-declaration form", "FAQ; form mentioned in application instructions.")
]
},
4: {
"file": "gks_0a34cd23.txt",
"support": ["Caste certificate", "Income certificate", "Aadhaar Card"],
"conditional": [],
"additional": []
},
5: {
"file": "idcm_2dc82ca5.txt",
"support": ["Aadhaar card", "RD number of caste certificate", "RD number of income certificate", "Copy of bank passbook", "Marriage registration certificate", "Marriage photograph", "Devadasi registration certificate"],
"conditional": [],
"additional": []
},
6: {
"file": "iftsm_732f4101.txt",
"support": ["Aadhaar Card", "Caste Certificate", "Income Certificate", "Bank Passbook"],
"conditional": [],
"additional": [
("Marriage Registration Certificate", "FAQ and application instructions; additional document reference."),
("Marriage photograph", "FAQ and application instructions; additional photograph reference."),
("RD number of caste certificate", "FAQ; reference number for the existing caste certificate."),
("RD number of income certificate", "FAQ; reference number for the existing income certificate.")
]
},
7: {
"file": "iscwr_8cd13d26.txt",
"support": ["Aadhaar Card", "Caste Certificate", "Bank Passbook"],
"conditional": [],
"additional": [
("RD number of caste certificate", "FAQ; reference number for the existing caste certificate."),
("Present Marriage Registration Certificate", "FAQ; marriage documentation."),
("Date of Birth Proof", "FAQ; age verification."),
("Marriage photograph", "FAQ; additional photograph reference."),
("Previous spouse's Death Certificate", "FAQ; relevant to the applicant's previous marriage."),
("Previous spouse's address proof", "FAQ; additional proof mentioned.")
]
},
8: {
"file": "kapy(1)_91b07267.txt",
"support": ["Aadhaar Card", "Photograph"],
"conditional": [],
"additional": [
("Pahani / RTC", "FAQ and application instructions; land record."),
("Land hand-sketch", "FAQ and application instructions; land sketch.")
]
},
9: {
"file": "karpy_4edba104.txt",
"support": ["Photograph"],
"conditional": [],
"additional": [
("Aadhaar Card", "FAQ and application instructions; identity proof."),
("Pahani / RTC", "FAQ and application instructions; land record."),
("Land hand-sketch", "FAQ and application instructions; land sketch.")
]
},
10: {
"file": "madilu_48bbcbe3.txt",
"support": ["Aadhaar card", "Ration card", "Income certificate"],
"conditional": [],
"additional": [
("Certificates or documents related to previous skills / entrepreneurial experience", "Application-process text; appears generic and may not be scheme-specific. Do not treat as a confirmed requirement.")
]
},
11: {
"file": "nsy_3e5e7864.txt",
"support": ["Aadhaar Card", "Ration Card", "Photograph"],
"conditional": [],
"additional": [
("Proof of residence / resident certificate", "FAQ and eligibility text; additional residence proof mention."),
("Income details", "FAQ; exact supporting-document format is not specified.")
]
},
12: {
"file": "pdos copy_617e0d9f.txt",
"support": [
"Student Aadhaar Card", "Student PAN Card", "Student Passport",
"Father's or guardian's Aadhaar Card", "Caste Certificate",
"Income Certificate", "SSLC Marks Card", "Degree Convocation Certificate",
"Degree Transcript", "Degree All Semester Marks Cards",
"Latest two years' Income Tax Returns", "I-20 Form or CAS Number Form as applicable",
"University Offer Letter", "Fee Details Document from University",
"Family Income Affidavit", "Domicile Certificate"
],
"conditional": [
("NOC from appointing authority", "2024 guideline; for applicants employed in government service, where applicable.")
],
"additional": []
},
13: {
"file": "prerana copy_c043b773.txt",
"support": ["Income Certificate", "Ration Card", "Aadhar Card"],
"conditional": [],
"additional": []
},
14: {
"file": "samruddhischeme_d7bb18cc.txt",
"support": ["Caste Certificate", "Ration Card", "PAN Card"],
"conditional": [],
"additional": []
},
15: {
"file": "ses_90b853d7.txt",
"support": ["Income certificate", "Aadhaar card"],
"conditional": [],
"additional": [
("Passport-size photographs", "FAQ; latest two photographs mentioned."),
("Caste certificate", "FAQ; additional certificate mention."),
("Bank passbook", "FAQ; bank account proof."),
("Project report", "FAQ; business/project documentation."),
("Application form", "FAQ and application instructions; submission form, not a supporting document.")
]
},
16: {
"file": "slg_2e0f2f7d.txt",
"support": ["Aadhaar Card", "Caste Certificate", "Income Certificate", "Bank Passbook"],
"conditional": [],
"additional": [
("Law Degree Certificate", "FAQ; educational qualification proof.")
]
},
17: {
"file": "sss(1)_c2f04b51.txt",
"support": ["Income certificate", "Aadhaar card", "Bank Passbook"],
"conditional": [
("Self-Declaration Form from Surety", "FAQ; where a surety is applicable.")
],
"additional": [
("Passport-size photographs", "FAQ; latest two photographs mentioned."),
("Caste certificate", "FAQ; additional certificate mention."),
("Business project report", "FAQ; project documentation."),
("Self-Declaration Form", "FAQ; applicant declaration."),
("Printout of online application", "FAQ; application submission item, not a supporting document.")
]
},
18: {
"file": "subsidy-scheme-for-taxi_f768afea.txt",
"support": [
"Online application", "Two latest passport photos", "Caste certificate",
"Income certificate", "Aadhaar copy", "Driving licence copy",
"Affidavit of non-availment of vehicle loan under state government scheme",
"Affidavit that vehicle will not be transferred during loan period",
"Bank passbook copy", "Vehicle quotation copy", "Self-declaration form"
],
"conditional": [],
"additional": []
},
19: {
"file": "thayi-bhagya_4370c2c0.txt",
"support": ["Domicile certificate", "Ration card", "Caste certificate", "Aadhar Card"],
"conditional": [],
"additional": []
},
20: {
"file": "unnati_1a2b141b.txt",
"support": ["Aadhar Card"],
"conditional": [],
"additional": []
},
21: {
"file": "us_e623dfc2.txt",
"support": ["Photograph", "Ration Card", "Income Certificate", "Caste Certificate"],
"conditional": [],
"additional": [
("Identity proof", "FAQ; additional identity proof mention."),
("Address proof", "FAQ; additional residence proof mention."),
("BPL certificate", "FAQ; additional eligibility proof mention."),
("Educational qualification certificate", "FAQ; educational qualification proof."),
("Project report", "FAQ; business/project documentation."),
("Application form", "FAQ and application instructions; submission form, not a supporting document.")
]
},
22: {
"file": "vfas_629a2379.txt",
"support": [
"Aadhaar card", "Caste certificate", "Income certificate",
"Previous year's marks card"
],
"conditional": [
("Medical certificate", "Existing source list says this is required only if applicable.")
],
"additional": [
("Printed application form", "Application instructions; hard-copy submission to the college, not a supporting document.")
]
}
}

def main():
    if not DB.exists():
        raise SystemExit(f"Database not found: {DB}")

    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        conn.execute("BEGIN IMMEDIATE")

        columns = {
            row[1] for row in conn.execute("PRAGMA table_info(scheme_documents)")
        }
        if "document_category" not in columns:
            raise RuntimeError("document_category column is missing. Stop and inspect the database.")

        db_schemes = {
            row[0]: row[1]
            for row in conn.execute("SELECT id, source_file FROM schemes")
        }

        if set(db_schemes) != set(SCHEMES):
            raise RuntimeError(
                f"Scheme IDs do not match. Database: {sorted(db_schemes)}; "
                f"manifest: {sorted(SCHEMES)}"
            )

        for scheme_id, data in SCHEMES.items():
            if db_schemes[scheme_id] != data["file"]:
                raise RuntimeError(
                    f"Source filename mismatch for scheme {scheme_id}: "
                    f"{db_schemes[scheme_id]} != {data['file']}"
                )

        inserted = {"supporting": 0, "conditional": 0, "additional_mention": 0}
        skipped = 0

        for scheme_id, data in SCHEMES.items():
            order = 0

            entries = []
            for name in data["support"]:
                entries.append(("supporting", name, 1, None,
                    "Carried forward from the existing documents_required field."))

            for name, condition in data["conditional"]:
                entries.append(("conditional", name, 0, condition,
                    "Conditional reference from the extracted source material."))

            for name, note in data["additional"]:
                entries.append(("additional_mention", name, None, None, note))

            for category, name, mandatory, conditions, note in entries:
                # Prevent duplicate rows if the script is run again.
                exists = conn.execute("""
                    SELECT 1 FROM scheme_documents
                    WHERE scheme_id = ?
                      AND document_name = ?
                      AND document_category = ?
                """, (scheme_id, name, category)).fetchone()

                if exists:
                    skipped += 1
                    continue

                if category == "supporting":
                    full_note = (
                        f"{note} Source file: {data['file']} "
                        "Not independently verified against a current official source."
                    )
                else:
                    full_note = (
                        f"{note} Source file: {data['file']} "
                        "Extracted mention; not independently verified against a current official source."
                    )

                conn.execute("""
                    INSERT INTO scheme_documents (
                        scheme_id, document_name, is_mandatory,
                        conditions, notes, source_id, display_order,
                        verification_status, document_category
                    )
                    VALUES (?, ?, ?, ?, ?, NULL, ?, ?, ?)
                """, (
                    scheme_id, name, mandatory, conditions, full_note,
                    order, "pending_official_verification", category
                ))

                inserted[category] += 1
                order += 1

        # Confirm every scheme received at least one supporting-document row.
        missing_support = conn.execute("""
            SELECT s.id, s.scheme_name
            FROM schemes s
            LEFT JOIN scheme_documents d
              ON d.scheme_id = s.id
             AND d.document_category = 'supporting'
            GROUP BY s.id
            HAVING COUNT(d.id) = 0
        """).fetchall()

        if missing_support:
            raise RuntimeError(
                "Schemes missing supporting documents: " + str(missing_support)
            )

        conn.commit()

        print("\nIMPORT COMPLETED")
        print("Inserted supporting:", inserted["supporting"])
        print("Inserted conditional:", inserted["conditional"])
        print("Inserted additional mentions:", inserted["additional_mention"])
        print("Skipped existing duplicates:", skipped)

        print("\nDOCUMENT COUNTS BY CATEGORY")
        for row in conn.execute("""
            SELECT document_category, COUNT(*)
            FROM scheme_documents
            GROUP BY document_category
            ORDER BY document_category
        """):
            print(row[0], ":", row[1])

        print("\nSCHEME COVERAGE")
        print("Schemes:", conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0])
        print("Schemes with document records:",
              conn.execute("SELECT COUNT(DISTINCT scheme_id) FROM scheme_documents").fetchone()[0])

        print("\nVERIFICATION STATUS COUNTS")
        for row in conn.execute("""
            SELECT verification_status, COUNT(*)
            FROM scheme_documents
            GROUP BY verification_status
        """):
            print(row[0], ":", row[1])

        print("\nOriginal documents_required values were not modified.")

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()
