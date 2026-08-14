import pandas as pd
from pathlib import Path
import re

DATA_DIR = Path("DATA")


# ==========================================
# NORMALIZATION FUNCTIONS
# ==========================================

def normalize_name(value):
    if pd.isna(value):
        return ""

    value = str(value).strip().lower()
    value = re.sub(r"\s+", " ", value)

    return value


def normalize_email(value):
    if pd.isna(value):
        return ""

    return str(value).strip().lower()


def normalize_phone(value):
    if pd.isna(value):
        return ""

    digits = re.sub(r"\D", "", str(value))

    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]

    return digits


# ==========================================
# LOAD DATA
# ==========================================

naukri = pd.read_csv(
    DATA_DIR / "source1_naukri_applicants.csv"
)

gig = pd.read_csv(
    DATA_DIR / "source2_gig_workers.csv"
)

cbnexus = pd.read_csv(
    DATA_DIR / "source3_cbnexus_contacts.csv"
)


# Remove blank rows from Gig Workers
gig = gig.dropna(how="all")

# Remove accidental header row from CBNexus
cbnexus = cbnexus[
    cbnexus["Name"]
    .astype(str)
    .str.strip()
    .str.lower()
    != "name"
]


# ==========================================
# CREATE NORMALIZED MATCHING COLUMNS
# ==========================================

naukri["match_name"] = naukri["Full Name"].apply(normalize_name)
naukri["match_email"] = naukri["Email"].apply(normalize_email)
naukri["match_phone"] = naukri["Phone"].apply(normalize_phone)

gig["match_name"] = gig["worker_name"].apply(normalize_name)
gig["match_email"] = gig["email_id"].apply(normalize_email)

cbnexus["match_name"] = cbnexus["Name"].apply(normalize_name)
cbnexus["match_phone"] = cbnexus["Phone Number"].apply(normalize_phone)


# ==========================================
# MATCH NAUKRI ↔ GIG WORKERS
# ==========================================

print("\n" + "=" * 70)
print("NAUKRI ↔ GIG WORKERS MATCHES")
print("=" * 70)

ng_matches = 0

for _, n in naukri.iterrows():

    matches = gig[
        gig["match_email"] == n["match_email"]
    ]

    if len(matches) > 0:

        for _, g in matches.iterrows():

            print(
                f"{n['Full Name']}  <->  {g['worker_name']} "
                f"| EMAIL MATCH"
            )

            ng_matches += 1


print("\nTotal Naukri-Gig email matches:", ng_matches)


# ==========================================
# MATCH NAUKRI ↔ CBNEXUS
# ==========================================

print("\n" + "=" * 70)
print("NAUKRI ↔ CBNEXUS MATCHES")
print("=" * 70)

nc_matches = 0

for _, n in naukri.iterrows():

    matches = cbnexus[
        cbnexus["match_phone"] == n["match_phone"]
    ]

    if len(matches) > 0:

        for _, c in matches.iterrows():

            print(
                f"{n['Full Name']}  <->  {c['Name']} "
                f"| PHONE MATCH"
            )

            nc_matches += 1


print("\nTotal Naukri-CBNexus phone matches:", nc_matches)


# ==========================================
# NAME MATCHES FOR REVIEW
# ==========================================

print("\n" + "=" * 70)
print("NAME MATCHES — REVIEW")
print("=" * 70)

name_matches = 0

for _, n in naukri.iterrows():

    matches = cbnexus[
        cbnexus["match_name"] == n["match_name"]
    ]

    if len(matches) > 0:

        for _, c in matches.iterrows():

            phone_same = (
                n["match_phone"] == c["match_phone"]
                and n["match_phone"] != ""
            )

            print(
                f"{n['Full Name']}  <->  {c['Name']} "
                f"| PHONE SAME: {phone_same}"
            )

            name_matches += 1


print("\nTotal name matches:", name_matches)