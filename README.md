# OFW Remittance Analytics

> December brings in about **16% more** cash remittances than an average month, every single year since 2013.
> This project turns 20 years of official Bangko Sentral ng Pilipinas (BSP) data into timing, resilience and
> country insights that a bank's remittance team can act on.

## Problem and intended user
Remittances from overseas Filipinos reached **US$35.6 billion** in cash in 2025, one of the Philippines' largest
sources of foreign currency. For a bank, they drive fee income, FX revenue and new deposit accounts.

This project is written for a **bank's remittance product team** that needs to know:

1. When do remittances peak during the year, and how reliable is that pattern?
2. How did remittances behave during the COVID-19 shock?
3. Which source countries are growing, and which are shrinking?

## What I built
- **A reproducible cleaning pipeline** (`src/clean.py`) that turns two messy BSP Excel workbooks, with
  14 yearly sheets in two different layouts and a mid-2023 change in country naming, into two tidy tables.
  It checks itself: the cleaned countries add up to BSP's published total within 0.0001%.
- **An analysis notebook** (`notebooks/analysis.ipynb`) that answers the three questions with charts.
- **A dashboard** for the product team (`dashboard/`, in progress).

## Key findings

| # | Finding | What a bank could do |
|---|---|---|
| 1 | **December is the peak month in all 13 years** (2013 to 2025), averaging 16% above a normal month. February and April are the quietest, about 8% below. | Ramp up remittance promotions, FX offers and payout capacity from October; schedule maintenance in February and April. |
| 2 | **COVID caused a sharp but short drop.** Cash remittances fell 16% in April and 19% in May 2020, recovered from June, and the full year ended only 0.8% down. 2021 grew 5.1% to a new record. | Plan liquidity and staffing for a short, quarter-long dip in a crisis, not a long decline. |
| 3 | **Growth is shifting between countries.** Since 2019, Cyprus (+13% a year), Taiwan (+9%), Malaysia, Qatar and Singapore (+5 to 6%) grew fastest. Kuwait and Germany are shrinking, and Saudi Arabia and the UAE remain 18 to 19% below 2015. | Point partnerships and marketing toward Filipino workers in East and Southeast Asia, Qatar and parts of Europe. |

## Preview

![Yearly cash remittances](reports/figures/01_yearly_cash.png)

![December peak](reports/figures/02_seasonality.png)

![COVID impact in 2020](reports/figures/03_covid_2020.png)

![Growth by country](reports/figures/04_country_growth.png)

## How to run
Requires Python 3.11 or newer (tested on 3.12).

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python src/clean.py             # rebuilds data/processed/ from data/raw/
jupyter notebook notebooks/analysis.ipynb
```

Expected output of `clean.py`:
```
  countries + Others vs published Total: largest gap 0.0001%
  country file Total vs national file:   largest gap 0.0000%
  remittances_monthly.csv: 261 months, Jan 2005 to Sep 2026
  cash_by_country.csv:     37727 rows, 263 countries/entries
```

## Limitations
- **The US share is overstated.** Country figures show where the immediate sending bank is, not always where the
  worker is. BSP notes that many remittances pass through US correspondent banks, so the US appears as the source
  of about 40% of cash remittances. The US is therefore left out of the country growth comparison.
- **BSP changed its country list in July 2023** (ISO country names; the Middle East moved under Asia). Country names
  are matched across the change in `src/clean.py`; region totals are not used because they are not comparable.
- **Cash remittances only cover money sent through banks.** Informal channels are not counted.
- **2025 and 2026 figures are preliminary** and may be revised. 2026 data run only to September, so yearly
  comparisons stop at 2025.
- This is a descriptive study of public data. It uses no bank customer data and makes no forecast.

## Data sources
Bangko Sentral ng Pilipinas, *Statistics > External Account > Overseas Filipinos' Remittances*:
- Overseas Filipinos' Cash Remittances, by Country and by Source (historical Excel)
- Overseas Filipinos' Personal and Cash Remittances (historical Excel)

Downloaded 9 December 2026. File details are in [`data/raw/README.md`](data/raw/README.md).

## Repository guide
```
data/raw/          original BSP files, untouched
data/processed/    cleaned tables produced by src/clean.py
src/clean.py       cleaning and validation
notebooks/         analysis notebook
reports/figures/   charts used in this README
dashboard/         dashboard file and screenshots
```

## Authorship and assistance
Built by **Janus Eli C. Maño**, BS Computer Science (Data Science), Adamson University.

I used Claude (an AI assistant) to help write the cleaning code and draft the analysis. I chose the questions,
ran every step myself, checked each finding against the data, and can explain every line of the code.

## License
MIT
