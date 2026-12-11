from db.database import SessionLocal
from db.models import Document

db = SessionLocal()

docs = [
    Document(
        fileId="doc001",
        fileName="01_campus_energy_proposal.docx",
        fileType="docx",
        content="""
PROJECT PROPOSAL: CAMPUS ENERGY MONITOR

Document ID: PROP-2026-014
Version: 1.0
Date: 10 December 2026

EXECUTIVE SUMMARY:
This proposal describes a six-week pilot for a Campus Energy Monitor
that collects electricity meter readings from three academic buildings.
The system will help facilities staff monitor energy consumption,
identify unusual usage patterns, and establish efficiency baselines.

OBJECTIVES:
1. Collect hourly readings from 12 submeters across three buildings.
2. Display daily and weekly electricity consumption.
3. Flag readings exceeding the baseline by more than 20%.
4. Generate a final report with data-quality findings.

SCHEDULE:
Week 1: Site survey and meter inventory.
Week 2: Data ingestion and validation.
Weeks 3-4: Dashboard and alert development.
Week 5: User testing.
Week 6: Training and handover.

RISKS:
Potential risks include intermittent meter connectivity,
inconsistent timestamps, and missing historical readings.

ACCEPTANCE CRITERIA:
At least 95% of expected hourly readings must be ingested
during the final test week.
""",
        stored="uploads/01_campus_energy_proposal.docx"
    ),

    Document(
        fileId="doc002",
        fileName="02_q3_operations_report.pdf",
        fileType="pdf",
        content="""
QUARTERLY OPERATIONS REPORT
Company: Northstar Components
Period: Q3 2026

OVERVIEW:
The service operations team handled 4,820 support requests
during Q3 2026. Average first-response time was 2.8 business
hours, compared with 3.4 hours in Q2.

SERVICE METRICS:
Requests received:
Q2: 4,360
Q3: 4,820

First response time:
Q2: 3.4 hours
Q3: 2.8 hours

Within-target resolution:
Q2: 88%
Q3: 91%

Repeat-contact rate:
Q2: 12.5%
Q3: 10.8%

REGIONAL OBSERVATIONS:
Bengaluru recorded the largest increase in support volume.
Pune achieved the highest within-target resolution rate at 94%.

ISSUES:
A two-day integration outage caused a backlog of 176 tickets.
A health-check alert and manual fallback procedure were introduced.

NEXT QUARTER PRIORITIES:
Reduce repeat contacts, improve ticket tagging, review weekend
coverage, and publish a monthly service-quality dashboard.
""",
        stored="uploads/02_q3_operations_report.pdf"
    ),

    Document(
        fileId="doc003",
        fileName="03_security_incident_postmortem.txt",
        fileType="txt",
        content="""
SECURITY INCIDENT POSTMORTEM

Incident ID: SEC-2026-008
Date: 22 October 2026
Severity: Medium
Status: Closed

SUMMARY:
A test API token was accidentally committed to a private
source-code repository. The token was discovered during a
routine repository scan. There is no evidence of unauthorized use.

TIMELINE:
09:12 - Automated secret-scanning alert generated.
09:25 - Engineering acknowledged the alert.
09:41 - Exposed token was revoked.
10:05 - Replacement token was issued.
11:30 - Repository history was reviewed.
14:00 - Incident was closed.

ROOT CAUSE:
A developer staged a local configuration file along with
application code. The repository had no pre-commit secret scanning.

IMPACT:
The token provided access to a non-production analytics endpoint.
No customer records or production systems were accessible.

CORRECTIVE ACTIONS:
1. Add environment files to .gitignore.
2. Enable secret scanning.
3. Add pre-commit credential checks.
4. Rotate development credentials every 90 days.
5. Include secret-handling guidance in onboarding.

LESSONS LEARNED:
Private repositories should not be treated as secret stores.
""",
        stored="uploads/03_security_incident_postmortem.txt"
    ),

    Document(
        fileId="doc004",
        fileName="04_product_review_minutes.md",
        fileType="md",
        content="""
# PRODUCT REVIEW MEETING MINUTES

Meeting ID: PRD-2026-031
Date: 4 November 2026
Attendees: Product Manager, Engineering Lead, UX Designer, QA Lead.

## AGENDA
- Review beta feedback.
- Decide onboarding changes.
- Confirm action owners and deadlines.

## DISCUSSION

Beta users understood the core workflow, but several missed
the import action. The team decided to make the import entry
point visible on the empty-state screen.

The first-run checklist will be reduced from seven steps to four.
Advanced configuration will move to the settings area.

## OPEN QA DEFECTS

1. Search results do not preserve sort order after returning
   from a detail page.
2. Upload progress remains visible after a failed upload.
3. Keyboard focus is not returned to the search field after
   closing a modal.

## DECISIONS

1. Add an import button to the empty state.
2. Reduce onboarding checklist to four steps.
3. Fix all three QA defects before beta release.

## ACTION ITEMS

UX Designer: Revised mockup by 9 November 2026.
Engineering Lead: Implement changes by 16 November 2026.
QA Lead: Verify fixes by 18 November 2026.
Product Manager: Release notes by 20 November 2026.

Next meeting: 23 November 2026.
""",
        stored="uploads/04_product_review_minutes.md"
    ),

    Document(
        fileId="doc005",
        fileName="05_vendor_evaluation.docx",
        fileType="docx",
        content="""
VENDOR EVALUATION: MANAGED DATABASE SERVICES

Evaluation ID: VEN-2026-022
Prepared: 2 December 2026

PURPOSE:
Compare three fictional service providers for a small application
requiring a managed PostgreSQL database.

EVALUATION CRITERIA:
1. Monthly cost and pricing transparency.
2. Backup and restore capabilities.
3. Availability commitments.
4. Monitoring and support.
5. Ease of migration.

VENDOR COMPARISON:

BlueOak Cloud:
Monthly estimate: Rs. 3,200.
Backup retention: 14 days.
Support: Business hours.

RiverDB:
Monthly estimate: Rs. 4,100.
Backup retention: 30 days.
Support: 24/7 email.

MapleStack:
Monthly estimate: Rs. 2,700.
Backup retention: 7 days.
Support: Community.

ASSESSMENT:
RiverDB has the longest backup retention and broadest support
window, but is not the lowest-cost option.

BlueOak Cloud offers a middle-ground package.

MapleStack has the lowest estimated cost but shorter backup
retention and community-based support.

RECOMMENDATION:
Shortlist BlueOak Cloud and RiverDB for a technical proof of concept.

Before selecting a provider, validate restore time, connection
limits, data residency, and total cost at expected traffic levels.
""",
        stored="uploads/05_vendor_evaluation.docx"
    ),

    Document(
        fileId="doc006",
        fileName="06_urban_tree_canopy_brief.pdf",
        fileType="pdf",
        content="""
URBAN TREE CANOPY: RESEARCH BRIEF

Reference ID: ENV-2026-006

BACKGROUND:
Urban tree canopy can reduce surface temperatures, provide shade
for pedestrians, intercept some stormwater, and support biodiversity.

ILLUSTRATIVE NEIGHBOURHOOD SURVEY:

Zone A:
Canopy coverage: 18%.
Trees planted in 2026: 120.

Zone B:
Canopy coverage: 24%.
Trees planted in 2026: 85.

Zone C:
Canopy coverage: 11%.
Trees planted in 2026: 160.

Zone D:
Canopy coverage: 31%.
Trees planted in 2026: 70.

INTERPRETATION:
Zone C has the lowest canopy coverage, while Zone D has the highest.

Planting totals alone do not indicate canopy improvement because
newly planted trees need time and maintenance to mature.

SUGGESTED NEXT STEPS:
1. Monitor tree survival rates.
2. Map canopy gaps near schools and transit stops.
3. Select climate-appropriate species.
4. Publish annual canopy measurements.

NOTE:
All survey figures are synthetic and intended for testing only.
""",
        stored="uploads/06_urban_tree_canopy_brief.pdf"
    )
]

try:
    db.add_all(docs)
    db.commit()
    print(f"Successfully inserted {len(docs)} documents!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()