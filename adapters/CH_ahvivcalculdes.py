"""Switzerland: Informationsstelle AHV/IV Modules de calcul - Calcul des cotisations des employeurs.
Computes social security contributions: AVS/AI/APG (5.3% employee) and AC (1.1% employee),
reported as Part employé (OECD 2100).
URL: https://www.ahv-iv.ch/fr/Assurances-sociales/Assurance-vieillesse-et-survivants-AVS/Modules-de-calcul/Calcul-des-cotisations-des-employeurs
Evaluated in headless Chromium via Playwright (AngularJS single-page app)."""
import atexit, fcntl, json, os, re, sys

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

ID = "CH_ahvivcalculdes"
URL = "https://www.ahv-iv.ch/fr/Assurances-sociales/Assurance-vieillesse-et-survivants-AVS/Modules-de-calcul/Calcul-des-cotisations-des-employeurs"
HOST = net.host_of(URL)

META = {
    "id": ID,
    "country": "CH",
    "tax": "social security contributions",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "CHF",
    "headings": {
        "2100": "Part employé (AVS/AI/APG 5,3 % + AC 1,1 % = 6,4 %)",
    },
    "families": [
        {
            "name": "single",
            "income_key": "wages",
            "range": [10000, 140000],
            "step": 5000,
            "case": {"age": 40, "married": False, "children": []},
        },
        {
            "name": "married",
            "income_key": "wages",
            "range": [10000, 140000],
            "step": 5000,
            "case": {"age": 40, "married": True, "children": [8]},
        },
    ],
    "range": [10000, 140000],
    "step": 5000,
    "edges": [148200],
    "law_urls": [
        "https://www.fedlex.admin.ch/eli/cc/63/837_843_843/fr",
    ],
    "law_keywords": ["AVS", "AI", "APG", "AC", "cotisations paritaires"],
}

INPUTS = {
    "Lohnsumme_Value": "wages",
    "Beitragsjahr_Value": "2026 (fixed)",
    "Kanton_Value": "Zurich (fixed)",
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
    ctx = browser.new_context(locale="fr-CH")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_selector("input[ng-model=\"vm.Data.Lohnsumme_Value\"]", timeout=15000)
    page.select_option("select[ng-model=\"vm.Data.Beitragsjahr_Value\"]", label="2026")
    page.select_option("select[ng-model=\"vm.Data.Kanton_Value\"]", label="Zurich")
    _STATE["pw"] = pw
    _STATE["browser"] = browser
    _STATE["page"] = page
    return page


def _fetch_one(amount):
    if amount <= 0:
        return json.dumps({"wages": 0, "2100": 0.0}).encode("utf-8")
    fd = net._wait_turn(HOST)
    try:
        page = _get_page()
        inp = page.locator("input[ng-model=\"vm.Data.Lohnsumme_Value\"]")
        inp.fill(str(amount))
        page.locator("button:has-text(\"Calculer\"), input[value=\"Calculer\"], a:has-text(\"Calculer\")").first.click()
        page.wait_for_timeout(100)
        text = page.inner_text("body")
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)

    m = re.search(r"Part employ[ée]\s+([\d\x27\u2019,.]+)", text)
    if not m:
        raise FetchError(f"Part employé not found in page for amount {amount}")
    val_str = m.group(1).replace("'", "").replace("\u2019", "").replace(",", "")
    val = round(float(val_str), 2)
    return json.dumps({"wages": amount, "2100": val}).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    return {"2100": float(d["2100"])}


def snap(x):
    return int(round(x / 1000.0)) * 1000


def run(case):
    amount = snap(float(case.get("wages", 0) or 0))
    key = {"wages": amount, "year": 2026, "canton": "ZH"}
    return cached(ID, key, lambda: _fetch_one(amount), _parse, ext="json")
