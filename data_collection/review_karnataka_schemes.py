from pathlib import Path
import json
import shutil

source = Path("data_collection/karnataka_batch_v6")
output = Path("data_collection/karnataka_batch_reviewed")

output.mkdir(parents=True, exist_ok=True)

# Preserve all 22 V6 files in the review folder.
for file in source.glob("*.json"):
    shutil.copy2(file, output / file.name)

def update_file(filename, updates, note):
    path = output / filename
    data = json.loads(path.read_text(encoding="utf-8"))

    data.update(updates)
    data["verification_status"] = "pending_official_verification"
    data["manual_review_note"] = note

    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print("CORRECTED:", filename)

# 1. Devadasi Children's Marriage
update_file(
    "idcm_2dc82ca5.json",
    {
        "description": (
            "The Social Welfare Department, Government of Karnataka, "
            "provides an incentive to eligible married couples who are "
            "children of Devadasis."
        ),
        "benefits": [
            "The scheme provides an incentive to eligible married couples.",
            "For couples married on or after 01-04-2018, the source states a revised incentive of Rs. 3 lakh for men and Rs. 5 lakh for women."
        ],
        "eligibility": [
            "The applicant should be a resident of Karnataka.",
            "The applicant should belong to the Scheduled Caste community.",
            "Both the bride and groom should belong to the Scheduled Caste community.",
            "The family income should be below Rs. 5,00,000 per annum.",
            "The application should be submitted within 18 months of marriage.",
            "The source describes the scheme as applicable to children of Devadasis."
        ],
        "exclusions": [],
        "application_process": [
            {
                "step_number": 1,
                "title": "",
                "description": "Visit the official website."
            },
            {
                "step_number": 2,
                "title": "",
                "description": "Register using the Aadhaar card and provide the required information."
            },
            {
                "step_number": 3,
                "title": "",
                "description": "Upload all relevant documents."
            },
            {
                "step_number": 4,
                "title": "",
                "description": "After registration, an SMS will be sent to the couple. They can print the acknowledgement form as proof of application."
            },
            {
                "step_number": 5,
                "title": "",
                "description": "The Social Welfare Department will conduct spot verification of the information provided."
            },
            {
                "step_number": 6,
                "title": "",
                "description": "After successful verification, the incentive will be credited to the joint account of the couple."
            }
        ],
        "documents_required": [
            "Aadhaar card",
            "RD number of caste certificate",
            "RD number of income certificate",
            "Copy of bank passbook",
            "Marriage registration certificate",
            "Marriage photograph",
            "Mobile number",
            "Devadasi registration certificate"
        ],
        "faqs": [
            {
                "question": "Who is eligible to get benefits under this scheme?",
                "answer": "People belonging to the Scheduled Caste community of Karnataka who have married a Devadasi's child are eligible, according to the source."
            },
            {
                "question": "What are the benefits?",
                "answer": "The Social Welfare Department provides an incentive to eligible married couples who are children of Devadasis."
            },
            {
                "question": "What is the revised incentive amount?",
                "answer": "For couples married on or after 01-04-2018, the source states Rs. 3 lakh for men and Rs. 5 lakh for women."
            },
            {
                "question": "Is the benefit limited to the Scheduled Caste community?",
                "answer": "Yes, the source states that the benefit is limited to the Scheduled Caste community."
            },
            {
                "question": "Is the scheme only for followers of Hindu religion?",
                "answer": "The source states that the scheme is only for followers of the Hindu religion."
            },
            {
                "question": "Is there an annual family income limit?",
                "answer": "The annual family income should be below Rs. 5,00,000."
            },
            {
                "question": "How can applicants apply?",
                "answer": "The source states that applications can be submitted online."
            },
            {
                "question": "Which documents are required?",
                "answer": "Aadhaar, RD number of caste certificate, RD number of income certificate, bank passbook, marriage registration certificate, marriage photograph and Devadasi registration certificate."
            },
            {
                "question": "Which document can be used as permanent residence proof?",
                "answer": "The source states that Aadhaar can be used as address proof."
            }
        ],
        "sources_and_references": "Devadasi Children Marriage Applicant Manual"
    },
    "Sections recovered from the original TXT file. Eligibility and benefit details require current official verification."
)

