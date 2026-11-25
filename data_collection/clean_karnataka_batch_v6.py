from pathlib import Path
import json
import re
import csv

SOURCE = Path("data_collection/karnataka_batch_v4")
OUTPUT = Path("data_collection/karnataka_batch_v6")
REPORT = Path("data_collection/reports/karnataka_batch_cleaning_v6.csv")

OUTPUT.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)

DOCUMENT_NAMES = [
    "Passport size photograph",
    "Bonafide certificate",
    "Category certificate",
    "Age proof certificate",
    "Valid mobile number",
    "Disability certificate",
    "Income certificate",
    "Domicile certificate",
    "Birth certificate",
    "Aadhaar card",
    "Aadhar card",
    "Ration card",
    "Rashan card",
    "PAN card",
    "Driving License",
    "Bank passbook",
    "Caste certificate",
    "Marks card",
    "Photograph",
    "Identity proof",
]

QUESTION_PATTERN = re.compile(
    r'\b(?:What|Which|Who|How|When|Where|Why|Can|Is|Are|Does|Do)\b'
    r'[^?]{1,180}\?',
    re.IGNORECASE
)

def as_text(value):
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                parts.append(str(item.get("description", item.get("answer", ""))))
        return " ".join(x for x in parts if x)
    if isinstance(value, dict):
        return str(value.get("description", value.get("answer", "")))
    return str(value)

def clean_text(value):
    text = as_text(value)
    text = text.replace("ï»¿", " ").replace("Â", " ")
    text = text.replace("\u200b", " ")
    text = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', text)
    text = re.sub(r'(?<=[.!?])(?=[A-Z])', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip(" \t\r\n-")


def split_numbered_items(value):
    text = clean_text(value)
    if not text:
        return []

    # Split only when a numbered item is followed by an uppercase word.
    # This avoids splitting currency values such as Rs.1,00,000.
    text = re.sub(
        r'(?<=[A-Za-z)])(?=\d{1,2}\.\s*[A-Z])',
        ' ',
        text
    )
    parts = re.split(r'(?<![0-9,])(?=\d{1,2}\.\s*[A-Z])', text)
    return [p.strip() for p in parts if p.strip()]


def split_benefits(value):
    text = clean_text(value)
    if not text:
        return []

    # Protect common abbreviations from being treated as sentence endings.
    text = re.sub(r'\bDr\.', 'Dr<PERIOD>', text)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    parts = [p.replace("Dr<PERIOD>", "Dr.") for p in parts]
    return [p.strip() for p in parts if p.strip()]


def split_documents(value):
    text = clean_text(value)
    if not text:
        return []

    names = sorted(DOCUMENT_NAMES, key=len, reverse=True)
    pattern = re.compile("|".join(re.escape(n) for n in names), re.IGNORECASE)

    # Find complete known document names, longest matches first.
    found = [m.group(0).strip() for m in pattern.finditer(text)]
    return found

def split_application(value):
    text = clean_text(value)
    if not text:
        return []

    matches = list(re.finditer(r'\bStep\s*(\d+)\s*\.?', text, re.IGNORECASE))
    if not matches:
        return [{
            "step_number": None,
            "title": "",
            "description": text
        }]

    steps = []
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        description = text[match.end():end].strip(" .:-")
        steps.append({
            "step_number": int(match.group(1)),
            "title": "",
            "description": description
        })
    return steps


def split_faqs(value):
    text = clean_text(value)
    if not text:
        return []

    # Questions must start with a capitalized question word and end
    # before a sentence boundary. This avoids matching "can" inside answers.
    pattern = re.compile(
        r'(?<![a-z])(?:What|Which|Who|How|When|Where|Why|Can|Is|Are|Does|Do)'
        r'\b[^.!?]{1,180}\?',
    )
    matches = list(pattern.finditer(text))

    if not matches:
        return [{"question": "", "answer": text}]

    faqs = []
    for i, match in enumerate(matches):
        answer_start = match.end()
        answer_end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        faqs.append({
            "question": match.group(0).strip(),
            "answer": text[answer_start:answer_end].strip(" .:-")
        })
    return faqs

def clean_sources(value):
    text = clean_text(value)
    text = re.sub(r'(?i)Was this helpful\??', '', text)
    text = re.sub(r'(?i)News and Updates.*$', '', text)
    text = re.sub(r'(?i)Share\s*$', '', text)
    text = re.sub(r'(?i)Ok\s*$', '', text)
    return text.strip(" .:-") or None

rows = []
created = 0

for source_file in sorted(SOURCE.glob("*.json")):
    try:
        data = json.loads(source_file.read_text(encoding="utf-8-sig"))

        data["description"] = clean_text(data.get("description"))
        data["benefits"] = split_benefits(data.get("benefits"))
        data["eligibility"] = split_numbered_items(data.get("eligibility"))
        data["exclusions"] = split_numbered_items(data.get("exclusions"))
        data["application_process"] = split_application(data.get("application_process"))
        data["documents_required"] = split_documents(data.get("documents_required"))
        data["faqs"] = split_faqs(data.get("faqs"))
        data["sources_and_references"] = clean_sources(
            data.get("sources_and_references")
        )

        warnings = list(data.get("extraction_warnings") or [])
        if not data["benefits"]:
            warnings.append("No benefits text extracted")
        if not data["eligibility"]:
            warnings.append("No eligibility text extracted")
        if not data["documents_required"]:
            warnings.append("No documents extracted")
        if not data["faqs"] or all(not item["question"] for item in data["faqs"]):
            warnings.append("FAQ questions need manual review")
        if not data["sources_and_references"]:
            warnings.append("No usable source reference extracted")

        data["cleaning_warnings"] = list(dict.fromkeys(warnings))

        output_file = OUTPUT / source_file.name
        if output_file.exists():
            print(f"SKIPPED (already exists): {source_file.name}")
            continue

        output_file.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
        created += 1

        rows.append({
            "scheme_name": data.get("scheme_name", source_file.stem),
            "benefits_count": len(data["benefits"]),
            "eligibility_count": len(data["eligibility"]),
            "application_steps": len(data["application_process"]),
            "documents_count": len(data["documents_required"]),
            "faq_count": len(data["faqs"]),
            "warnings": " | ".join(data["cleaning_warnings"])
        })
        print(f"PROCESSED: {source_file.name}")

    except Exception as exc:
        print(f"ERROR: {source_file.name}: {exc}")
        rows.append({
            "scheme_name": source_file.stem,
            "benefits_count": 0,
            "eligibility_count": 0,
            "application_steps": 0,
            "documents_count": 0,
            "faq_count": 0,
            "warnings": f"Processing error: {exc}"
        })

if rows:
    with REPORT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

print("\n========== V5 CLEANING SUMMARY ==========")
print(f"V4 JSON files found: {len(list(SOURCE.glob('*.json')))}")
print(f"V5 JSON files created: {created}")
print(f"Output folder: {OUTPUT}")
print(f"Report: {REPORT}")
print("=========================================")
