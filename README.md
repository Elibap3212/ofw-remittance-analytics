# OFW Remittance Analytics

> _One-sentence hook goes here once we have findings, e.g. "December inflows run X% above the yearly average, so a bank should staff and promote remittance products from October."_

## Problem and intended user
Remittances from overseas Filipinos are one of the Philippines' largest sources of foreign currency.
This project is written for a **bank's remittance product team** that needs to know:

1. When do remittances peak during the year, and by how much?
2. Which source countries send the most, and which are growing fastest?
3. How did remittances behave during and after COVID-19 (2020 to 2021)?

## What I built
- A reproducible cleaning script that turns the official BSP files into one tidy table (`src/clean.py`)
- An analysis notebook (`notebooks/analysis.ipynb`)
- A dashboard for the product team (`dashboard/`)

## Key findings
_(To be filled in after the analysis.)_

## How to run
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
python src/clean.py
jupyter notebook notebooks/analysis.ipynb
```

## Preview
_(Chart and dashboard screenshots go here.)_

## Limitations
- Country-of-origin figures reflect where the **sending or correspondent bank** is, not always where the worker is. BSP itself notes that many remittances pass through US banks, so the US share is likely overstated.
- These are **cash remittances through banks**. Money carried in person or sent through informal channels is not counted.
- This is a public-data study, not an analysis of any bank's own customers.

## Data sources
- Bangko Sentral ng Pilipinas (BSP), Overseas Filipinos' Remittances statistics. Download dates are listed in `data/raw/README.md`.

## Repository guide
```
data/raw/          original BSP files, untouched
data/processed/    cleaned tables produced by src/clean.py
src/               cleaning code
notebooks/         analysis
reports/figures/   charts used in this README
dashboard/         dashboard file and screenshots
```

## Authorship and assistance
Built by Janus Eli C. Maño, BS Computer Science (Data Science), Adamson University.
_(If AI tools helped with code or writing, say so here, and say what you checked yourself.)_

## License
MIT
