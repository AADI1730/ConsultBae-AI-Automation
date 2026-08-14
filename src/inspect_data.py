import pandas as pd
from pathlib import Path

DATA_DIR = Path("DATA")

files = [
    "source1_naukri_applicants.csv",
    "source2_gig_workers.csv",
    "source3_cbnexus_contacts.csv"
]

for file in files:
    path = DATA_DIR / file

    print("\n" + "=" * 70)
    print(file)
    print("=" * 70)

    df = pd.read_csv(path)

    print("\nRows:", len(df))
    print("Columns:", list(df.columns))

    print("\nFirst 5 rows:")
    print(df.head().to_string())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:", df.duplicated().sum())