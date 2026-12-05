# Canada Vigilance Adverse Reaction Analytics Tool

Group 1 final project for CPSC 620 (Agile Software Development). A modular Python tool and Streamlit dashboard that explores reporting patterns in Health Canada's Canada Vigilance adverse reaction data (reports initially received 2024–2025).

> **Important:** the data describes *suspected* adverse reactions. Counts show reporting patterns, not drug causation, incidence or probability.

## Project structure

    app.py                 Streamlit dashboard (entry point)
    src/
      data_loader.py       Load and validate the three CSV files (US-01)
      preprocessing.py     Date parsing, missing values, identifiers (US-01)
      validation.py        Primary-key and reference checks (US-02)
      relationships.py     Report-level relationship summaries (US-02)
      temporal.py          Monthly distinct report counts (US-03)
      temporal_chart.py    Monthly trend chart with Plotly (US-03)
      overview.py          Summary KPIs and period filter (US-04)
      filters.py           Reusable report filters for the dashboard (US-08)
      seriousness.py       Seriousness and outcome summaries (US-06)
      seriousness_chart.py Seriousness and outcome charts (US-06)
      demographics.py      Age-group and gender summaries (US-07)
      demographic_charts.py  Demographic charts (US-07)
      product_comparison.py  Product and reaction comparisons (US-05)
      reaction_profiles.py   Product catalog and reaction profiles (US-05)
      reaction_charts.py     Product and reaction charts (US-05)
      product_dashboard.py   Product comparison section of the dashboard (US-05)
    tests/                 pytest test suite
    data/                  Place the provided CSV files here (not tracked by Git)

## Setup

Requires Python 3.11 or later.

1. Clone the repository and open the project folder:

        git clone https://github.com/UNFC-CPSC620/Group_1_Final.git
        cd Group_1_Final

2. Create and activate a virtual environment:

        python3 -m venv .venv
        source .venv/bin/activate        # macOS / Linux
        .\.venv\Scripts\Activate.ps1     # Windows PowerShell

3. Install the dependencies:

        python -m pip install -r requirements.txt

## Data

Create a `data/` folder in the project root and place the three provided files inside it:

    data/reports.csv
    data/report_drugs.csv
    data/reactions.csv

The `data/` folder and all CSV files are excluded by `.gitignore`. Never commit the datasets.

## Run the dashboard

    streamlit run app.py

The dashboard opens at http://localhost:8501. The first load takes a few seconds while the CSV files are read.

## Run the tests

    python -m pytest -v