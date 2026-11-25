import json
import re
from pathlib import Path

try:
    from ftfy import fix_text
except ImportError:
    fix_text = lambda text: text

SOURCE_DIR = Path("data_collection/karnataka_state")
OUTPUT_DIR = Path("data_collection/karnataka_batch_v2")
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
    if not value:
        return ""

    value = fix_text(value)
    value = value.replace("\ufeff", "")
    value = value.replace("\xa0", " ")
    value = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", value)
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip(" \n\t:-")

def find_details_start(text):
    for match in re.finditer(r"Details", text, re.IGNORECASE):
        tail = text[match.end():].lstrip()

        # Skip the navigation-menu occurrence of "Details".
        if re.match(
            r"(?:Benefits|Eligibility|Exclusions|Application Process|"
            r"Documents Required|Frequently Asked Questions)",
            tail,
            re.IGNORECASE
        ):
            continue

        return match.end()

    return None

def find_heading(text, heading, start):
    pattern = re.compile(re.escape(heading), re.IGNORECASE)

    for match in pattern.finditer(text, start):
        # Avoid treating "Check Eligibility" as a section heading.
        before = text[max(0, match.start() - 18):match.start()]
        if heading.lower() == "eligibility" and re.search(
            r"Check\s+$", before, re.IGNORECASE
        ):
            continue

        return match

    return None

def remove_repeated_heading(value, heading):
    value = value.strip()

    # Some extracted pages repeat a heading, e.g. "BenefitsBenefits".
    if value.lower().startswith(heading.lower()):
        value = value[len(heading):].strip()

    return value

def split_items(value):
    value = clean_text(value)
    if not value:
        return []

    # Split at sentence endings and common numbered/bullet list boundaries.
    parts = re.split(
        r"(?<=[.!?])\s+(?=[A-Z0-9])|"
        r"\s+(?=(?:\d+[.)]|[-•])\s*)",
        value
    )

    return [part.strip(" -•\t") for part in parts if part.strip(" -•\t")]

def parse_application(value):
    value = clean_text(value)
    if not value:
        return []

    pattern = re.compile(
        r"Step\s+0*(\d+)\s*:",
        re.IGNORECASE
    )
    matches = list(pattern.finditer(value))

    if not matches:
        # Preserve the text without pretending unnumbered sentences are steps.
        return split_items(value)

    steps = []

    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(value)
        content = value[match.end():end].strip()

        # Separate a short step title from its description when possible.
        boundary = re.search(r"(?<=[a-z])(?=[A-Z])", content)

        if boundary:
            title = content[:boundary.start()].strip(" :-")
            description = content[boundary.start():].strip()
        else:
            title = ""
            description = content

        steps.append({
            "step_number": int(match.group(1)),
            "title": title,
            "description": description
        })

    return steps

def parse_faqs(value):
    value = clean_text(value)
    if not value:
        return []

    question_pattern = re.compile(
        r"\b(?:What|Who|Whom|Which|When|Where|Why|How|Can|Could|"
        r"Do|Does|Did|Is|Are|Will|Would|Should)\b"
        r"[^?]{1,250}\?",
        re.IGNORECASE
    )

    matches = list(question_pattern.finditer(value))
    if not matches:
        return [{"question": "", "answer": value}]

    faqs = []

    for index, match in enumerate(matches):
        answer_end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(value)
        )

        faqs.append({
            "question": match.group().strip(),
            "answer": value[match.end():answer_end].strip()
        })

    return faqs

def extract_sections(text):
    details_start = find_details_start(text)

    if details_start is None:
        raise ValueError("Could not locate the actual Details section")

    positions = {}
    cursor = details_start

    for key, heading in HEADINGS:
        match = find_heading(text, heading, cursor)

        if match:
            positions[key] = (match.start(), match.end())
            cursor = match.end()

    # The description is the content between Details and Benefits.
    first_section = min(
        (start for start, end in positions.values()),
        default=len(text)
    )

    description = text[details_start:first_section]
    description = remove_repeated_heading(description, "Details")

    sections = {}

    for index, (key, heading) in enumerate(HEADINGS):
        if key not in positions:
            sections[key] = ""
            continue

        start, content_start = positions[key]

        later_positions = [
            section_start
            for later_key, (section_start, section_end) in positions.items()
            if section_start > start
        ]

        end = min(later_positions, default=len(text))

        # Avoid including common webpage footer content in the FAQ.
        if key == "faqs":
            footer_matches = [
                text.find(marker, content_start, end)
                for marker in (
                    "LinksAbout Us",
                    "Last Updated On",
                    "Terms and Conditions",
                    "Privacy Policy"
                )
            ]
            footer_matches = [p for p in footer_matches if p >= 0]
            if footer_matches:
                end = min(end, min(footer_matches))

        content = text[content_start:end]
        sections[key] = remove_repeated_heading(content, heading)

    return clean_text(description), sections

