"""Nigeria: Presidential Committee on Fiscal Policy & Tax Reforms Personal Income Tax Calculator.
Computes Personal Income Tax (OECD 1100) under the Personal Income Tax Act (PITA).
URL: https://www.fiscalreforms.ng/pit-calculator
Evaluated in headless Chromium via Playwright (Next.js app).
"""
import atexit, json, os, re, sys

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

ID = "NG_fiscalrefopitcalcul"
URL = "https://www.fiscalreforms.ng/pit-calculator"

META = {
    "id": ID,
    "country": "NG",
    "tax": "Personal Income Tax (PITA PAYE)",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "currency": "NGN",
    "headings": {
        "1100": "Estimated annual tax",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "case": {"age": 45, "married": False, "children": []},
        },
    ],
    "range": [300000, 20000000],
    "step": 100000,
    "edges": [300000, 600000, 1100000, 1600000, 3200000],
}

INPUTS = {
    "pit-gross": "wages",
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
    ctx = browser.new_context()
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_selector("#pit-gross", timeout=15000)
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(wages):
    page = _get_page()
    inp = page.locator("#pit-gross")
    inp.fill(str(int(wages)))
    page.dispatch_event("#pit-gross", "input")
    page.dispatch_event("#pit-gross", "change")
    page.wait_for_timeout(300)
    
    locator = page.locator("p:has-text('Estimated annual tax') + p")
    tax_str = locator.inner_text().strip()
    m = re.search(r"([\d,]+)", tax_str)
    if not m:
        raise FetchError(f"Could not parse tax from '{tax_str}'")
    val = float(m.group(1).replace(",", ""))
    return json.dumps({"wages": wages, "1100": val}).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"1100": float(d["1100"])}


def snap(x):
    return int(round(x / 50000.0)) * 50000


def run(case):
    wages = snap(float(case.get("wages", 0) or 0))
    key = {"wages": wages, "year": 2025}
    return cached(ID, key, lambda: _fetch_one(wages), _parse, ext="json")
