"""Switzerland: Centro d'informazione AVS/AI Calcolo dei contributi per persone senza attività lucrativa.
Computes social security contributions: AVS/AI/IPG (OECD 2100) for non-employed persons based on pension and wealth.
URL: https://www.ahv-iv.ch/it/Assicurazioni-sociali/Assicurazione-vecchiaia-e-superstiti-AVS/Ausilio-per-il-calcolo/Calcolo-dei-contributi-per-persone-senza-attività-lucrativa
Evaluated in headless Chromium via Playwright (AngularJS single-page app)."""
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

ID = "CH_ahvivcalcolode3"
URL = "https://www.ahv-iv.ch/it/Assicurazioni-sociali/Assicurazione-vecchiaia-e-superstiti-AVS/Ausilio-per-il-calcolo/Calcolo-dei-contributi-per-persone-senza-attivit%C3%A0-lucrativa"

META = {
    "id": ID,
    "country": "CH",
    "tax": "Calcolo dei contributi per persone senza attività lucrativa (AVS/AI/IPG)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "CHF",
    "headings": {
        "2100": "AVS/AI/IPG-Contribuzione",
    },
    "families": [
        {
            "name": "single",
            "income_key": "pension",
            "range": [1200, 120000],
            "step": 6000,
            "case": {"age": 45, "married": False, "children": []},
        },
    ],
    "range": [1200, 120000],
    "step": 6000,
    "edges": [0],
}

INPUTS = {
    "Renteneinkommen_Value": "pension / 12 (monthly CHF)",
    "Vermoegen_Value": "0 (fixed CHF)",
    "Beitragsjahr_Value": "2026 (fixed)",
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
    ctx = browser.new_context(locale="it-CH")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_selector("input[ng-model=\"vm.Data.Renteneinkommen_Value\"]", timeout=15000)
    page.select_option("select[ng-model=\"vm.Data.Beitragsjahr_Value\"]", label="2026")
    page.locator("input[ng-model=\"vm.Data.Vermoegen_Value\"]").fill("0")
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(pension_monthly):
    page = _get_page()
    inp = page.locator("input[ng-model=\"vm.Data.Renteneinkommen_Value\"]")
    inp.fill(str(pension_monthly))
    page.click("text=Calcolare")
    page.wait_for_timeout(100)
    text = page.inner_text("body")
    m = re.search(r"AVS/AI/IPG-Contribuzione\s+([\d',.]+)", text)
    if not m:
        raise FetchError(f"AVS/AI/IPG-Contribuzione not found in page for monthly pension {pension_monthly}")
    val_str = m.group(1).replace("'", "").replace(",", "")
    val = round(float(val_str), 2)
    return json.dumps({"pension": pension_monthly * 12, "2100": val}).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"2100": float(d["2100"])}


def snap(x):
    return int(round(x / 1200.0)) * 1200


def run(case):
    pension = snap(float(case.get("pension", 0) or 0))
    monthly = pension // 12
    key = {"pension": pension, "monthly": monthly, "year": 2026, "wealth": 0}
    return cached(ID, key, lambda: _fetch_one(monthly), _parse, ext="json")
