
from pathlib import Path
import pymupdf

# PDF location
pdf_path = Path(
    r"data_collection/downloads/gov_myscheme/text_data/25-ciss.pdf"
)

# Output location
output_dir = Path("data_collection/extracted")
output_dir.mkdir(parents=True, exist_ok=True)

# Extract text
with pymupdf.open(pdf_path) as pdf:
    page_count = len(pdf)
    extracted_text = "\n".join(
        page.get_text() for page in pdf
    )
# Save text
output_path = output_dir / "25-ciss.txt"
output_path.write_text(extracted_text, encoding="utf-8")

print("Extraction completed!")
print("Pages:", page_count)
print("Saved to:", output_path)
