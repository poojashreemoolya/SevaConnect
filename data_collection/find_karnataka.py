
from pathlib import Path
import csv

folder = Path("data_collection/extracted")

keywords = [
    "Karnataka",
    "Government of Karnataka",
    "Govt. of Karnataka",
    "ಕರ್ನಾಟಕ"
]

results = []

for file in folder.glob("*.txt"):
    text = file.read_text(encoding="utf-8", errors="replace")

    matched = [
        word for word in keywords
        if word.casefold() in text.casefold()
    ]

    if matched:
        results.append({
            "filename": file.name,
            "matched_keywords": ", ".join(matched)
        })

output = Path("data_collection/reports/karnataka_candidates.csv")

with output.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["filename", "matched_keywords"]
    )
    writer.writeheader()
    writer.writerows(results)

print("Total TXT files:", len(list(folder.glob("*.txt"))))
print("Karnataka candidates:", len(results))
print("Report:", output)
