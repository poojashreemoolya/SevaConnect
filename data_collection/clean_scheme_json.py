
import json
import re
import shutil
from pathlib import Path

JSON_DIR = Path("data_collection/karnataka_json")
BACKUP_DIR = Path("data_collection/karnataka_json_backup")
REPORT_DIR = Path("data_collection/reports")

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Website interface/footer content that should not appear
# as scheme information.
NOISE_MARKERS = [
    "Was this helpful?",
    "News and Updates",
    "No new news and updates available",
    "Something went wrong. Please try again",
    "You need to sign in before applying for schemes",
    "Digital India Corporation",
    "Ministry of Electronics",
    "Quick Links",
    "Terms & Conditions",
    "Accessibility Statement",
    "Last Updated On :",
    "Get in touch",
    "Useful Links",
]

def clean_spacing(text):
    if not isinstance(text, str):
        return text

    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text).strip()

    # Add spaces at common concatenated sentence boundaries.
    text = re.sub(r"(?<=[.!?])(?=[A-Z])", " ", text)
    text = re.sub(r"(?<=[a-z])(?=Step\s+\d)", " ", text)
    text = re.sub(r"(?<=\d)(?=[A-Z][a-z])", " ", text)

    return text.strip()

def remove_footer(text):
    if not isinstance(text, str):
        return text

    # Cut at the earliest known website-footer marker.
    positions = [
        text.lower().find(marker.lower())
        for marker in NOISE_MARKERS
        if text.lower().find(marker.lower()) != -1
    ]

    if positions:
        text = text[:min(positions)]

    return clean_spacing(text)

def main():
    if not JSON_DIR.exists():
        print("JSON folder not found.")
        return

    if not BACKUP_DIR.exists():
        print("Backup folder not found. Stopping for safety.")
        return

    files = list(JSON_DIR.glob("*.json"))
    report = []

    for file in files:
        try:
            data = json.loads(file.read_text(encoding="utf-8"))

            # Clean text fields without deleting useful instructions.
            for field in [
                "description",
                "benefits",
                "eligibility",
                "exclusions",
                "application_process",
                "documents_required",
                "faqs",
            ]:
                if isinstance(data.get(field), str):
                    data[field] = clean_spacing(data[field])

            # Do not treat scraped website interface text as
            # a verified official source.
            data["sources_and_references"] = None
            data["official_source_url"] = None

            data["verification_status"] = "pending_official_verification"

            file.write_text(
                json.dumps(data, ensure_ascii=False, indent=4),
                encoding="utf-8"
            )

            report.append({
                "file": file.name,
                "status": "cleaned",
                "source_reference": "set_to_null"
            })

        except Exception as error:
            report.append({
                "file": file.name,
                "status": "error",
                "source_reference": str(error)
            })

    import csv

    report_file = REPORT_DIR / "cleaning_report.csv"

    with report_file.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["file", "status", "source_reference"]
        )
        writer.writeheader()
        writer.writerows(report)

    print("\n========== CLEANING COMPLETE ==========")
    print("JSON files processed:", len(files))
    print("Successful:", sum(r["status"] == "cleaned" for r in report))
    print("Report:", report_file.resolve())
    print("Backup preserved:", BACKUP_DIR.resolve())


if __name__ == "__main__":
    main()
