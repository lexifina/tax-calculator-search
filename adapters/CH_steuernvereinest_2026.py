"""Switzerland: Canton of Lucerne — Steuern für Vereine, Stiftungen und übrige juristische Personen.
URL: https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_juristische_personen/vereine_stiftungen_uebrige
Headless Chromium via Playwright.
case_kind: company (OECD 1200).
Calculates cantonal, communal, and direct federal taxes on taxable profit and capital of associations and foundations.
"""

import atexit
import json
import os
import sys

HOME = os.path.expanduser("~")
os.environ["LD_LIBRARY_PATH"] = (
    f"{HOME}/pw/libs/usr/lib/x86_64-linux-gnu:{HOME}/pw/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", f"{HOME}/.cache/ms-playwright")
PW_SITE = f"{HOME}/pw/venv/lib/python3.12/site-packages"
if PW_SITE not in sys.path:
    sys.path.insert(0, PW_SITE)

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "CH_steuernvereinest_2026"
URL = "https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_juristische_personen/vereine_stiftungen_uebrige"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Luzern Steuern Vereine und Stiftungen (Gewinn- und Kapitalsteuer)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "case_kind": "company",
    "currency": "CHF",
    "headings": {
        "1200": "Gesamttotal Steuern (#maincontent_1_txtGesamttotal), CHF",
    },
    "families": [
        {
            "name": "association_standard",
            "income_key": "profit",
            "case": {
                "kind": "company",
                "entityKind": "association",
                "region": "LU",
                "capital": 100000,
            },
        },
    ],
    "range": [10000, 500000],
    "step": 5000,
    "edges": [10000, 20000, 50000, 100000, 200000],
    "law_urls": [
        "https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_juristische_personen"
    ],
    "law_keywords": [
        "Steuergesetz",
        "Kanton Luzern",
        "Vereine",
        "Stiftungen",
        "Gewinnsteuer",
        "Kapitalsteuer",
    ],
}

INPUTS = {
    "maincontent_1$txtSteuerbarerGewinn": "profit (annual profit, truncated to 100 CHF)",
    "maincontent_1$txtKapitalSchlussbilanz": "capital (default 100000 CHF)",
    "maincontent_1$ddlGemeinde": "Adligenswil (default)",
    "maincontent_1$txtBeginnRechnungsperiode": "01.01.2026",
    "maincontent_1$txtEndeRechnungsperiode": "31.12.2026",
}

_STATE = {"pw": None, "browser": None, "page": None}


def _cleanup():
    try:
        if _STATE["browser"]:
            _STATE["browser"].close()
        if _STATE["pw"]:
            _STATE["pw"].stop()
    except Exception:
        pass


atexit.register(_cleanup)


def _get_page():
    if _STATE["page"] is not None:
        return _STATE["page"]
    if net.NONET:
        raise FetchError("offline (--no-net)")
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    ctx = browser.new_context(locale="de-CH")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_selector("#maincontent_1_txtSteuerbarerGewinn", timeout=15000)
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(profit, capital):
    page = _get_page()

    page.fill("#maincontent_1_txtSteuerbarerGewinn", str(int(profit)))
    page.press("#maincontent_1_txtSteuerbarerGewinn", "Tab")
    page.fill("#maincontent_1_txtKapitalSchlussbilanz", str(int(capital)))
    page.press("#maincontent_1_txtKapitalSchlussbilanz", "Tab")

    page.click("#maincontent_1_btnSubmit")
    page.wait_for_timeout(1000)

    tot_str = page.input_value("#maincontent_1_txtGesamttotal")
    tot_clean = tot_str.replace("'", "").replace(" ", "").replace("\xa0", "")
    try:
        tot_val = round(float(tot_clean), 2)
    except ValueError:
        raise FetchError(f"Unable to parse total tax from: {tot_str}")

    return json.dumps({
        "profit": profit,
        "capital": capital,
        "txtGesamttotal": tot_str,
        "1200": tot_val,
    }).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"1200": float(d["1200"])}


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    profit = snap(float(case.get("profit", 0) or 0))
    capital = int(case.get("capital", 100000))

    key = {"profit": profit, "capital": capital}
    return cached(
        ID,
        key,
        lambda: _fetch_one(profit, capital),
        _parse,
        ext="json",
    )
