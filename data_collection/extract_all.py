
import fitz
import hashlib
import csv
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

PDF_DIR = (
    BASE_DIR
    / "data_collection"
    / "downloads"
    / "gov_myscheme"
    / "text_data"
)

OUTPUT_DIR = BASE_DIR / "data_collection" / "extracted"
REPORT_DIR = BASE_DIR / "data_collection" / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def calculate_sha256(file_path):
    """Calculate SHA-256 hash of a PDF."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def extract_pdf(pdf_path, output_path):
    """Extract text from every page of a PDF."""
    page_count = 0
    extracted_text = []

    with fitz.open(pdf_path) as document:
        page_count = len(document)

        for page in document:
            text = page.get_text("text")
            extracted_text.append(text)

    full_text = "\n".join(extracted_text).strip()

    if not full_text:
        return page_count, False

    output_path.write_text(
        full_text,
        encoding="utf-8"
    )

    return page_count, True


def main():
    if not PDF_DIR.exists():
        print(f"PDF directory not found: {PDF_DIR}")
        return

    pdf_files = sorted(
        file for file in PDF_DIR.rglob("*")
        if file.is_file() and file.suffix.lower() == ".pdf"
    )

    print(f"Total PDF files found: {len(pdf_files)}")

    seen_hashes = {}
    processing_report = []
    duplicate_report = []
    failed_report = []

    for index, pdf_path in enumerate(pdf_files, start=1):

        print(
            f"[{index}/{len(pdf_files)}] "
            f"Processing: {pdf_path.name}"
        )

        relative_path = str(pdf_path.relative_to(PDF_DIR))

        try:
            file_hash = calculate_sha256(pdf_path)

            # Check for exact duplicate
            if file_hash in seen_hashes:

                original = seen_hashes[file_hash]

                row = {
                    "filename": pdf_path.name,
                    "relative_path": relative_path,
                    "sha256": file_hash,
                    "status": "duplicate",
                    "pages": "",
                    "output_txt": "",
                    "duplicate_of": original,
                    "error": ""
                }

                duplicate_report.append(row)
                processing_report.append(row)

                continue

            seen_hashes[file_hash] = relative_path

            # Unique output filename
            output_name = (
                f"{pdf_path.stem}_{file_hash[:8]}.txt"
            )

            output_path = OUTPUT_DIR / output_name

            page_count, success = extract_pdf(
                pdf_path,
                output_path
            )

            if success:
                status = "extracted"
                output_file = str(output_path)
                error = ""
            else:
                status = "no_text"
                output_file = ""
                error = "No extractable text found"

                failed_report.append({
                    "filename": pdf_path.name,
                    "relative_path": relative_path,
                    "error": error
                })

            processing_report.append({
                "filename": pdf_path.name,
                "relative_path": relative_path,
                "sha256": file_hash,
                "status": status,
                "pages": page_count,
                "output_txt": output_file,
                "duplicate_of": "",
                "error": error
            })

        except Exception as e:

            error_message = str(e)

            row = {
                "filename": pdf_path.name,
                "relative_path": relative_path,
                "sha256": "",
                "status": "failed",
                "pages": "",
                "output_txt": "",
                "duplicate_of": "",
                "error": error_message
            }

            processing_report.append(row)

            failed_report.append({
                "filename": pdf_path.name,
                "relative_path": relative_path,
                "error": error_message
            })

    # Save CSV reports
    def save_csv(filename, rows, columns):
        with open(
            REPORT_DIR / filename,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=columns
            )

            writer.writeheader()
            writer.writerows(rows)

    save_csv(
        "processing_report.csv",
        processing_report,
        [
            "filename",
            "relative_path",
            "sha256",
            "status",
            "pages",
            "output_txt",
            "duplicate_of",
            "error"
        ]
    )

    save_csv(
        "duplicates.csv",
        duplicate_report,
        [
            "filename",
            "relative_path",
            "sha256",
            "status",
            "pages",
            "output_txt",
            "duplicate_of",
            "error"
        ]
    )

    save_csv(
        "failed_extractions.csv",
        failed_report,
        [
            "filename",
            "relative_path",
            "error"
        ]
    )

    # Final summary
    extracted = sum(
        1 for row in processing_report
        if row["status"] == "extracted"
    )

    duplicates = len(duplicate_report)
    failed = len(failed_report)

    print("\n========== PROCESSING COMPLETE ==========")
    print(f"Total PDFs       : {len(pdf_files)}")
    print(f"Successfully     : {extracted}")
    print(f"Duplicates       : {duplicates}")
    print(f"Failed / No text : {failed}")
    print(f"Reports saved in : {REPORT_DIR}")
    print("=========================================")


if __name__ == "__main__":
    main()
