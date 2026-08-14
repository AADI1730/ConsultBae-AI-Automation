import sqlite3

DB_PATH = "database/consultbae.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()


print("\n" + "=" * 70)
print("DATABASE VERIFICATION")
print("=" * 70)


# 1. Total people
cursor.execute("SELECT COUNT(*) FROM people")

total_people = cursor.fetchone()[0]

print("\nTotal unique people:", total_people)


# 2. People from multiple sources
print("\n" + "=" * 70)
print("PEOPLE FROM MULTIPLE SOURCES")
print("=" * 70)

cursor.execute("""
SELECT name, email, phone, sources
FROM people
WHERE sources LIKE '%,%'
ORDER BY name
""")

rows = cursor.fetchall()

for row in rows:
    print(row)

print("\nPeople from multiple sources:", len(rows))


# 3. Duplicate emails
print("\n" + "=" * 70)
print("DUPLICATE EMAIL CHECK")
print("=" * 70)

cursor.execute("""
SELECT email, COUNT(*)
FROM people
WHERE email IS NOT NULL
AND email != ''
GROUP BY email
HAVING COUNT(*) > 1
""")

duplicate_emails = cursor.fetchall()

if duplicate_emails:
    for row in duplicate_emails:
        print(row)
else:
    print("No duplicate emails found.")


# 4. Duplicate phones
print("\n" + "=" * 70)
print("DUPLICATE PHONE CHECK")
print("=" * 70)

cursor.execute("""
SELECT phone, COUNT(*)
FROM people
WHERE phone IS NOT NULL
AND phone != ''
GROUP BY phone
HAVING COUNT(*) > 1
""")

duplicate_phones = cursor.fetchall()

if duplicate_phones:
    for row in duplicate_phones:
        print(row)
else:
    print("No duplicate phones found.")


# 5. Arjun Mehta check
print("\n" + "=" * 70)
print("ARJUN MEHTA CHECK")
print("=" * 70)

cursor.execute("""
SELECT id, name, email, phone, city, sources
FROM people
WHERE LOWER(name) = 'arjun mehta'
""")

arjun_records = cursor.fetchall()

for row in arjun_records:
    print(row)


connection.close()