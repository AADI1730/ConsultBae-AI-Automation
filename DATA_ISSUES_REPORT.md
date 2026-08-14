ConsultBae - Data Issues Report

1. Overview

Three source datasets were inspected before creating the consolidated ConsultBae database:

source1_naukri_applicants.csv

source2_gig_workers.csv

source3_cbnexus_contacts.csv

The datasets contain inconsistent formatting, duplicate/corrupted records, and values represented in different formats. These issues were identified during inspection and were considered during the cleaning and matching process.

2. Data Quality Issues Found

#

Source

Problem Found

Example / Evidence

Action Taken

1

Naukri Applicants

Duplicate person records

Nikhil Chopra appears twice with the same phone but different email addresses

Match using normalized identifying fields and consolidate

2

Naukri Applicants

Duplicate email/phone with name variation

R. Verma and Rohit Verma share the same email and phone

Normalize and treat as the same person

3

Naukri Applicants

Current CTC uses mixed units/formats

Some values are large numeric amounts while 21 records contain values such as 4.2, 8.3, 11.2

Normalize CTC values to one consistent representation

4

Naukri Applicants

City formatting is inconsistent

GURGAON, gurugram , Gurugram, pune, PUNE, Noida , NOIDA

Trim whitespace and standardize city names/case

5

Naukri Applicants

Applied Date uses multiple formats

24-07-2026, 2026-08-08, 7 Jul 2026, 07/13/2026

Convert dates to one standard date format

6

Naukri Applicants

Name abbreviation

R. Verma vs Rohit Verma

Use email/phone as stronger matching fields

7

Gig Workers

Completely blank row

One row has all six fields empty

Remove the blank row

8

Gig Workers

Corrupted/misaligned record

One Isha Chopra row has react, javascript, mysql in email_id and no skill tags

Identify as malformed and repair/remove according to matching data

9

Gig Workers

Status values use different capitalization

Active, active, ACTIVE, Inactive, paused

Standardize status values

10

Gig Workers

Location formatting is inconsistent

PUNE, pune, Noida , NOIDA, gurugram , bangalore

Trim and standardize city names

11

Gig Workers

Rate uses different units

Values appear as both 1415/hr and 15k/month

Preserve the source value and normalize to a consistent rate representation when comparing

12

CBNexus Contacts

Header row is present as data

Row contains Name, Phone Number, City, Verified, Projects Completed

Remove the accidental header row

13

CBNexus Contacts

Phone numbers use different formats

9000000268, 919000000231, +91-9000000131

Normalize phone numbers to a common format

14

CBNexus Contacts

City formatting is inconsistent

Gurgaon, GURGAON, gurugram , pune, PUNE, Noida 

Trim and standardize city names

15

CBNexus Contacts

Verified values use different representations

Y, yes, Yes, N, No

Convert to a consistent boolean-style representation

16

CBNexus Contacts

Project count column contains a header value

Projects Completed appears as a data value in the accidental header row

Remove the header row before numeric validation

17

All Sources

No common ID exists across all datasets

Each source uses different identifying fields

Use normalized name, email and phone for cross-source matching

18

All Sources

Same person can appear with different formatting

Names, phone numbers, email casing and city values vary between sources

Normalize fields before matching

3. Source-wise Inspection

Source 1 - Naukri Applicants

42 rows were inspected.

There were no completely identical duplicate rows.

Nikhil Chopra appears twice with the same phone number.

R. Verma and Rohit Verma share the same email and phone.

21 CTC values are represented in a much smaller numeric scale than the other CTC values, indicating a unit/scale inconsistency.

City names contain case differences, whitespace and alternative names such as Gurgaon/Gurugram and Bangalore/Bengaluru.

Applied dates use multiple textual formats.

Source 2 - Gig Workers

32 rows were inspected.

One row is completely blank.

One Isha Chopra row is malformed: the value react, javascript, mysql appears in the email field and the skill field is empty.

Status values have inconsistent capitalization.

Location values have inconsistent case, whitespace and city naming.

Rates are represented using both hourly and monthly formats.

Source 3 - CBNexus Contacts

31 rows were inspected.

One row is an accidental repeated header and must not be treated as a person.

Phone numbers appear in multiple formats including plain 10-digit numbers, numbers with 91, and +91- formatting.

City values have inconsistent case, whitespace and naming.

Verified values use multiple representations such as Y/Yes and N/No.

The accidental header also creates a non-numeric value in Projects Completed.

4. Duplicate and Cross-Source Matching

The three datasets do not share one common ID.

Matching therefore relies on normalized identifying information:

Email - strongest identifier when available.

Phone - normalized by removing country-code/formatting differences.

Name - normalized by removing unnecessary spaces/case differences and used as a supporting field.

For example, phone values such as:

9000000268

919000000268

+91-9000000268

can represent the same phone number after normalization.

Email comparison is also performed case-insensitively.

Name alone is not treated as sufficient proof when a common name could belong to different people.

5. Cleaning Strategy

The following cleaning strategy was used:

Remove completely blank records.

Remove accidental repeated header rows.

Trim leading/trailing whitespace.

Normalize text case for comparisons.

Normalize phone numbers before matching.

Normalize email addresses to lowercase.

Standardize city names.

Standardize status and verification values.

Convert dates to a consistent format.

Handle CTC/rate unit inconsistencies before numerical comparison.

Use multiple identifying fields for cross-source person matching.

Preserve important source information when consolidating records.

6. Validation

After cleaning and merging, the database should be checked to ensure:

All three source datasets were processed.

Blank/header records were not inserted as people.

Duplicate people were consolidated where sufficient evidence existed.

Important source fields were preserved.

Phone and email matching works despite formatting differences.

The final SQLite database can be used by the n8n automation and audio application.

7. Conclusion

The main data-quality problems were duplicate/corrupted records, inconsistent phone and city formats, mixed CTC/rate units, inconsistent dates/status values, and an accidental repeated header.

The cleaning and normalization process makes the three source datasets suitable for consolidation into a single database while reducing duplicate people and preserving useful source information.