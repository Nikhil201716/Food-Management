# Local Food Wastage Management System

This project uses Python, SQLite, SQL analysis, and Streamlit to connect surplus
food providers with receivers. It includes interactive filters, provider contact
details, CRUD operations, dashboards, data-quality checks, and 21 real-life,
business-oriented SQL analyses.

## Project Files

- `app.py` - Streamlit application.
- `database.py` - SQLite schema, CSV loading, and database helper functions.
- `queries.py` - The 21 business problems, SQL queries, owners, KPIs, and solutions.
- `insights.py` - Generates findings from the current database query results.
- `preprocessing.py` - Non-destructive data cleaning, validation, and audit pipeline.
- `cleaned_data/` - Cleaned datasets, preprocessing audit, and detailed JSON report.
- `cleaned_data/preprocessing_methodology.md` - Submission-ready explanation of
  every cleaning step, reason, benefit, and data-retention decision.
- `init_db.py` - Command-line database initializer.
- `export_sql.py` - Exports all current SQL analyses to `sql_queries.sql`.
- `generate_business_report.py` - Generates a submission-ready business report.
- `business_analysis_report.md` - Baseline findings, insights, and solutions.
- `sql_queries.sql` - Standalone SQL version of all 21 analyses.
- `food_management.db` - Generated SQLite database.
- `providers_data.csv`, `receivers_data.csv`, `food_listings_data.csv`,
  `claims_data.csv` - Original source datasets.

## Important Dataset Note

The original food listings expire between March 16 and March 30, 2025. They are
historical demonstration records. In this project, "real-time" means that the
dashboard, findings, risk monitor, and business action center recalculate from
the latest SQLite database state and today's date whenever data changes. Add a
future-dated listing through the CRUD page to demonstrate the live claim workflow.

The source claims dataset does not include a `Claim_Quantity` field. Exact
distributed quantities and partial claims therefore cannot be calculated.

## Run in VS Code

Open this folder in VS Code:

```text
C:\Users\nikhi\OneDrive\Desktop\Food Management
```

Open the VS Code terminal and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe init_db.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Using the virtual-environment Python directly avoids PowerShell execution-policy
problems and does not require activating the environment.

Streamlit will print a local URL, normally:

```text
http://localhost:8501
```

## Reload the Original CSV Data

CRUD changes are preserved in `food_management.db`. To discard those changes and
reload the four original CSV files:

```powershell
python init_db.py --force
```

## Application Sections

1. **Dashboard** - KPIs and visual analysis.
2. **Data Preprocessing** - All cleaning steps, real-life business reasons,
   benefits, missing-value treatment, before/after audit, charts, source/cleaned
   previews, and cleaned dataset downloads.
3. **Browse Food** - Filters by city, provider type, food type, meal type, and
   listing condition.
4. **21 Business Problems** - Live evidence, findings, business insights,
   solutions, owners, KPIs, SQL, a full result table, and purpose-built graphs
   or charts for every problem statement.
5. **Business Action Center** - Management-ready summary of critical and
   high-priority actions.
6. **CRUD Operations** - Add, update, and delete food listings and claims.
7. **Data Quality** - Expiry issues, unclaimed listings, and multiple completed
   claims.

## Data Preprocessing Policy

- Original CSV files are never overwritten.
- No source row is removed.
- No duplicate is automatically deleted.
- Original expiry-date and claim-timestamp values are retained in the cleaned files.
- Missing operational values are not guessed. They are preserved and flagged for
  authorized review.
- Contact numbers remain text so country codes, leading zeros, punctuation, and
  extensions are preserved.
- Cleaned datasets add validation and operational fields such as expiry status,
  days to expiry, relationship checks, post-expiry claim flags, missing-field
  counts, and data-quality status.

Run preprocessing from the terminal:

```powershell
.\.venv\Scripts\python.exe preprocessing.py
```

## Generate Submission Reports

Regenerate the standalone SQL file and business report after changing data:

```powershell
.\.venv\Scripts\python.exe export_sql.py
.\.venv\Scripts\python.exe generate_business_report.py
```

## Suggested Presentation Flow

1. Explain the social problem and project objective.
2. Show the four-table relational database design.
3. Demonstrate dashboard insights and listing filters.
4. Open the Business Action Center and explain critical live findings.
5. Demonstrate selected business problems, SQL evidence, insights, and solutions.
6. Add a future-dated food listing, create a claim, and show findings recalculate.
7. Explain the data-quality page and the missing `Claim_Quantity` limitation.
