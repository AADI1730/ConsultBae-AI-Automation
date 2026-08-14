import pandas as pd
import sqlite3
from pathlib import Path
import re

DATA_DIR = Path("DATA")
DB_DIR = Path("database")

DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "consultbae.db"


# ==========================================
# NORMALIZATION FUNCTIONS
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

    digits = re.sub(r"\D", "", str(value))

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
        "delhi": "Delhi"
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
# LOAD CSV FILES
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


# Remove blank Gig row
gig = gig.dropna(how="all")


# Remove accidental CBNexus header row
cbnexus = cbnexus[
    cbnexus["Name"]
    .astype(str)
    .str.strip()
    .str.lower()
    != "name"
]


# ==========================================
# NORMALIZE MATCHING FIELDS
# ==========================================

naukri["match_name"] = naukri["Full Name"].apply(clean_name)
naukri["match_email"] = naukri["Email"].apply(clean_email)
naukri["match_phone"] = naukri["Phone"].apply(clean_phone)

gig["match_name"] = gig["worker_name"].apply(clean_name)
gig["match_email"] = gig["email_id"].apply(clean_email)

cbnexus["match_name"] = cbnexus["Name"].apply(clean_name)
cbnexus["match_phone"] = cbnexus["Phone Number"].apply(clean_phone)


# ==========================================
# CREATE PEOPLE RECORDS
# ==========================================

people = []


def find_person(email="", phone="", name=""):

    # First priority: email
    if email:
        for person in people:
            if person["email"] == email:
                return person

    # Second priority: phone
    if phone:
        for person in people:
            if person["phone"] == phone:
                return person

    # Third priority:
    # name + supporting information
    if name:
        for person in people:

            if person["name"] == name:

                if email and person["email"] == email:
                    return person

                if phone and person["phone"] == phone:
                    return person

    return None


def create_person(name, email="", phone="", city=""):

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
# ADD NAUKRI DATA
# ==========================================

for _, row in naukri.iterrows():

    person = find_person(
        email=row["match_email"],
        phone=row["match_phone"],
        name=row["match_name"]
    )

    if person is None:

        person = create_person(
            name=row["match_name"],
            email=row["match_email"],
            phone=row["match_phone"],
            city=clean_city(row["City"])
        )

    person["experience_years"] = row["Experience (Years)"]

    person["current_ctc"] = row["Current CTC"]

    person["skills"].update(
        clean_skills(row["Skills"])
    )

    person["sources"].add("naukri")


# ==========================================
# ADD GIG WORKER DATA
# ==========================================

for _, row in gig.iterrows():

    person = find_person(
        email=row["match_email"],
        name=row["match_name"]
    )

    if person is None:

        person = create_person(
            name=row["match_name"],
            email=row["match_email"],
            city=clean_city(row["location"])
        )

    person["gig_rate"] = row["rate"]

    person["gig_status"] = (
        str(row["status"]).strip().title()
        if not pd.isna(row["status"])
        else None
    )

    person["skills"].update(
        clean_skills(row["skill_tags"])
    )

    person["sources"].add("gig_workers")


# ==========================================
# ADD CBNEXUS DATA
# ==========================================

for _, row in cbnexus.iterrows():

    person = find_person(
        phone=row["match_phone"],
        name=row["match_name"]
    )

    if person is None:

        person = create_person(
            name=row["match_name"],
            phone=row["match_phone"],
            city=clean_city(row["City"])
        )

    verified = str(row["Verified"]).strip().lower()

    if verified in ["y", "yes"]:
        person["verified"] = True

    elif verified in ["n", "no"]:
        person["verified"] = False

    person["projects_completed"] = row["Projects Completed"]

    person["sources"].add("cbnexus")


# ==========================================
# CONVERT SETS TO STRINGS
# ==========================================

for person in people:

    person["skills"] = ", ".join(
        sorted(person["skills"])
    )

    person["sources"] = ", ".join(
        sorted(person["sources"])
    )


# ==========================================
# CREATE SQLITE DATABASE
# ==========================================

connection = sqlite3.connect(DB_PATH)

cursor = connection.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS people (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,

    email TEXT,

    phone TEXT,

    city TEXT,

    experience_years REAL,

    current_ctc REAL,

    skills TEXT,

    gig_rate TEXT,

    gig_status TEXT,

    verified INTEGER,

    projects_completed INTEGER,

    sources TEXT
)
""")


# ==========================================
# INSERT PEOPLE
# ==========================================

for person in people:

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
        person["skills"],
        person["gig_rate"],
        person["gig_status"],
        person["verified"],
        person["projects_completed"],
        person["sources"]
    ))


connection.commit()


# ==========================================
# VERIFY DATABASE
# ==========================================

cursor.execute(
    "SELECT COUNT(*) FROM people"
)

count = cursor.fetchone()[0]


print("\n" + "=" * 70)
print("DATABASE CREATED")
print("=" * 70)

print("\nDatabase:", DB_PATH)

print("Total unique people:", count)


print("\nFirst 10 people:")

cursor.execute("""
SELECT id, name, email, phone, city, sources
FROM people
LIMIT 10
""")

for row in cursor.fetchall():
    print(row)


connection.close()