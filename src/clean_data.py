import pandas as pd
from pathlib import Path
import re

DATA_DIR = Path("DATA")


# ==========================================
# CLEANING FUNCTIONS
# ==========================================

def clean_name(value):
    if pd.isna(value):
        return None

    value = str(value).strip()
    value = re.sub(r"\s+", " ", value)

    return value.title()


def clean_email(value):
    if pd.isna(value):
        return None

    return str(value).strip().lower()


def clean_phone(value):
    if pd.isna(value):
        return None

    # Keep only numbers
    digits = re.sub(r"\D", "", str(value))

    # Convert +91XXXXXXXXXX / 91XXXXXXXXXX
    # into 10-digit Indian number
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]

    return digits


def clean_city(value):
    if pd.isna(value):
        return None

    city = str(value).strip().lower()

    city_map = {
        "bangalore": "Bengaluru",
        "bengaluru": "Bengaluru",
        "gurgaon": "Gurgaon",
        "gurugram": "Gurgaon",
        "pune": "Pune",
        "noida": "Noida",
        "new delhi": "New Delhi",
        "delhi": "Delhi",
        "delhi ncr": "Delhi NCR"
    }

    return city_map.get(city, city.title())


def clean_skills(value):
    if pd.isna(value):
        return None

    skills = str(value).lower()

    skills = [
        skill.strip()
        for skill in skills.split(",")
        if skill.strip()
    ]

    return ", ".join(skills)


# ==========================================
# SOURCE 1 — NAUKRI APPLICANTS
# ==========================================

naukri = pd.read_csv(
    DATA_DIR / "source1_naukri_applicants.csv"
)

naukri["Full Name"] = naukri["Full Name"].apply(clean_name)
naukri["Email"] = naukri["Email"].apply(clean_email)
naukri["Phone"] = naukri["Phone"].apply(clean_phone)
naukri["City"] = naukri["City"].apply(clean_city)
naukri["Skills"] = naukri["Skills"].apply(clean_skills)

# Handle different date formats
naukri["Applied Date"] = pd.to_datetime(
    naukri["Applied Date"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)


# ==========================================
# SOURCE 2 — GIG WORKERS
# ==========================================

gig = pd.read_csv(
    DATA_DIR / "source2_gig_workers.csv"
)

# Remove completely empty rows
gig = gig.dropna(how="all")


# Remove malformed shifted row
# This row has an email inside worker_name,
# the worker name inside rate, and other values shifted.
gig = gig[
    ~(
        gig["worker_name"]
        .astype(str)
        .str.strip()
        .str.upper()
        .eq("ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG")
    )
]


gig["worker_name"] = gig["worker_name"].apply(clean_name)
gig["email_id"] = gig["email_id"].apply(clean_email)
gig["location"] = gig["location"].apply(clean_city)

gig["status"] = (
    gig["status"]
    .astype(str)
    .str.strip()
    .str.lower()
    .str.title()
)

gig["skill_tags"] = gig["skill_tags"].apply(clean_skills)


# ==========================================
# SOURCE 3 — CBNEXUS
# ==========================================

cbnexus = pd.read_csv(
    DATA_DIR / "source3_cbnexus_contacts.csv"
)

# Remove accidental header row
cbnexus = cbnexus[
    cbnexus["Name"]
    .astype(str)
    .str.strip()
    .str.lower()
    != "name"
]

cbnexus["Name"] = cbnexus["Name"].apply(clean_name)
cbnexus["Phone Number"] = cbnexus["Phone Number"].apply(clean_phone)
cbnexus["City"] = cbnexus["City"].apply(clean_city)

cbnexus["Verified"] = (
    cbnexus["Verified"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map({
        "y": True,
        "yes": True,
        "n": False,
        "no": False
    })
)


# ==========================================
# RESULTS
# ==========================================

print("\n" + "=" * 70)
print("CLEANING RESULTS")
print("=" * 70)

print("\nNaukri cleaned rows:", len(naukri))
print("Gig workers cleaned rows:", len(gig))
print("CBNexus cleaned rows:", len(cbnexus))


print("\n" + "=" * 70)
print("NAUKRI SAMPLE")
print("=" * 70)

print(
    naukri.head().to_string(index=False)
)


print("\n" + "=" * 70)
print("GIG WORKERS SAMPLE")
print("=" * 70)

print(
    gig.head().to_string(index=False)
)


print("\n" + "=" * 70)
print("CBNEXUS SAMPLE")
print("=" * 70)

print(
    cbnexus.head().to_string(index=False)
)


print("\n" + "=" * 70)
print("DATE CHECK")
print("=" * 70)

print(
    naukri[
        ["Full Name", "Applied Date"]
    ].head(10).to_string(index=False)
)