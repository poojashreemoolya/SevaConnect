from pathlib import Path
import json

folder = Path("data_collection/karnataka_batch_reviewed")

def update(filename, changes, note):
    path = folder / filename
    data = json.loads(path.read_text(encoding="utf-8"))

    data.update(changes)
    data["verification_status"] = "pending_official_verification"
    data["manual_review_note"] = note

    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print("UPDATED:", data["scheme_name"])

# Prabhuddha Overseas Scholarship
update(
    "pdos copy_617e0d9f.json",
    {
        "eligibility": [
            "Applicant must be a permanent resident of Karnataka.",
            "Applicant must belong to the SC or ST community.",
            "Maximum age is 21 years for undergraduate courses.",
            "Maximum age is 35 years for postgraduate and doctoral courses.",
            "Undergraduate applicants must have at least 80% marks or equivalent in PUC/Class 12.",
            "Postgraduate and doctoral applicants must have at least 55% marks or equivalent in their qualifying degree examinations.",
            "Applicants must have a valid passport.",
            "Applicants must have cleared the required GRE, GMAT, TOEFL or IELTS examination with the minimum applicable score.",
            "Applicants must have secured admission to a full-time degree programme at an overseas university or college."
        ],
        "documents_required": [
            "Aadhaar card",
            "Caste certificate",
            "Latest income certificate, including income details of both parents",
            "Income tax returns for the last two years",
            "Degree or master's degree convocation certificate",
            "Degree or master's degree marks cards for all semesters",
            "Offer letter from the overseas university",
            "Copy of passport",
            "Tuition fee and maintenance fee details provided by the university"
        ],
        "benefits": [
            "Financial assistance for eligible SC/ST students pursuing undergraduate, postgraduate or doctoral programmes overseas.",
            "The source states that students with family income below Rs. 8 lakh receive 100% scholarship.",
            "The source states that students with family income between Rs. 8 lakh and Rs. 15 lakh receive 50% scholarship.",
            "The source states that students with family income above Rs. 15 lakh receive 33% scholarship.",
            "The source mentions a reservation of 33% for women.",
            "The source mentions a reservation of 5% for physically handicapped candidates.",
            "The source mentions approximately 250 undergraduate and 150 postgraduate and doctoral students."
        ],
        "sources_and_references": "Application Link; Guidelines PDF",
        "manual_review_note": (
            "Eligibility and document details were corrected using the original TXT. "
            "The source's exclusions are retained but are not independently verified. "
            "Scholarship rates, quotas, age limits and application link require current official verification."
        )
    },
    "Corrected using the original extracted source. Pending current official verification."
)

# Vidyasiri Food and Accommodation Scholarship
update(
    "vfas_629a2379.json",
    {
        "eligibility": [
            "Applicant must be an Indian citizen and permanent resident of Karnataka.",
            "Applicant must belong to a backward class listed by the Government of India or Karnataka State Government.",
            "Applicant must be pursuing a post-matric course in a government, local, aided or recognized private institution affiliated with a statutory university in Karnataka.",
            "Applicant must not have secured admission to a departmental or government-funded student hostel.",
            "Family income must be within the applicable category-wise limit. The original source does not specify the actual income limits.",
            "Fresh Category-1 students must have secured at least 40% marks in the previous year's annual examination.",
            "Fresh Category-2A, 3A and 3B students must have secured at least 50% marks in the previous year's annual examination.",
            "Renewal Category-1 students must have secured at least 50% marks.",
            "Renewal Category-2A, 3A and 3B students must have secured at least 60% marks.",
            "The source specifies a minimum attendance requirement of 75%.",
            "Only two male members from the same family are eligible; the source states that this restriction does not apply to girls."
        ],
        "documents_required": [
            "Aadhaar card",
            "Bank account details, including account number and IFSC code",
            "Caste certificate",
            "Income certificate",
            "Previous year's marks card",
            "Medical certificate, if applicable"
        ],
        "exclusions": [
            "Students attending an equivalent course more than once are not eligible.",
            "Students practicing medicine during postgraduate medical courses are not eligible.",
            "Students who have changed courses more than once are not eligible."
        ],
        "manual_review_note": (
            "Eligibility and document details were corrected using the original TXT. "
            "The source mentions category-wise income limits but does not provide their values. "
            "Stipend, marks, attendance and category rules require current official verification."
        )
    },
    "Corrected using the original extracted source. Income limits are unspecified in that source; pending current official verification."
)

print("\nTwo scholarship records updated.")
print("Other reviewed JSON files were not changed.")
