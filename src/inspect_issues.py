import pandas as pd
from pathlib import Path

DATA_DIR = Path("DATA")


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


# ==========================================
# 1. NAUKRI CTC INSPECTION
# ==========================================

print("\n" + "=" * 70)
print("1. NAUKRI - CURRENT CTC INSPECTION")
print("=" * 70)

print("\nAll CTC values:")

print(
    naukri[
        ["Full Name", "Current CTC"]
    ].to_string(index=False)
)

print("\nCTC statistics:")

print(
    naukri["Current CTC"].describe()
)


# ==========================================
# 2. GIG WORKER RATE INSPECTION
# ==========================================

print("\n" + "=" * 70)
print("2. GIG WORKERS - RATE INSPECTION")
print("=" * 70)

print("\nAll rate values:")

print(
    gig[
        ["worker_name", "rate"]
    ].to_string(index=False)
)


# ==========================================
# 3. MISSING VALUES
# ==========================================

print("\n" + "=" * 70)
print("3. MISSING VALUES")
print("=" * 70)

print("\nNaukri:")
print(naukri.isnull().sum())

print("\nGig Workers:")
print(gig.isnull().sum())

print("\nCBNexus:")
print(cbnexus.isnull().sum())


# ==========================================
# 4. GIG WORKER INCOMPLETE RECORDS
# ==========================================

print("\n" + "=" * 70)
print("4. INCOMPLETE GIG WORKER RECORDS")
print("=" * 70)

missing_gig = gig[
    gig.isnull().any(axis=1)
]

print(
    missing_gig.to_string(index=False)
)


# ==========================================
# 5. POSSIBLE SAME NAMES
# ==========================================

print("\n" + "=" * 70)
print("5. DUPLICATE NAMES IN EACH SOURCE")
print("=" * 70)

print("\nNaukri duplicate names:")

print(
    naukri[
        naukri["Full Name"].duplicated(
            keep=False
        )
    ][
        ["Full Name", "Email", "Phone"]
    ].sort_values("Full Name").to_string(index=False)
)


print("\nGig duplicate names:")

print(
    gig[
        gig["worker_name"].duplicated(
            keep=False
        )
    ][
        ["worker_name", "email_id"]
    ].sort_values("worker_name").to_string(index=False)
)


print("\nCBNexus duplicate names:")

print(
    cbnexus[
        cbnexus["Name"].duplicated(
            keep=False
        )
    ][
        ["Name", "Phone Number"]
    ].sort_values("Name").to_string(index=False)
)


# ==========================================
# 6. EMAIL DUPLICATES
# ==========================================

print("\n" + "=" * 70)
print("6. DUPLICATE EMAILS")
print("=" * 70)

print("\nNaukri:")

print(
    naukri[
        naukri["Email"].duplicated(
            keep=False
        )
    ][
        ["Full Name", "Email"]
    ].to_string(index=False)
)


print("\nGig Workers:")

print(
    gig[
        gig["email_id"].duplicated(
            keep=False
        )
    ][
        ["worker_name", "email_id"]
    ].to_string(index=False)
)


# ==========================================
# 7. PHONE FORMAT INSPECTION
# ==========================================

print("\n" + "=" * 70)
print("7. PHONE NUMBER FORMAT INSPECTION")
print("=" * 70)

print("\nNaukri phone examples:")

print(
    naukri[
        ["Full Name", "Phone"]
    ].to_string(index=False)
)

print("\nCBNexus phone examples:")

print(
    cbnexus[
        ["Name", "Phone Number"]
    ].to_string(index=False)
)


# ==========================================
# 8. CITY VALUES
# ==========================================

print("\n" + "=" * 70)
print("8. CITY VALUE INSPECTION")
print("=" * 70)

print("\nNaukri cities:")

print(
    naukri["City"].value_counts()
)

print("\nGig Worker locations:")

print(
    gig["location"].value_counts()
)

print("\nCBNexus cities:")

print(
    cbnexus["City"].value_counts()
)


# ==========================================
# 9. GIG STATUS VALUES
# ==========================================

print("\n" + "=" * 70)
print("9. GIG WORKER STATUS VALUES")
print("=" * 70)

print(
    gig["status"].value_counts(dropna=False)
)


# ==========================================
# 10. CBNEXUS VERIFIED VALUES
# ==========================================

print("\n" + "=" * 70)
print("10. CBNEXUS VERIFIED VALUES")
print("=" * 70)

print(
    cbnexus["Verified"].value_counts(dropna=False)
)