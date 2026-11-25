
import json
import re
import csv
from pathlib import Path
from ftfy import fix_text

SOURCE = Path("data_collection/karnataka_state")
OUTPUT = Path("data_collection/karnataka_json")
REPORTS = Path("data_collection/reports")

OUTPUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

SECTION_NAMES = [
    "Details",
    "Benefits",
    "Eligibility",
    "Exclusions",
    "Application Process",
    "Documents Required",
    "Frequently Asked Questions",
    "Sources And References",
]

def clean_text(text):
    text = fix_text(text)
    text = text.replace("\ufeff", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def extract_sections(body):
    positions = {}

    # Search headings in their expected order.
    # This avoids selecting repeated footer headings.
    cursor = 0

    for heading in SECTION_NAMES:
        position = body.find(heading, cursor)

        if position != -1:
            positions[heading] = position
            cursor = position + len(heading)
        else:
            positions[heading] = None

    sections = {}

    found = [
        (name, position)
        for name, position in positions.items()
        if position is not None
    ]

    for heading, start in found:
        content_start = start + len(heading)

        later_positions = [
            position
            for name, position in found
            if position > start
        ]

        content_end = min(later_positions) if later_positions else len(body)

        value = body[content_start:content_end].strip()

        if heading == "Application Process":
            value = re.sub(r"^Online", "", value, flags=re.IGNORECASE)

        sections[heading] = value if value else None

    for heading in SECTION_NAMES:
        sections.setdefault(heading, None)

    return sections

def extract_scheme(file_path):
    raw = file_path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    text = clean_text(raw)

    title_match = re.search(
        r"^(.*?)Are you sure you want to sign out",
        text,
        re.IGNORECASE
    )

    title = (
        title_match.group(1).strip()
        if title_match
        else file_path.stem
    )

    marker = re.search(
        r"Check Eligibility",
        text,
        re.IGNORECASE
    )

    body = text[marker.end():] if marker else text

    details_position = body.find("Details")

    if details_position != -1:
        body = body[details_position:]

    sections = extract_sections(body)

    return {
        "scheme_name": title,
        "state": "Karnataka",
        "description": sections["Details"],
        "benefits": sections["Benefits"],
        "eligibility": sections["Eligibility"],
        "exclusions": sections["Exclusions"],
        "application_process": sections["Application Process"],
        "documents_required": sections["Documents Required"],
        "faqs": sections["Frequently Asked Questions"],
        "sources_and_references": sections["Sources And References"],
        "source_file": file_path.name,
        "source_dataset": "shrijayan/gov_myscheme",
        "verification_status": "pending_official_verification",
        "official_source_url": None
    }

summary = []

for file_path in sorted(SOURCE.glob("*.txt")):
    try:
        scheme = extract_scheme(file_path)

        output_file = OUTPUT / f"{file_path.stem}.json"

        with output_file.open("w", encoding="utf-8") as file:
            json.dump(
                scheme,
                file,
                ensure_ascii=False,
                indent=4
            )

        summary.append({
            "scheme_name": scheme["scheme_name"],
            "source_file": file_path.name,
            "json_file": output_file.name,
            "description_found": bool(scheme["description"]),
            "benefits_found": bool(scheme["benefits"]),
            "eligibility_found": bool(scheme["eligibility"]),
            "application_process_found": bool(scheme["application_process"]),
            "documents_found": bool(scheme["documents_required"]),
            "status": "processed"
        })

    except Exception as error:
        summary.append({
            "scheme_name": file_path.stem,
            "source_file": file_path.name,
            "json_file": "",
            "description_found": False,
            "benefits_found": False,
            "eligibility_found": False,
            "application_process_found": False,
            "documents_found": False,
            "status": f"error: {error}"
        })

report_file = REPORTS / "karnataka_extraction_report.csv"

with report_file.open(
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=summary[0].keys()
    )
    writer.writeheader()
    writer.writerows(summary)

print("\n========== EXTRACTION COMPLETE ==========")
print("TXT files processed:", len(summary))
print(
    "JSON files created:",
    sum(1 for item in summary if item["status"] == "processed")
)
print("Report:", report_file.resolve())
