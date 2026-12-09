"""Turn the raw BSP remittance workbooks into two tidy CSV tables.

Outputs (in data/processed/):
  remittances_monthly.csv   national personal + cash remittances, Jan 2005 onward (USD millions)
  cash_by_country.csv       cash remittances per country per month, Jan 2013 onward (USD thousands)

Run from the project folder:  python src/clean.py
"""
import re
import unicodedata
from pathlib import Path

import pandas as pd
import xlrd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

TOTALS_FILE = RAW / "bsp_personal_and_cash_remittances.xls"
COUNTRY_FILE = RAW / "bsp_cash_remittances_by_country.xls"

MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7,
          "Aug": 8, "Sep": 9, "Sept": 9, "Oct": 10, "Nov": 11, "Dec": 12}
FULL_MONTHS = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"], start=1)}

# Rows that are sums of other rows, not single countries.
# Old layout (up to 2022) and new layout (2023 onward) spell them differently.
AGGREGATES = {
    "TOTAL 1": "Total", "Total": "Total",
    "OTHERS 2": "Others", "Others2": "Others",
    "ASIA": None, "A M E R I C A S": None, "O C E A N I A": None, "E U R O P E": None,
    "MIDDLE  EAST": None, "A F R I C A": None,
    "Asia": None, "ASEAN": None, "Middle East": None, "Americas": None, "Oceania": None,
    "Europe": None, "European Union (EU)": None, "Africa": None,
}  # None = region subtotal; dropped because BSP regrouped regions in July 2023

# In July 2023 BSP switched to ISO 3166 country names. Map old names to the new ones
# so one country keeps one name across all years.
OLD_TO_NEW = {
    "Brunei": "Brunei Darussalam", "China (Mainland)": "China",
    "Hong Kong": "Hong Kong, SAR China", "Korea, North": "Korea (North)",
    "Korea, Rep. of": "Korea (South)", "Laos": "Lao PDR", "Macau": "Macao, SAR China",
    "Maldive Islands": "Maldives", "East Timor": "Timor-Leste", "Sri-Lanka": "Sri Lanka",
    "Taiwan": "Taiwan, Republic of China", "Vietnam": "Viet Nam",
    "Falkland": "Falkland Islands (Malvinas)", "St. Pierre and Miguelon": "Saint Pierre and Miquelon",
    "U.S.A.": "United States of America", "Venezuela": "Venezuela (Bolivarian Republic)",
    "Virgin Is.": "Virgin Islands, US", "Saipan": "Northern Mariana Islands",
    "Comores Archipelago": "Comoros", "Tahiti": "French Polynesia",
    "Papua New  Guinea": "Papua New Guinea", "Armenia, Rep Of": "Armenia",
    "Bosnia": "Bosnia and Herzegovina", "Faeroe Island": "Faroe Islands",
    "Macedonia, Republic": "Macedonia, Republic of", "Slovak Republic": "Slovakia",
    "Slovenia Republic": "Slovenia", "Egypt  Arab Republic": "Egypt",
    "Iran": "Iran, Islamic Republic of", "Syria": "Syrian Arab Republic (Syria)",
    "Cape Verde Islands": "Cabo Verde", "Central African Rep.": "Central African Republic",
    "Congo": "Congo (Brazzaville)", "Guinea-Bissau, Rep. Of": "Guinea-Bissau",
    "Ivory Coast": "Cote d'Ivoire", "Somali": "Somalia", "South Africa, Rep. of": "South Africa",
    "Swaziland": "Eswatini", "Tanzania": "Tanzania, United Republic of",
    "Reunion Island": "Reunion", "St. Helena and Dep": "Saint Helena",
    "Kirghizia": "Kyrgyzstan", "Surinam": "Suriname", "Turks & Caicos": "Turks and Caicos Islands",
    "Pierre & Miguelon": "Saint Pierre and Miquelon", "Zaire": "Congo, (Kinshasa)",
}