# 2. Taxi / Goods Vehicle / Passenger Autorickshaw Subsidy
update_file(
    "subsidy-scheme-for-taxi_f768afea.json",
    {
        "benefits": [
            "A subsidy of 33% of the vehicle value, up to a maximum of Rs. 2,50,000, is provided to eligible beneficiaries for purchasing an auto rickshaw, taxi or goods vehicle.",
            "Women are given priority under the scheme.",
            "The source states that the vehicle must display the wording 'Subsidized by KMDC'.",
            "The vehicle purchased under the scheme should not be sold during the loan tenure."
        ],
        "eligibility": [
            "The applicant must belong to a State Religious Minority Community.",
            "The applicant must be a permanent resident of Karnataka.",
            "The applicant must be between 18 and 55 years of age.",
            "Family income from all sources must be within Rs. 4.50 lakh per annum.",
            "No member of the applicant's family should be an employee of the State or Central Government or a Government Public Sector Unit.",
            "The applicant must possess a relevant driving licence issued by the Regional Transport Authority.",
            "The applicant or their family members should not have availed a vehicle loan under any State Government scheme.",
            "The applicant must not be a loan defaulter with KMDC."
        ],
        "exclusions": [
            "Applicants are excluded if a member of their family is an employee of the State Government, Central Government or a Government Public Sector Unit.",
            "Applicants are excluded if they or their family members have already availed a vehicle loan under a State Government scheme."
        ],
        "application_process": [
            {
                "step_number": 1,
                "title": "",
                "description": "Visit the official website and fill out the application form."
            },
            {
                "step_number": 2,
                "title": "",
                "description": "Print the application form."
            },
            {
                "step_number": 3,
                "title": "",
                "description": "Submit the application form along with the relevant documents to the Selection Panel of the concerned district."
            },
            {
                "step_number": 4,
                "title": "",
                "description": "After approval by the Selection Panel, the subsidy will be transferred to the beneficiary's bank account."
            }
        ],
        "documents_required": [
            "Online application",
            "Two latest passport-size photographs of the beneficiary",
            "Caste and income certificate",
            "Aadhaar card copy",
            "Driving licence copy",
            "Affidavit confirming non-availment of a vehicle loan under a State Government scheme",
            "Affidavit confirming that the vehicle will not be transferred during the loan period",
            "Copy of bank passbook",
            "Copy of vehicle quotation",
            "Self-declaration form"
        ],
        "faqs": [
            {
                "question": "Who are the beneficiaries?",
                "answer": "People belonging to the State Religious Minority Community."
            },
            {
                "question": "What amount is given as a subsidy?",
                "answer": "A subsidy of 33% of the vehicle value, up to a maximum of Rs. 2,50,000."
            },
            {
                "question": "What type of vehicle can be purchased?",
                "answer": "Passenger auto rickshaw, taxi or goods vehicle."
            },
            {
                "question": "Is there a provision of loan associated with this scheme?",
                "answer": "The source answers no. However, its description also refers to bank-sanctioned loans. This point needs official verification."
            },
            {
                "question": "Will women be given priority?",
                "answer": "Yes."
            },
            {
                "question": "Who should apply?",
                "answer": "Residents of Karnataka belonging to the State Religious Minority Community, subject to the eligibility conditions."
            },
            {
                "question": "What is the minimum and maximum age?",
                "answer": "The age limit is between 18 and 55 years."
            }
        ],
        "sources_and_references": "Guidelines"
    },
    "Sections recovered from the original TXT file. The source contains a possible inconsistency about bank loans that requires official verification."
)

print("\nReview folder created:", output)
print("Files copied:", len(list(output.glob("*.json"))))
print("Two records manually corrected.")
print("Original V6 files and TXT files were not modified.")
