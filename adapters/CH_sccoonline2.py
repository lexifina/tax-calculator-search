"""Switzerland: Canton de Neuchâtel — Impôt à la source (withholding tax calculator).
URL: https://sccoonlinecalculatoris.ne.ch/
Client-side JavaScript calculator running in headless Chromium via Playwright.
Computes cantonal, communal and direct federal withholding tax on gross salary.
Headings:
  1100: Retenue annuelle d'impôt à la source (mensuelle * 12)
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

ID = "CH_sccoonline2"
URL = "https://sccoonlinecalculatoris.ne.ch/"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Neuchâtel impôt à la source",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "case_kind": "household",
    "currency": "CHF",
    "headings": {
        "1100": "Retenue annuelle d'impôt à la source (mensuelle * 12)",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "case": {"age": 40, "married": False, "children": [], "household": {"region": "NE"}},
        },
        {
            "name": "single_1child",
            "income_key": "wages",
            "case": {"age": 40, "married": False, "children": [8], "household": {"region": "NE"}},
        },
        {
            "name": "married_sole_earner",
            "income_key": "wages",
            "case": {"age": 40, "married": True, "children": [], "household": {"region": "NE"}},
        },
        {
            "name": "married_2children",
            "income_key": "wages",
            "case": {"age": 40, "married": True, "children": [8, 12], "household": {"region": "NE"}},
        },
    ],
    "range": [12000, 240000],
    "step": 1200,
    "edges": [12000, 24000, 36000, 48000, 60000, 72000, 96000, 120000],
    "law_urls": [
        "https://www.ne.ch/autorites/DFS/SCCO/impot-source/Pages/baremes.aspx"
    ],
    "law_keywords": [
        "impôt à la source",
        "Neuchâtel",
        "barème A",
        "barème B",
    ],
}

INPUTS = {
    "year": "2026",
    "typeBareme": "A (single) / B (married sole earner)",
    "noChildren": "len(children)",
    "PeriodStart": "01/01/2026",
    "PeriodEnd": "31/01/2026",
    "SalaryGross": "wages / 12 (monthly gross salary)",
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
    st, _ = net.fetch(URL)
    if st != 200:
        raise FetchError(f"HTTP {st} from {URL}")
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    ctx = browser.new_context(locale="fr-CH")
    page = ctx.new_page()
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(URL, wait_until="networkidle", timeout=30000)
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(wages, married, n_children):
    page = _get_page()
    monthly = wages / 12.0
    tb = "B" if married else "A"
    ch = min(n_children, 9)

    if monthly < 501:
        retenue_val = 0.0
        rate_val = 0.0
    elif monthly > 150000:
        rate_val = page.evaluate(
            "([tb, ch, m]) => getRate('2026', tb, ch, 150000)",
            [tb, ch, 150000],
        )
        retenue_val = round(monthly * float(rate_val) / 100.0, 2)
    else:
        res = page.evaluate(
            """([tb, ch, m]) => {
                var rate = getRate('2026', tb, ch, m);
                var retenue = m * rate / 100;
                retenue = arrondi(retenue);
                return {rate: rate, retenue: parseFloat(retenue)};
            }""",
            [tb, ch, monthly],
        )
        rate_val = float(res["rate"])
        retenue_val = float(res["retenue"])

    retenue_annuelle = round(retenue_val * 12.0, 2)

    return json.dumps({
        "wages": wages,
        "monthly": monthly,
        "typeBareme": tb,
        "noChildren": ch,
        "rate": rate_val,
        "retenue_monthly": retenue_val,
        "1100": retenue_annuelle,
    }).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"1100": float(d["1100"])}


def snap(x):
    return int(round(float(x) / 12.0)) * 12


def run(case):
    wages = snap(float(case.get("wages", 0) or 0))
    married = bool(case.get("married", False))
    children = case.get("children", [])
    if isinstance(children, int):
        n_children = children
    elif isinstance(children, list):
        n_children = len(children)
    else:
        n_children = 0

    key = {"wages": wages, "married": married, "children": n_children}
    return cached(
        ID,
        key,
        lambda: _fetch_one(wages, married, n_children),
        _parse,
        ext="json",
    )
