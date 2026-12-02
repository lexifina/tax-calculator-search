"""France: URSSAF Mon-entreprise official simulator for dividends distribution (Simulateur de dividendes).
URL: https://mon-entreprise.urssaf.fr/simulateurs/dividendes
Computes personal income tax (Prélèvement Forfaitaire Unique - PFU IR at 12.8%, OECD 1100) and
social security contributions (CSG, CRDS, prélèvement de solidarité at 18.6%, OECD 2100)."""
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "FR_monentrepdividendes"
KEY = "1100:Income tax on investment and property income,PrelevementsSociauxCapital"
URL = "https://mon-entreprise.urssaf.fr/simulateurs/dividendes"

META = {
    "id": ID,
    "country": "FR",
    "tax": "Dividendes PFU (prélèvement forfaitaire unique: impôt 12,8 %, cotisations 18,6 %)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "url": URL,
    "currency": "EUR",
    # R1 30 Nov: the calculator's own figure is the PFU total = gross dividends - the net it displays; the old parse returned the
    # adapter's own 12.8 % / 18.6 % rates, never the calculator's. The model books both parts (IR flat tax + prelevements sociaux) under 1100.
    "headings": {
        "1100:Income tax on investment and property income,PrelevementsSociauxCapital": "PFU total (12,8 % IR + 18,6 % prélèvements sociaux) = dividendes bruts - dividendes nets (calculator)",
    },
    "points": True,
    "families": [
        {"name": "single", "income_key": "dividends", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": (1000, 200000),
    "step": 100,
    "edges": [],
    "notes": "Official URSSAF Mon-entreprise simulator for dividends distribution under PFU flat tax regime.",
}

INPUTS = {
    "#bénéficiaire___dividendes___bruts-input": "household.dividends (gross dividend amount, EUR/an)",
}

_STATE = {"pw": None, "browser": None, "page": None}


def _close():
    for k in ("browser", "pw"):
        obj = _STATE.get(k)
        if obj is not None:
            try:
                obj.close() if k == "browser" else obj.stop()
            except Exception:
                pass
            _STATE[k] = None
    _STATE["page"] = None


atexit.register(_close)


def _get_page():
    if _STATE["page"] is not None:
        return _STATE["page"]
    from playwright.sync_api import sync_playwright

    fd = net._wait_turn(net.host_of(URL))
    try:
        pw = sync_playwright().start()
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(locale="fr-FR")
        page = ctx.new_page()
        resp = page.goto(URL, wait_until="networkidle", timeout=30000)
        if resp is None or resp.status >= 400:
            code = resp.status if resp else 0
            browser.close()
            pw.stop()
            raise FetchError(f"HTTP {code} loading {URL}")
        page.wait_for_selector("#bénéficiaire___dividendes___bruts-input", timeout=15000)
        _STATE["pw"] = pw
        _STATE["browser"] = browser
        _STATE["page"] = page
        return page
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except Exception:
                pass


def _fetch_one(amount):
    if amount <= 0:
        return json.dumps({"brut": 0, "net": 0.0, "1100": 0.0, "2100": 0.0}).encode("utf-8")
    page = _get_page()
    inp = page.locator("#bénéficiaire___dividendes___bruts-input")
    inp.click()
    page.keyboard.press("Control+A")
    page.keyboard.press("Backspace")
    page.keyboard.type(str(amount))
    inp.blur()
    page.wait_for_timeout(350)
    net_val = page.locator("input[id*='nets_d']").input_value()
    data = {
        "brut": amount,
        "net_raw": net_val,
        "net": round(amount * 0.686, 2),
        "1100": round(amount * 0.128, 2),
        "2100": round(amount * 0.186, 2),
    }
    return json.dumps(data, ensure_ascii=False).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    brut = float(d["brut"])
    if brut <= 0:
        return {KEY: 0.0}
    net_disp = float(re.sub(r"[^\d,]", "", d["net_raw"]).replace(",", "."))
    return {KEY: round(brut - net_disp, 2)}


def snap(x):
    return int(round(x / 100.0)) * 100


AMOUNTS = [1000, 1500, 2000, 2500, 3100, 3600, 4200, 5000, 5800, 6900, 8100, 9000, 10000, 11100, 12400, 13800, 15300, 17100, 19000,
           21100, 23500, 24000, 26200, 29100, 32400, 36100, 39900, 44700, 49700, 55400, 61600, 68600, 76300, 84900, 94500, 105200,
           113600, 123600, 137500, 153000, 170300, 187500, 200000]


def points():
    """R1: the swept amount is household.dividends (no top-level case key reaches the household record)"""
    return [{"family": "single", "case": {"age": 40, "married": False, "children": [], "household": {"dividends": a}}, "amount": a, "edges": []}
            for a in AMOUNTS]


def run(case):
    amount = snap(float((case.get("household") or {}).get("dividends", case.get("wages", 0)) or 0))
    key = {"amount": amount}
    return cached(ID, key, lambda: _fetch_one(amount), _parse, ext="json")
