# ConsultBae AI Automation

## Project Overview

This project is a small working prototype for the ConsultBae AI Automation
take-home assignment.

The project covers:

- Data ingestion and consolidation
- Data-quality inspection
- n8n automation
- Audio collection web application
- Audio metadata extraction
- Scalability planning

---

# 1. Project Structure

```text
ConsultBae-AI-Automation/
│
├── audio_app/
│   ├── app.py
│   ├── templates/
│   │   └── index.html
│   └── static/
│       └── uploads/
│
├── database/
│   └── consultbae.db
│
├── DATA/
│   ├── source1_naukri_applicants.csv
│   ├── source2_gig_workers.csv
│   └── source3_cbnexus_contacts.csv
│
├── DATA_ISSUES_REPORT.md
├── SCALABILITY_PLAN.md
├── requirements.txt
└── README.md