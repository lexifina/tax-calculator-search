"""Tanzania: Tanzania Revenue Authority (TRA) PAYE Calculator.
URL: https://www.tra.go.tz/calculators/paye
Evaluated in headless Chromium via Playwright (client-side JS calculation).
Computes personal income tax (PAYE, OECD 1100) on employment remuneration.
Official calculator instructions state:
  "Type your monthly pay after deducting NSSF or PSSSF Contribution,
   Then click on the calculate PAYE button to find your monthly Income Tax payable."
Statutory employee NSSF contribution is 10% under NSSF Act (Cap. 50 R.E. 2018)
First Schedule, deducted under Income Tax Act (Cap. 332 R.E. 2023) s. 61(1).
Monthly taxable pay entered in TZS; annualised x12 for OECD 1100.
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

ID = "TZ_trapaye"
URL = "https://www.tra.go.tz/calculators/paye"

META = {
    "id": ID,
    "country": "TZ",
    "tax": "Tanzania Revenue Authority PAYE Calculator (personal income tax)",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "currency": "TZS",
    "headings": {
        "1100": "PAYE (annual = 12 * monthly PAYE), TZS",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "case": {"age": 35},
        },
    ],
    "range": [2400000, 36000000],
    "step": 12000,
    "edges": [3240000, 6240000, 9120000, 12000000],
    "law_urls": ["https://www.tra.go.tz/calculators/paye"],
    "law_keywords": ["Income Tax Act", "First Schedule", "PAYE", "Employment Taxes"],
}

INPUTS = {
    "salaryAmount": "wages * 0.90 / 12 (monthly pay after 10% statutory employee NSSF contribution, TZS)",
    "paye": "1100 / 12 (monthly Pay As You Earn withholding, TZS)",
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
    net._wait_turn(net.host_of(URL))
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_selector("#salaryAmount", timeout=15000)
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(monthly_amount):
    page = _get_page()
    page.fill("#salaryAmount", str(int(round(monthly_amount))))
    page.click("#btn-calculate")
    val_str = page.input_value("#paye")
    try:
        paye_monthly = float(val_str)
    except (ValueError, TypeError):
        raise FetchError(f"Unable to parse paye from calculator: {val_str!r}")

    return json.dumps({
        "salaryAmount": monthly_amount,
        "paye_monthly": paye_monthly,
        "1100": round(paye_monthly * 12.0, 2),
    }).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"1100": float(d["1100"])}


def snap(x):
    return int(round(x / 12000.0)) * 12000


def run(case):
    wages = snap(float(case.get("wages", 0.0) or 0.0))
    # TRA instruction: "Type your monthly pay after deducting NSSF or PSSSF Contribution"
    # Statutory employee NSSF is 10% under NSSF Act Cap. 50 First Schedule.
    monthly = int(round((wages * 0.90) / 12.0))
    key = {"salaryAmount": monthly, "tax_year": "2025"}
    return cached(ID, key, lambda: _fetch_one(monthly), _parse, ext="json")