def ascii_name(text):
    """Strip accents (Curaçao -> Curacao) so names match regardless of file encoding."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().strip()


def to_number(value):
    """BSP uses '-' for not available and '.' for rounds-to-zero."""
    if isinstance(value, float):
        return value
    value = str(value).strip()
    if value == ".":
        return 0.0
    return None


def clean_national_totals():
    """Sheet 2 of the totals file: one row per month, personal and cash side by side."""
    sheet = xlrd.open_workbook(TOTALS_FILE).sheet_by_name("monthly with personal remit new")
    rows, year = [], None
    for r in range(sheet.nrows):
        year_cell = str(sheet.cell_value(r, 1)).strip()
        if re.fullmatch(r"\d{4}(\.0)?p?", year_cell):  # e.g. 2005.0 or 2026p
            year = int(year_cell[:4])
            continue
        month = FULL_MONTHS.get(str(sheet.cell_value(r, 4)).strip())
        if year and month:
            rows.append({
                "date": pd.Timestamp(year, month, 1),
                "personal_usd_mn": to_number(sheet.cell_value(r, 6)),
                "cash_usd_mn": to_number(sheet.cell_value(r, 11)),
            })
    return pd.DataFrame(rows)


def find_layout(sheet):
    """Return (label column, {column: month}) for one yearly sheet."""
    for r in range(15):
        for c in range(sheet.ncols):
            if str(sheet.cell_value(r, c)).strip() == "Country":
                # Old layout has months on the same row as 'Country', new layout one row below.
                for header_row in (r, r + 1):
                    months = {col: MONTHS[str(v).strip()]
                              for col, v in enumerate(sheet.row_values(header_row))
                              if str(v).strip() in MONTHS}
                    if months:
                        return c, months, header_row
    raise ValueError(f"Could not find the header in sheet {sheet.name}")


def clean_country_sheet(sheet, year):
    label_col, month_cols, header_row = find_layout(sheet)
    rows, current = [], None
    for r in range(header_row + 1, sheet.nrows):
        label = ascii_name(str(sheet.cell_value(r, label_col)))
        if not label:
            continue
        values = {m: to_number(sheet.cell_value(r, c)) for c, m in month_cols.items()}
        if all(v is None for v in values.values()):
            continue  # footnotes and blank rows

        basis = label.lower().replace("-", "")
        if basis in ("landbased", "seabased"):
            if current is None:
                continue  # land/sea split of a region subtotal
            for month, v in values.items():
                if v is not None:
                    rows.append({"country": current, "month": month, "basis": basis, "value": v})
            continue

        if label in AGGREGATES:
            current = AGGREGATES[label]
        else:
            current = OLD_TO_NEW.get(label, label)
        if current is None:
            continue
        for month, v in values.items():
            if v is not None:
                rows.append({"country": current, "month": month, "basis": "total", "value": v})

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime({"year": year, "month": df["month"], "day": 1})
    return df.drop(columns="month")


def clean_country_file():
    book = xlrd.open_workbook(COUNTRY_FILE)
    frames = []
    for name in book.sheet_names():
        match = re.fullmatch(r"Monthly (\d{4})", name.strip())
        if match:  # one sheet per year from 2013; older multi-year sheets are skipped
            frames.append(clean_country_sheet(book.sheet_by_name(name), int(match.group(1))))
    long = pd.concat(frames, ignore_index=True)
    wide = (long.pivot_table(index=["date", "country"], columns="basis", values="value", aggfunc="sum")
                .rename(columns={"total": "cash_usd_k", "landbased": "land_based_usd_k",
                                 "seabased": "sea_based_usd_k"})
                .reset_index())
    wide.columns.name = None
    return wide[["date", "country", "cash_usd_k", "land_based_usd_k", "sea_based_usd_k"]]


def check(national, by_country):
    """Sanity checks: the parts should add up to the published totals."""
    countries = by_country[by_country["country"] != "Total"]
    summed = countries.groupby("date")["cash_usd_k"].sum()
    published = by_country[by_country["country"] == "Total"].set_index("date")["cash_usd_k"]
    gap = ((summed - published).abs() / published).max()
    print(f"  countries + Others vs published Total: largest gap {gap:.4%}")

    national_k = national.set_index("date")["cash_usd_mn"] * 1000
    gap2 = ((published - national_k.reindex(published.index)).abs() / published).max()
    print(f"  country file Total vs national file:   largest gap {gap2:.4%}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    national = clean_national_totals()
    by_country = clean_country_file()
    check(national, by_country)

    # Same bytes on every OS, so a fresh clone rebuilds identical files.
    csv_options = dict(index=False, date_format="%Y-%m", lineterminator="\n")
    national.to_csv(OUT / "remittances_monthly.csv", **csv_options)
    by_country.to_csv(OUT / "cash_by_country.csv", **csv_options)
    print(f"  remittances_monthly.csv: {len(national)} months, "
          f"{national['date'].min():%b %Y} to {national['date'].max():%b %Y}")
    print(f"  cash_by_country.csv:     {len(by_country)} rows, "
          f"{by_country['country'].nunique()} countries/entries")


if __name__ == "__main__":
    main()
