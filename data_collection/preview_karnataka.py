
from pathlib import Path
import csv
import re

base = Path("data_collection/extracted")
report = Path("data_collection/reports/karnataka_candidates.csv")

with report.open(encoding="utf-8-sig") as f:
    candidates = list(csv.DictReader(f))

for item in candidates:
    path = base / item["filename"]

    if not path.exists():
        continue

    text = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"\s+", " ", text).strip()

    print("\n" + "=" * 75)
    print("FILE:", item["filename"])
    print("PREVIEW:", text[:650])
