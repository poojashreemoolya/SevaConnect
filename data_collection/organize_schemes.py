
from pathlib import Path
import csv
import shutil

SOURCE = Path("data_collection/extracted")
REPORTS = Path("data_collection/reports")

FOLDERS = {
    "Karnataka State candidates": Path("data_collection/karnataka_state"),
    "Central / nationwide review": Path("data_collection/central_review"),
    "Other states": Path("data_collection/other_states"),
}

# Files explicitly identified as Karnataka schemes
karnataka_files = [
    "airavata copy_2e47841a.txt",
    "bys_fd25cb38.txt",
    "dlbe copy_a5423ab5.txt",
    "gks_0a34cd23.txt",
    "idcm_2dc82ca5.txt",
    "iftsm_732f4101.txt",
    "iscwr_8cd13d26.txt",
    "kapy(1)_91b07267.txt",
    "karpy_4edba104.txt",
    "madilu_48bbcbe3.txt",
    "nsy_3e5e7864.txt",
    "pdos copy_617e0d9f.txt",
    "prerana copy_c043b773.txt",
    "samruddhischeme_d7bb18cc.txt",
    "ses_90b853d7.txt",
    "slg_2e0f2f7d.txt",
    "sss(1)_c2f04b51.txt",
    "subsidy-scheme-for-taxi_f768afea.txt",
    "thayi-bhagya_4370c2c0.txt",
    "unnati_1a2b141b.txt",
    "us_e623dfc2.txt",
    "vfas_629a2379.txt",
]

# These need review for central applicability
central_files = [
    "dsctaecc copy_0c301047.txt",
    "dsctar copy_517d1a79.txt",
    "dsctawa copy_f3653f41.txt",
    "isac_f3cb05c5.txt",
    "ivri-is_313753d0.txt",
    "nsap-ignoaps_ee6eaa29.txt",
    "sbm-u_259ab48b.txt",
]

# Schemes identified as belonging to other states
other_files = [
    "bysy_eadc44c8.txt",
    "cmfm_55ba50b7.txt",
    "gssy_55a4cdd5.txt",
    "kssy_3ac5374b.txt",
]

groups = {
    "Karnataka State candidates": karnataka_files,
    "Central / nationwide review": central_files,
    "Other states": other_files,
}

REPORTS.mkdir(parents=True, exist_ok=True)

report_rows = []

for category, filenames in groups.items():
    destination = FOLDERS[category]
    destination.mkdir(parents=True, exist_ok=True)

    for filename in filenames:
        source_file = SOURCE / filename
        target_file = destination / filename

        if not source_file.exists():
            status = "SOURCE FILE MISSING"
        elif target_file.exists():
            status = "ALREADY EXISTS - SKIPPED"
        else:
            shutil.copy2(source_file, target_file)
            status = "COPIED"

        report_rows.append({
            "filename": filename,
            "category": category,
            "status": status
        })

report_path = REPORTS / "scheme_classification_report.csv"

with report_path.open(
    "w", newline="", encoding="utf-8-sig"
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["filename", "category", "status"]
    )
    writer.writeheader()
    writer.writerows(report_rows)

print("\n========== ORGANIZATION COMPLETE ==========")

for category, filenames in groups.items():
    print(f"{category}: {len(filenames)} listed")

print("Report:", report_path.resolve())
print("Original extracted files were not modified.")
