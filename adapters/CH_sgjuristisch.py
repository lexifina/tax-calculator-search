"""Switzerland (Canton St. Gallen): Corporate Income and Capital Tax Calculator (Juristische Personen).
URL: https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/juristische-personen.html
Kind: html-form (POST to juristische-personen.sendCQForm.html).
Computes 2026 corporate income tax (OECD 1200: Direkte Bundessteuer + Kanton/Gemeinde Gewinnsteuer)
and cantonal/municipal capital tax (OECD 4200: Kapitalsteuer Kanton) for Canton St. Gallen (total multiplier 292%).
"""
import html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_sgjuristisch"
URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/juristische-personen.html"
POST_URL = "https://www.sg.ch/steuern-finanzen/steuern/steuerkalkulator/juristische-personen.sendCQForm.html"

META = {
    "id": ID,
    "country": "CH",
    "tax": "corporate income and capital tax",
    "name": "Canton St. Gallen Steuerkalkulator Juristische Personen (2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "html-form",
    "case_kind": "company",
    "currency": "CHF",
    "headings": {
        "1200": "Gewinnsteuer (Bund, Kanton und Gemeinde)",
        "4200": "Kapitalsteuer (Kanton und Gemeinde)",
    },
    "range": [0, 1000000],
    "step": 10000,
    "families": [
        {
            "name": "sg_equity_200k",
            "income_key": "profit",
            "case": {"kind": "company", "region": "SG", "capital": 200000, "turnover": 1000000},
            "range": [50000, 500000],
            "step": 150000,
            "edges": [0, 10000, 50000, 100000, 250000, 500000, 1000000],
        },
        {
            "name": "sg_equity_1m",
            "income_key": "profit",
            "case": {"kind": "company", "region": "SG", "capital": 1000000, "turnover": 2000000},
            "range": [100000, 500000],
            "step": 200000,
            "edges": [0, 50000, 100000, 500000],
        },
    ],
    "law_urls": [URL, "https://www.gesetzessammlung.sg.ch/app/de/texts_of_law/811.1"],
    "law_keywords": ["Gewinnsteuer", "Kapitalsteuer", "St. Gallen", "Juristische Personen", "811.1"],
}

INPUTS = {
    "taxYearWithTaxRate": "2026_292 (2026 tax year, 292% total multiplier = 105% canton + 187% surcharge)",
    "profit": "Reingewinn vor Abzug der geschuldeten Steuern (pre-tax profit, CHF)",
    "taxableEquityCapital": "Steuerbares Eigenkapital am Anfang des Geschaeftsjahres (opening equity, CHF)",
    "distributionOfEarnings": "Gewinnausschuettung (0)",
}

def _parse_chf(s):
    s = html.unescape(s).replace("'", "").replace("\u2019", "").replace(" ", "").replace("\xa0", "")
    return float(s)

def _parse(body):
    txt = body.decode("utf-8", "replace") if isinstance(body, bytes) else str(body)
    vals = {}
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", txt, re.S | re.I):
        cells = [html.unescape(re.sub(r"<[^>]+>", " ", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", m.group(1), re.S | re.I)]
        cells = [re.sub(r"\s+", " ", c) for c in cells if c]
        if len(cells) >= 2:
            label = cells[0]
            num_m = re.search(r"-?\d[\d'\u2019]*\.\d{2}", cells[-1])
            if num_m:
                vals[label] = _parse_chf(num_m.group(0))
    if "Gewinnsteuer Bund" not in vals or "Gewinnsteuer Kanton" not in vals or "Kapitalsteuer Kanton" not in vals:
        raise ValueError(f"Missing expected SG CIT rows; got keys: {list(vals.keys())[:10]}")
    cit = round(vals["Gewinnsteuer Bund"] + vals["Gewinnsteuer Kanton"], 2)
    cap = round(vals["Kapitalsteuer Kanton"], 2)
    return {
        "1200": cit,
        "4200": cap,
        "_bund": vals["Gewinnsteuer Bund"],
        "_kanton": vals["Gewinnsteuer Kanton"],
        "_after_tax_profit": vals.get("Reingewinn nach Steuern"),
    }

def run(case):
    profit = int(round(float(case.get("profit", 0))))
    capital = int(round(float(case.get("capital", 200000))))
    key = {"year": 2026, "rate": "2026_292", "profit": profit, "capital": capital}
    def _fetch():
        data = {
            "action": "save",
            "taxYearWithTaxRate": "2026_292",
            "taxableEquityCapital": str(capital),
            "distributionOfEarnings": "0",
            "profit": str(profit),
            "calculate": "Berechnen",
        }
        status, body = fetch(POST_URL, method="POST", data=data, headers={"Origin": "https://www.sg.ch", "Referer": URL})
        if status != 200:
            raise FetchError(f"HTTP {status} from {POST_URL}")
        return body
    return cached(ID, key, _fetch, _parse, ext="html")

def snap(v):
    return int(round(v))
