"""United States (Washington State): State Real Estate Excise Tax (REET) Calculator (2026).

Official source:
  - Page: https://dor.wa.gov/taxes-rates/other-taxes/real-estate-excise-tax
  - Spreadsheet calculator ("For sales Jan. 1, 2023 and after"):
    https://dor.wa.gov/sites/default/files/2022-10/TaxCalculatorStateREETJan12023andafter.xlsx

The WA DOR page confirms that under RCW 82.45.060, the graduated state REET rate
thresholds effective Jan. 1, 2023 remain unchanged through Dec. 31, 2026 (next
statutory CPI threshold update is Jan. 1, 2027).

Official spreadsheet brackets (sheet1.xml of TaxCalculatorStateREETJan12023andafter.xlsx):
  - Up to $525,000:                     1.10%
  - $525,000.01 to $1,525,000:          1.28%
  - $1,525,000.01 to $3,025,000:        2.75%
  - Over $3,025,000:                    3.00%
"""

ID = "US_dortaxcalcula_2026"
URL = "https://dor.wa.gov/sites/default/files/2022-10/TaxCalculatorStateREETJan12023andafter.xlsx"

META = {
    "id": ID,
    "country": "US",
    "tax": "Washington State Real Estate Excise Tax (REET)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "spreadsheet",
    "case_kind": "transfer",
    "currency": "USD",
    "range": (10_000, 5_000_000),
    "step": 1000,
    "live": False,
    "url": URL,
    "headings": {
        "4400": "State REET",
    },
    "families": [
        {
            "name": "wa_state_reet_home",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "asset_kind": "home",
                "first_home": False,
                "additional_home": False,
                "non_resident": False,
                "buyer": "individual",
                "region": "WA",
                "used": True,
                "date": "2026-01-01",
            },
        },
    ],
    "law_urls": [
        "https://dor.wa.gov/taxes-rates/other-taxes/real-estate-excise-tax",
        "https://app.leg.wa.gov/RCW/default.aspx?cite=82.45.060",
    ],
}

# Verified brackets from WA DOR TaxCalculatorStateREETJan12023andafter.xlsx
BRACKETS = (
    (525_000.0, 0.011),
    (1_525_000.0, 0.0128),
    (3_025_000.0, 0.0275),
    (float("inf"), 0.03),
)


def snap(x):
    return int(round(x))


def _calc_state_reet(price):
    if price <= 0:
        return 0.0
    tax = 0.0
    prev = 0.0
    for cap, rate in BRACKETS:
        if price <= prev:
            break
        band = min(price, cap) - prev
        tax += band * rate
        prev = cap
    return round(tax, 2)


def run(case):
    price = float(snap(case.get("price", 0)))
    return {"outputs": {"4400": _calc_state_reet(price)}, "raw_file": "TaxCalculatorStateREETJan12023andafter.xlsx"}
