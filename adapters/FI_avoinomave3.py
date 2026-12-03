"""Finland: Tax Administration (Verohallinto) Used Car Tax Calculator (Autoverolaskuri).
URL: https://avoinomavero.vero.fi/?Language=FIN&Link=CarTaxAdvancedCalculator (kind js-app).
Case kind: vehicle (OECD 5200 Autovero).
Computes used passenger car taxable value (yleinen myyntihinta) and autovero under
Autoverolaki (777/2020) s. 10 and Verotaulukko 1 A (WLTP CO2 emissions).
"""
import atexit, json, os, re, sys, time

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
import _fixed as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "FI_avoinomave3"
URL = "https://avoinomavero.vero.fi/?Language=FIN&Link=CarTaxAdvancedCalculator"
SKIP_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".ico", ".mp4")

_PW = None
_BROWSER = None
_CTX = None
_PAGE = None
_LAST_TS = 0.0


def _teardown():
    global _PAGE, _CTX, _BROWSER, _PW
    for obj in (_PAGE, _CTX, _BROWSER):
        try:
            if obj:
                obj.close()
        except Exception:
            pass
    try:
        if _PW:
            _PW.stop()
    except Exception:
        pass


atexit.register(_teardown)


def _wait():
    global _LAST_TS
    wait = 2.05 - (time.monotonic() - _LAST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_TS = time.monotonic()


def _route_filter(route):
    u = route.request.url
    low = u.lower().split("?", 1)[0]
    if "vero.fi" not in u or any(low.endswith(ext) for ext in SKIP_EXTS):
        route.abort()
    else:
        route.continue_()


def _ensure_page():
    global _PW, _BROWSER, _CTX, _PAGE
    if _PAGE is not None:
        return _PAGE
    reason = net.blocked(URL)
    if reason:
        raise Refused(f"{URL}: {reason}")
    _wait()
    from playwright.sync_api import sync_playwright

    _PW = sync_playwright().start()
    _BROWSER = _PW.chromium.launch(headless=True)
    _CTX = _BROWSER.new_context(locale="fi-FI", viewport={"width": 1280, "height": 900})
    _PAGE = _CTX.new_page()
    _PAGE.route("**/*", _route_filter)
    return _PAGE


def snap(x):
    return max(0, int(round(float(x))))


CO2_POINTS = [80, 90, 120, 150, 200]

META = {
    "id": ID,
    "country": "FI",
    "tax": "Finland used car tax (autovero), Vero Skatt Avoin OmaVero",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "case_kind": "vehicle",
    "url": URL,
    "currency": "EUR",
    "points": True,
    "headings": {
        "5200": "Autovero (#Dn-q4)",
    },
    "range": (0, 250),
    "step": 1,
    "snap": snap,
    "families": [
        {
            "name": "used_vw_golf_wltp",
            "income_key": "co2GKm",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "firstRegYear": 2022,
                "firstRegDate": "01.01.2022",
                "km": 50000,
                "fuel": "petrol",
                "value": 17309,
                "registeredThisYear": True,
            },
        },
    ],
}


def points():
    pts = []
    for co2 in CO2_POINTS:
        c = {
            "kind": "vehicle",
            "vehicleKind": "car",
            "firstRegYear": 2022,
            "firstRegDate": "01.01.2022",
            "km": 50000,
            "fuel": "petrol",
            "value": 17309,
            "co2GKm": co2,
            "registeredThisYear": True,
        }
        pts.append(F.pt("used_vw_golf_wltp", c, co2, {}, edges=(80, 90, 120, 150, 200)))
    return F.number(pts)


def run(case):
    co2 = int(case.get("co2GKm", 120))
    reg_date = case.get("firstRegDate", "01.01.2022")
    km = int(case.get("km", 50000))
    make = case.get("make", "VOLKSWAGEN")
    model_name = case.get("model", "GOLF")

    key = {
        "co2GKm": co2,
        "reg_date": reg_date,
        "km": km,
        "make": make,
        "model": model_name,
        "wltp": True,
    }

    def get():
        if net.NONET:
            raise FetchError("offline (--no-net)")
        _wait()
        page = _ensure_page()
        resp = page.goto(URL, wait_until="networkidle", timeout=30000)
        if resp is not None and resp.status in (401, 403, 429):
            raise Refused(f"{URL}: HTTP {resp.status}")
        txt = (page.content() or "").lower()
        for m in ("cf-turnstile", "verify you are human"):
            if m in txt:
                raise Refused(f"{URL}: challenge marker {m}")

        # Page 1: vehicle class, reg date, km, make, model
        page.click("input#Dn-g + button")
        page.locator("ul.ui-autocomplete:visible li", has_text="Henkilöauto").first.click()
        page.fill("#Dn-j", reg_date)
        page.fill("#Dn-n", str(km))
        page.click("input#Dn-q + button")
        page.locator("ul.ui-autocomplete:visible li", has_text=make).first.click()
        page.click("input#Dn-r + button")
        page.locator("ul.ui-autocomplete:visible li", has_text=model_name).first.click()
        page.click("#action_7")
        page.wait_for_load_state("networkidle")

        # Page 2: comparison vehicle + WLTP + CO2
        page.wait_for_selector("#i_Dn-h3-8", timeout=15000)
        page.click("#i_Dn-h3-8")
        page.click("input#Dn-74 + button")
        page.locator("ul.ui-autocomplete:visible li", has_text="WLTP").first.click()
        page.fill("#Dn-84", str(co2))
        page.click("#action_7")
        page.wait_for_load_state("networkidle")

        # Page 3: general selling price (#Dn-p4) and autovero (#Dn-q4)
        page.wait_for_selector("#Dn-q4", timeout=15000)
        raw_price = page.input_value("#Dn-p4")
        raw_tax = page.input_value("#Dn-q4")
        if not raw_tax:
            raise FetchError("Empty result in #Dn-q4")
        return json.dumps({
            "co2": co2,
            "reg_date": reg_date,
            "km": km,
            "make": make,
            "model": model_name,
            "selling_price": raw_price,
            "tax": raw_tax,
        }).encode("utf-8")

    def parse(b):
        d = json.loads(b)
        raw_val = d.get("tax", "")
        clean = re.sub(r"[^\d,]", "", raw_val).replace(",", ".")
        if not clean:
            raise FetchError(f"Cannot parse autovero from: {raw_val}")
        return {"5200": float(clean)}

    return cached(ID, key, get, parse)
