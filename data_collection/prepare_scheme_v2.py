
import json
import re
from pathlib import Path

# Input and output folders
SOURCE_DIR = Path("data_collection/karnataka_json")
OUTPUT_DIR = Path("data_collection/karnataka_json_v2")


def split_sentences(text):
    if not text:
        return []

    text = str(text)

    # Fix known joined words
    text = text.replace("tolink", "to link")
    text = text.replace("limitsbased", "limits based")
    text = text.replace("arenot", "are not")

    sentences = re.split(
        r"(?<=[.!?])\s+(?=[A-Z])",
        text
    )

    return [
        item.strip()
        for item in sentences
        if item.strip()
    ]


def shorten_description(text, max_length=180):
    if not text:
        return ""

    text = re.sub(r"\s+", " ", str(text)).strip()

    sentences = re.split(r"(?<=[.!?])\s+", text)
    description = sentences[0].strip()

    if len(description) > max_length:
        description = (
            description[:max_length - 3]
            .rsplit(" ", 1)[0]
            .rstrip(".,;: ")
            + "..."
        )

    return description


def split_steps(text):
    if not text:
        return []

    text = str(text)

    matches = list(
        re.finditer(r"Step\s+(\d+)\s\*:", text, re.IGNORECASE)
    )

    if not matches:
        return []

    steps = []

    for i, match in enumerate(matches):
        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        content = text[match.end():end].strip()

        # Find where the title ends and description begins
        boundary = re.search(r"(?<=[a-z])(?=[A-Z])", content)

        if boundary:
            title = content[:boundary.start()].strip()
            description = content[boundary.start():].strip()
        else:
            title = content
            description = ""

        steps.append({
            "step_number": int(match.group(1)),
            "title": title,
            "description": description
        })

    return steps


def split_documents(text):
    if not text:
        return []

    text = str(text)

    patterns = [
        r"Aadhaar\s+card",
        r"Bank\s+account\s+details",
        r"Caste\s+certificate",
        r"Income\s+certificate",
        r"Previous\s+year's\s+marks\s+card",
        r"Medical\s\*certificate"
    ]

    combined_pattern = re.compile(
        "|".join(f"(?:{p})" for p in patterns),
        re.IGNORECASE
    )

    matches = list(combined_pattern.finditer(text))
    documents = []

    for i, match in enumerate(matches):
        start = match.start()

        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        document = text[start:end].strip()

        if document:
            documents.append(document)

    return documents


def split_faqs(text):
    if not text:
        return []

    text = str(text)

    # Fix known joined words
    text = re.sub(r"\bGovernmentof\b", "Government of", text)
    text = re.sub(r"\btwomale\b", "two male", text)
    text = re.sub(r"\bthroughthe\b", "through the", text)

    # Identify FAQ questions
    question_pattern = re.compile(
        r"\b(?:What is|Who is|How much|How are|How can|What are|Can I|Can male)\b.*?\?",
        re.IGNORECASE
    )

    matches = list(question_pattern.finditer(text))

    faqs = []

    for i, match in enumerate(matches):
        question = match.group().strip()

        answer_start = match.end()

        answer_end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        answer = text[answer_start:answer_end].strip()

        faqs.append({
            "question": question,
            "answer": answer
        })

    return faqs


# Process all extracted scheme JSON files
def process_all_schemes():

    if not SOURCE_DIR.exists():
        print("Source folder not found:", SOURCE_DIR.resolve())
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    source_files = sorted(SOURCE_DIR.glob("*.json"))

    if not source_files:
        print("No JSON files found in:", SOURCE_DIR.resolve())
        return

    processed_count = 0
    failed_count = 0

    for source_file in source_files:

        try:
            # Read original JSON
            data = json.loads(
                source_file.read_text(encoding="utf-8")
            )

            if not isinstance(data, dict):
                print(f"Skipped (not a JSON object): {source_file.name}")
                failed_count += 1
                continue

            # Create a separate output object
            result = data.copy()

            # Shorten description
            result["description"] = shorten_description(
                data.get("description", "")
            )

            # Process other extracted fields
            result["benefits"] = split_sentences(
                data.get("benefits", "")
            )

            result["eligibility"] = split_sentences(
                data.get("eligibility", "")
            )

            result["exclusions"] = split_sentences(
                data.get("exclusions", "")
            )

            result["application_process"] = split_steps(
                data.get("application_process", "")
            )

            result["documents_required"] = split_documents(
                data.get("documents_required", "")
            )

            result["faqs"] = split_faqs(
                data.get("faqs", "")
            )

            # Save using the original filename
            output_file = OUTPUT_DIR / source_file.name

            output_file.write_text(
                json.dumps(result, ensure_ascii=False, indent=4),
                encoding="utf-8"
            )

            processed_count += 1

            print(
                f"Processed: {source_file.name} "
                f"| Description: {len(result['description'])} characters"
            )

        except (json.JSONDecodeError, OSError, TypeError, ValueError) as error:
            failed_count += 1
            print(f"Failed: {source_file.name} - {error}")

    print("\nProcessing completed!")
    print("Successfully processed:", processed_count)
    print("Failed files:", failed_count)
    print("Output folder:", OUTPUT_DIR.resolve())


if __name__ == "__main__":
    process_all_schemes()
