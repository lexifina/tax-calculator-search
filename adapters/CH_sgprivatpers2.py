"""St. Gallen (CH): Steuerkalkulator Privatpersonen (extendedForm, 2026).
Live HTML form at sg.ch computing cantonal, municipal (St. Gallen city), and direct federal
income tax on taxable income.
OECD heading: 1100 (Total Kanton, Gemeinde und Bund, CHF)."""
import html
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_sgprivatpers2"
URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/privatperson.html?extendedForm=true"
POST_URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/privatperson.sendCQForm.html"

META = {
    "id": ID,
    "country": "CH",
    "url": URL,
    "tax": "St. Gallen cantonal, municipal (Stadt St. Gallen), and direct federal income tax",
    "tax_year": "2026",
    "kind": "html-form",
    "model_year": 2026,
    "currency": "CHF",
    "headings": {"1100": "Total Kanton, Gemeinde und Bund (CHF)"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"region": "SG", "married": False, "children": []}},
        {"name": "married", "income_key": "wages", "case": {"region": "SG", "married": True, "children": []}},
    ],
    "range": [20000, 300000],
    "step": 20000,
    "edges": [0, 10000, 15000, 25000, 50000, 100000, 150000, 250000],
}

INPUTS = {
    "year": "29 (tax year 2026)",
    "commune": "421 (St. Gallen)",
    "civilStatus": "1 (Alleinstehend) or 2 (Verheiratet)",
    "religionTaxpayer": "4 (keine / andere — no church tax)",
    "religionSpouse": "4 (keine / andere — no church tax)",
    "TaxableIncome": "wages (cantonal/municipal taxable income, CHF)",
    "IncomeAtTheRateOf": "wages (rate-determining income, CHF)",
    "IncomeFederalTax": "wages (direct federal taxable income, CHF)",
    "IncomeFederalTaxAtTheRateOf": "wages (direct federal rate-determining income, CHF)",
    "TaxableCapability": "0 (taxable wealth)",
    "CapabilityAtTheRateOf": "0 (rate-determining wealth)",
    "kinderabzuege": "0",
}


def snap(x):
    return int(round(x / 100.0)) * 100


def _parse_chf(s):
    s = html.unescape(s).replace("'", "").replace("\u2019", "").replace(" ", "").strip()
    return float(s)


def run(case):
    amt = int(round(case["wages"]))
    married = bool(case.get("married", False))
    civil = "2" if married else "1"

    params = {
        "action": "save",
        "year": "29",
        "yearComparison": "29",
        "commune": "421",
        "communeComparison": "421",
        "civilStatus": civil,
        "civilStatusComparison": civil,
        "religionTaxpayer": "4",
        "religionTaxpayerComparison": "4",
        "religionSpouse": "4",
        "religionSpouseComparison": "4",
        "IncomeAtTheRateOf": str(amt),
        "IncomeAtTheRateOfComparison": "",
        "TaxableIncome": str(amt),
        "TaxableIncomeComparison": "",
        "EarningsFromInvestments": "0",
        "EarningsFromInvestmentsComparison": "",
        "CapabilityAtTheRateOf": "0",
        "CapabilityAtTheRateOfComparison": "",
        "TaxableCapability": "0",
        "TaxableCapabilityComparison": "",
        "IncomeFederalTaxAtTheRateOf": str(amt),
        "IncomeFederalTaxAtTheRateOfComparison": "",
        "IncomeFederalTax": str(amt),
        "IncomeFederalTaxComparison": "",
        "kinderabzuege": "0",
        "kinderabzuegeComparison": "",
        "extendedForm": "true",
        "calculate": "Berechnen",
    }

    def get():
        body = urllib.parse.urlencode(params).encode("utf-8")
        st, raw = fetch(
            POST_URL,
            method="POST",
            data=body,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": "https://www.sg.ch",
                "Referer": URL,
            },
        )
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return raw

    def parse(raw_bytes):
        text = raw_bytes.decode("utf-8", errors="replace")
        m_tot = re.search(
            r"Total Kanton,\s*Gemeinde und Bund\s*\*?</td>\s*<td>[^<]*</td>\s*<td[^>]*>([^<]+)</td>",
            text,
            re.S,
        )
        if not m_tot:
            raise FetchError("Could not parse 'Total Kanton, Gemeinde und Bund' from sg.ch response")
        total = _parse_chf(m_tot.group(1))
        return {"1100": total}

    return cached(ID, {"year": "2026", "civil": civil, "amt": amt}, get, parse)
