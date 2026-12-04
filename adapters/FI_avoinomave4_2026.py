"""Finland: Tax Administration (Verohallinto / Vero Skatt) Car Tax Calculator (Autoverolaskuri).
URL: https://avoinomavero.vero.fi/?Language=FIN&Link=CarTaxSimpleCalculator (kind js-app).
Case kind: vehicle (OECD 5200 Autovero).
Calculates vehicle tax (autovero) under the Autoverolaki (777/2020) based on dutiable taxable value
and CO2 emissions (WLTP table / NEDC table).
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
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "FI_avoinomave4_2026"
URL = "https://avoinomavero.vero.fi/?Language=FIN&Link=CarTaxSimpleCalculator"
SKIP_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".ico", ".mp4")

_PW = None
_BROWSER = None
_CTX = None
_PAGE = None
_LAST_TS = 0.0


def _teardown():
    global _PAGE, _CTX, _BROWSER, _PW
    try:
        if _PAGE:
            _PAGE.close()
    except Exception:
        pass
    try:
        if _CTX:
            _CTX.close()
    except Exception:
        pass
    try:
        if _BROWSER:
            _BROWSER.close()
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


META = {
    "id": ID,
    "country": "FI",
    "tax": "Finland car tax (autovero), Vero Skatt Avoin OmaVero",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "case_kind": "vehicle",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "5200": "Autovero (#Dn-g1)",
    },
    "range": (5000, 100000),
    "step": 1000,
    "snap": snap,
    "families": [
        {
            "name": "passenger_car_wltp_120g",
            "income_key": "value",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "co2GKm": 120,
                "fuel": "petrol",
                "firstRegYear": 2026,
                "registeredThisYear": True,
            },
        },
        {
            "name": "passenger_car_wltp_150g",
            "income_key": "value",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "co2GKm": 150,
                "fuel": "petrol",
                "firstRegYear": 2026,
                "registeredThisYear": True,
            },
        },
        {
            "name": "passenger_car_wltp_90g",
            "income_key": "value",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "co2GKm": 90,
                "fuel": "petrol",
                "firstRegYear": 2026,
                "registeredThisYear": True,
            },
        },
    ],
}

INPUTS = {
    "Dn-a": "value",
    "Dn-o": "co2GKm",
}


def run(case):
    val = snap(case.get("value", case.get("price", case.get("listPrice", 0))))
    co2 = int(case.get("co2GKm", 120))
    reg_date = case.get("firstRegDate", "01.01.2026")
    if "-" in reg_date:
        p = reg_date.split("-")
        if len(p) == 3:
            reg_date = f"{p[2]}.{p[1]}.{p[0]}"

    key = {
        "value": val,
        "co2GKm": co2,
        "reg_date": reg_date,
        "vehicleKind": "car",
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

        # 1. Select Henkilöauto (passenger car)
        page.click("input#Dn-9 + button")
        page.locator("ul.ui-autocomplete:visible li", has_text="Henkilöauto").click()

        # 2. Price / dutiable value
        page.fill("#Dn-a", str(val))

        # 3. Registration date
        page.fill("#Dn-d", reg_date)

        # 4. Electric or hydrogen -> Ei (No)
        page.click("label[for='Dn-j_1']")

        # 5. CO2 calculation basis -> WLTP
        page.click("input#Dn-n + button")
        page.locator("ul.ui-autocomplete:visible li", has_text="WLTP").click()

        # 6. CO2 emissions
        page.fill("#Dn-o", str(co2))

        # 7. Next / Seuraava
        page.click("#action_7")

        # 8. Wait for result
        page.wait_for_selector("#Dn-g1", timeout=10000)
        raw_res = page.input_value("#Dn-g1")
        if not raw_res:
            raise FetchError("Empty result in #Dn-g1")
        return json.dumps({"value": val, "co2": co2, "result": raw_res}).encode("utf-8")

    def parse(b):
        d = json.loads(b)
        raw_val = d.get("result", "")
        clean = re.sub(r"[^\d,]", "", raw_val).replace(",", ".")
        if not clean:
            raise FetchError(f"Cannot parse autovero from: {raw_val}")
        return {"5200": float(clean)}

    return cached(ID, key, get, parse)
