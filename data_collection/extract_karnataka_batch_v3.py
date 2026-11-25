import csv
import json
import re
from pathlib import Path

try:
    from ftfy import fix_text
except ImportError:
    fix_text = lambda value: value

SOURCE_DIR = Path("data_collection/karnataka_state")
OUTPUT_DIR = Path("data_collection/karnataka_batch_v3")
REPORT_DIR = Path("data_collection/reports")

SCHEME_NAMES = {
    "airavata copy_2e47841a.txt": "Airavata Scheme",
    "bys_fd25cb38.txt": "Bhagyalaxmi Scheme",
    "dlbe copy_a5423ab5.txt": "Direct Loans For Business Enterprise",
    "gks_0a34cd23.txt": "Ganga Kalyana Scheme",
    "idcm_2dc82ca5.txt": "Incentive For The Devadasi Children's Marriage",
    "iftsm_732f4101.txt": "Incentive For The Simple Marriage",
    "iscwr_8cd13d26.txt": "Incentive For The SC Widow Remarriage",
    "kapy(1)_91b07267.txt": "Krushy Aranya Protsaha Yojane",
    "karpy_4edba104.txt": "Krushy Aranya Protsaha Yojane",
    "madilu_48bbcbe3.txt": "Madilu Kit",
    "nsy_3e5e7864.txt": "Nekar Samman Yojana",
    "pdos copy_617e0d9f.txt": "Prabhuddha Overseas Scholarship",
    "prerana copy_c043b773.txt": "Prerana (Micro Credit Finance) Scheme",
    "samruddhischeme_d7bb18cc.txt": "Samruddhi Scheme",
    "ses_90b853d7.txt": "Self Employment Scheme",
    "slg_2e0f2f7d.txt": "Stipend To Law Graduates",
    "sss(1)_c2f04b51.txt": "Shrama Shakthi Scheme",
    "subsidy-scheme-for-taxi_f768afea.txt": "Subsidy Scheme For Purchase Of Taxi / Goods Vehicle / Passenger Autorickshaw",
    "thayi-bhagya_4370c2c0.txt": "Thayi Bhagya Scheme",
    "unnati_1a2b141b.txt": "Unnati Scheme",
    "us_e623dfc2.txt": "Udyogini Scheme",
    "vfas_629a2379.txt": "Vidyasiri-Food and Accommodation Scholarship Scheme"
}

HEADINGS = [
    ("benefits", "Benefits"),
    ("eligibility", "Eligibility"),
    ("exclusions", "Exclusions"),
    ("application_process", "Application Process"),
    ("documents_required", "Documents Required"),
    ("faqs", "Frequently Asked Questions"),
    ("sources_and_references", "Sources And References")
]

def clean_text(value):
    value = fix_text(value or "")
    value = value.replace("\ufeff", "").replace("\xa0", " ")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip(" \n\t:-")

def heading_pattern(label):
    parts = label.split()
    return re.compile(
        r"(?<![A-Za-z])" + r"\s*".join(map(re.escape, parts)) +
        r"(?![a-z])",
        re.IGNORECASE
    )

def find_actual_heading(text, label, start):
    pattern = heading_pattern(label)

    for match in pattern.finditer(text, start):
        # A real section heading is normally followed by a capitalized
        # word, a number, or punctuation. This skips ordinary prose mentions.
        following = text[match.end():match.end() + 12].lstrip()

        if following and (
            following[0].isupper()
            or following[0].isdigit()
            or following[0] in ":.-"
        ):
            return match

    return None

def extract_sections(text):
    warnings = []
    positions = {}

    details = find_actual_heading(text, "Details", 400)

    if details:
        content_start = details.end()
    else:
        content_start = 400
        warnings.append("Details heading not confidently detected")

    cursor = content_start

    for key, label in HEADINGS:
        match = find_actual_heading(text, label, cursor)

        if match:
            positions[key] = (match.start(), match.end())
            cursor = match.end()

    if not positions:
        warnings.append("No section headings detected")

    first_section = min(
        (start for start, end in positions.values()),
        default=len(text)
    )

    description = clean_text(text[content_start:first_section])

    sections = {}

    for index, (key, label) in enumerate(HEADINGS):
        if key not in positions:
            sections[key] = ""
            warnings.append(label + " heading not detected")
            continue

        start, body_start = positions[key]

        later = [
            section_start
            for section_start, section_end in positions.values()
            if section_start > start
        ]

        end = min(later, default=len(text))

        # Remove common website footer text if it appears in the last section.
        content = text[body_start:end]

        if key == "sources_and_references":
            footer = re.search(
                r"(?:Was this helpful\?|News and Updates|"
                r"Contact UsScreen Reader|Last Updated On)",
                content,
                re.IGNORECASE
            )
            if footer:
                content = content[:footer.start()]

        sections[key] = clean_text(content)

    return description, sections, warnings, positions