def process_file(source_file):
    raw_text = source_file.read_text(encoding="utf-8", errors="replace")
    description, sections = extract_sections(raw_text)

    benefits = split_items(sections["benefits"])
    eligibility = split_items(sections["eligibility"])
    exclusions = split_items(sections["exclusions"])
    application = parse_application(sections["application_process"])
    documents = split_items(sections["documents_required"])
    faqs = parse_faqs(sections["faqs"])

    result = {
        "scheme_name": SCHEME_NAMES.get(source_file.name, source_file.stem),
        "state": "Karnataka",
        "description": description,
        "benefits": benefits,
        "eligibility": eligibility,
        "exclusions": exclusions,
        "application_process": application,
        "documents_required": documents,
        "faqs": faqs,
        "sources_and_references": sections["sources_and_references"] or None,
        "source_file": source_file.name,
        "source_dataset": "shrijayan/gov_myscheme",
        "verification_status": "pending_official_verification",
        "official_source_url": None
    }

    return result

def main():
    if not SOURCE_DIR.exists():
        print("ERROR: Source folder not found:", SOURCE_DIR)
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    source_files = sorted(SOURCE_DIR.glob("*.txt"))

    if not source_files:
        print("ERROR: No TXT files found.")
        return

    # Never overwrite existing pilot JSON files.
    conflicts = [
        OUTPUT_DIR / (source.stem + ".json")
        for source in source_files
        if (OUTPUT_DIR / (source.stem + ".json")).exists()
    ]

    if conflicts:
        print("STOPPED: Some output files already exist.")
        for path in conflicts:
            print(" -", path.name)
        print("No files were overwritten. Move or rename those outputs before retrying.")
        return

    report = []
    success_count = 0

    for source_file in source_files:
        output_file = OUTPUT_DIR / (source_file.stem + ".json")

        try:
            data = process_file(source_file)

            output_file.write_text(
                json.dumps(data, ensure_ascii=False, indent=4),
                encoding="utf-8"
            )

            success_count += 1

            report.append({
                "scheme_name": data["scheme_name"],
                "source_file": source_file.name,
                "json_file": output_file.name,
                "description_found": bool(data["description"]),
                "benefits_count": len(data["benefits"]),
                "eligibility_count": len(data["eligibility"]),
                "exclusions_count": len(data["exclusions"]),
                "application_items_count": len(data["application_process"]),
                "documents_count": len(data["documents_required"]),
                "faqs_count": len(data["faqs"]),
                "sources_found": bool(data["sources_and_references"]),
                "status": "extracted"
            })

            print("SUCCESS:", source_file.name)

        except Exception as error:
            report.append({
                "scheme_name": SCHEME_NAMES.get(source_file.name, source_file.stem),
                "source_file": source_file.name,
                "json_file": "",
                "description_found": False,
                "benefits_count": 0,
                "eligibility_count": 0,
                "exclusions_count": 0,
                "application_items_count": 0,
                "documents_count": 0,
                "faqs_count": 0,
                "sources_found": False,
                "status": "ERROR: " + str(error)
            })

            print("FAILED:", source_file.name, "->", error)

    import csv

    report_file = REPORT_DIR / "karnataka_batch_extraction_v2.csv"

    with report_file.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=report[0].keys())
        writer.writeheader()
        writer.writerows(report)

    print("\n========== BATCH SUMMARY ==========")
    print("TXT files found:", len(source_files))
    print("JSON files created:", success_count)
    print("Errors:", len(source_files) - success_count)
    print("Output folder:", OUTPUT_DIR)
    print("Quality report:", report_file)
    print("===================================")

if __name__ == "__main__":
    main()

