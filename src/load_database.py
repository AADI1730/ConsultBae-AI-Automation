import pandas as pd
import sqlite3
from pathlib import Path
import re


# ==========================================
# PATHS
# ==========================================

DATA_DIR = Path("DATA")
DB_PATH = Path("database/consultbae.db")


# ==========================================
# CLEANING FUNCTIONS
# ==========================================

def clean_name(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()
    value = re.sub(r"\s+", " ", value)

    return value.title()


def clean_email(value):
    if pd.isna(value):
        return ""

    return str(value).strip().lower()


def clean_phone(value):
    if pd.isna(value):
        return ""

    digits = re.sub(r"\D", "", str(value))

    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]

    return digits


def clean_city(value):
    if pd.isna(value):
        return ""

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
        return []

    return [
        skill.strip().lower()
        for skill in str(value).split(",")
        if skill.strip()
    ]


# ==========================================
# LOAD RAW DATA
# ==========================================

print("\n" + "=" * 70)
print("LOADING CLEANED DATA INTO DATABASE")
print("=" * 70)


naukri = pd.read_csv(
    DATA_DIR / "source1_naukri_applicants.csv"
)

gig = pd.read_csv(
    DATA_DIR / "source2_gig_workers.csv"
)

cbnexus = pd.read_csv(
    DATA_DIR / "source3_cbnexus_contacts.csv"
)


# ==========================================
# REMOVE INVALID RECORDS
# ==========================================

# Blank Gig row
gig = gig.dropna(how="all")


# Malformed shifted Gig row
gig = gig[
    ~(
        gig["worker_name"]
        .astype(str)
        .str.strip()
        .str.upper()
        .eq("ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG")
    )
]


# Accidental CBNexus header row
cbnexus = cbnexus[
    cbnexus["Name"]
    .astype(str)
    .str.strip()
    .str.lower()
    != "name"
]


# ==========================================
# PEOPLE COLLECTION
# ==========================================

people = []


def find_person(email="", phone="", name=""):

    # Strongest match: email
    if email:
        for person in people:
            if person["email"] == email:
                return person

    # Second strongest: phone
    if phone:
        for person in people:
            if person["phone"] == phone:
                return person

    # Name only is NOT enough.
    # Only return a name match when supporting
    # information also agrees.

    if name:
        for person in people:

            if person["name"] != name:
                continue

            if email and person["email"] == email:
                return person

            if phone and person["phone"] == phone:
                return person

    return None


def create_person(name="", email="", phone="", city=""):

    person = {
        "name": name,
        "email": email,
        "phone": phone,
        "city": city,
        "experience_years": None,
        "current_ctc": None,
        "skills": set(),
        "gig_rate": None,
        "gig_status": None,
        "verified": None,
        "projects_completed": None,
        "sources": set()
    }

    people.append(person)

    return person


# ==========================================
# NAUKRI
# ==========================================

print("\nProcessing Naukri records...")

for _, row in naukri.iterrows():

    name = clean_name(row["Full Name"])
    email = clean_email(row["Email"])
    phone = clean_phone(row["Phone"])
    city = clean_city(row["City"])

    person = find_person(
        email=email,
        phone=phone,
        name=name
    )

    if person is None:

        person = create_person(
            name=name,
            email=email,
            phone=phone,
            city=city
        )

    person["experience_years"] = row["Experience (Years)"]

    person["current_ctc"] = row["Current CTC"]

    person["skills"].update(
        clean_skills(row["Skills"])
    )

    person["sources"].add("naukri")


# ==========================================
# GIG WORKERS
# ==========================================

print("Processing Gig Worker records...")

for _, row in gig.iterrows():

    name = clean_name(row["worker_name"])
    email = clean_email(row["email_id"])

    person = find_person(
        email=email,
        name=name
    )

    if person is None:

        person = create_person(
            name=name,
            email=email,
            city=clean_city(row["location"])
        )

    person["gig_rate"] = row["rate"]

    if not pd.isna(row["status"]):
        person["gig_status"] = (
            str(row["status"])
            .strip()
            .lower()
            .title()
        )

    person["skills"].update(
        clean_skills(row["skill_tags"])
    )

    person["sources"].add("gig_workers")


# ==========================================
# CBNEXUS
# ==========================================

print("Processing CBNexus records...")

for _, row in cbnexus.iterrows():

    name = clean_name(row["Name"])
    phone = clean_phone(row["Phone Number"])

    person = find_person(
        phone=phone,
        name=name
    )

    if person is None:

        person = create_person(
            name=name,
            phone=phone,
            city=clean_city(row["City"])
        )

    verified = str(row["Verified"]).strip().lower()

    if verified in ["y", "yes"]:
        person["verified"] = 1

    elif verified in ["n", "no"]:
        person["verified"] = 0

    person["projects_completed"] = row["Projects Completed"]

    person["sources"].add("cbnexus")


# ==========================================
# INSERT INTO SQLITE
# ==========================================

connection = sqlite3.connect(DB_PATH)

cursor = connection.cursor()


for person in people:

    skills = ", ".join(
        sorted(person["skills"])
    )

    sources = ", ".join(
        sorted(person["sources"])
    )

    cursor.execute("""
        INSERT INTO people (
            name,
            email,
            phone,
            city,
            experience_years,
            current_ctc,
            skills,
            gig_rate,
            gig_status,
            verified,
            projects_completed,
            sources
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (

        person["name"],
        person["email"],
        person["phone"],
        person["city"],
        person["experience_years"],
        person["current_ctc"],
        skills,
        person["gig_rate"],
        person["gig_status"],
        person["verified"],
        person["projects_completed"],
        sources
    ))


connection.commit()


# ==========================================
# RESULT
# ==========================================

cursor.execute(
    "SELECT COUNT(*) FROM people"
)

total = cursor.fetchone()[0]

print("\n" + "=" * 70)
print("DATA LOAD COMPLETE")
print("=" * 70)

print("\nTotal unique people inserted:", total)

connection.close()