def as_text_list(value):
    return [value] if value else []

def process_file(source_file):
    raw = source_file.read_text(encoding="utf-8", errors="replace")
    description, sections, warnings, positions = extract_sections(raw)

    application_text = sections["application_process"]
    faq_text = sections["faqs"]

    result = {
        "scheme_name": SCHEME_NAMES.get(source_file.name, source_file.stem),
        "state": "Karnataka",
        "description": description,
        "benefits": as_text_list(sections["benefits"]),
        "eligibility": as_text_list(sections["eligibility"]),
        "exclusions": as_text_list(sections["exclusions"]),
        "application_process": (
            [{
                "step_number": None,
                "title": "",
                "description": application_text
            }] if application_text else []
        ),
        "documents_required": as_text_list(sections["documents_required"]),
        "faqs": (
            [{"question": "", "answer": faq_text}] if faq_text else []
        ),
        "sources_and_references": sections["sources_and_references"] or None,
        "source_file": source_file.name,
        "source_dataset": "shrijayan/gov_myscheme",
        "verification_status": "pending_official_verification",
        "official_source_url": None,
        "extraction_warnings": warnings
    }

    return result, positions, warnings

def main():
    if not SOURCE_DIR.exists():
        print("ERROR: Source folder not found:", SOURCE_DIR)
        return

    sources = sorted(SOURCE_DIR.glob("*.txt"))

    if not sources:
        print("ERROR: No TXT files found.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    conflicts = [
        OUTPUT_DIR / (source.stem + ".json")
        for source in sources
        if (OUTPUT_DIR / (source.stem + ".json")).exists()
    ]

    if conflicts:
        print("STOPPED: V3 output files already exist. Nothing overwritten.")
        for path in conflicts:
            print("-", path.name)
        return

    report = []
    created = 0

    for source in sources:
        try:
            data, positions, warnings = process_file(source)

            output = OUTPUT_DIR / (source.stem + ".json")
            output.write_text(
                json.dumps(data, ensure_ascii=False, indent=4),
                encoding="utf-8"
            )

            created += 1
            report.append({
                "scheme_name": data["scheme_name"],
                "source_file": source.name,
                "json_file": output.name,
                "description_found": bool(data["description"]),
                "benefits_found": bool(data["benefits"]),
                "eligibility_found": bool(data["eligibility"]),
                "exclusions_found": bool(data["exclusions"]),
                "application_found": bool(data["application_process"]),
                "documents_found": bool(data["documents_required"]),
                "faqs_found": bool(data["faqs"]),
                "sources_found": bool(data["sources_and_references"]),
                "detected_sections": len(positions),
                "warnings": " | ".join(warnings),
                "status": "extracted"
            })

            print("SUCCESS:", source.name)

        except Exception as error:
            report.append({
                "scheme_name": SCHEME_NAMES.get(source.name, source.stem),
                "source_file": source.name,
                "json_file": "",
                "description_found": False,
                "benefits_found": False,
                "eligibility_found": False,
                "exclusions_found": False,
                "application_found": False,
                "documents_found": False,
                "faqs_found": False,
                "sources_found": False,
                "detected_sections": 0,
                "warnings": str(error),
                "status": "ERROR"
            })
            print("FAILED:", source.name, error)

    report_file = REPORT_DIR / "karnataka_batch_extraction_v3.csv"

    with report_file.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=report[0].keys())
        writer.writeheader()
        writer.writerows(report)

    print("\n========== V3 SUMMARY ==========")
    print("TXT files:", len(sources))
    print("JSON files created:", created)
    print("Errors:", len(sources) - created)
    print("Output:", OUTPUT_DIR)
    print("Report:", report_file)
    print("================================")

if __name__ == "__main__":
    main()
