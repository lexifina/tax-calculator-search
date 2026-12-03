"""Australia / Tasmania: Tasmanian Revenue Online (TRO) Motor Vehicle Duty Calculator.
URL: https://www.tro.tas.gov.au/Home/CalculatorMotorVehicleDuty (kind js-app).
Case kind: vehicle (OECD 5200 Motor Vehicle Duty).
Calculates motor vehicle transfer duty under the Duties Act 2001 (Tasmania).
Passenger vehicle rates:
- <= $600: $20 minimum duty
- $601 - $35,000: $3.00 per $100 or part thereof (3%)
- $35,001 - $40,000: $1,050 + $11.00 per $100 or part thereof over $35,000
- Over $40,000: $4.00 per $100 or part thereof (4%)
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

ID = "AU_trocalculator3"
URL = "https://www.tro.tas.gov.au/Home/CalculatorMotorVehicleDuty"
SKIP_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".ico", ".mp4")

META = {
    "id": ID,
    "country": "AU",
    "tax": "Tasmania motor vehicle duty, Tasmanian Revenue Online",
    "tax_year": "2025",
    "model_year": 2026,
    "kind": "js-app",
    "case_kind": "vehicle",
    "url": URL,
    "currency": "AUD",
    "headings": {
        "5200": "Motor vehicle transfer duty, AUD (#VehicleResult)",
    },
    "families": [
        {
            "name": "passenger_car",
            "income_key": "value",
            "case": {
                "kind": "vehicle",
                "vehicleKind": "car",
                "region": "TAS",
                "registeredThisYear": True,
            },
        },
    ],
    "range": [500, 100000],
    "step": 1000,
    "edges": [600, 35000, 40000],
    "law_urls": [
        "https://www.legislation.tas.gov.au/view/html/inforce/current/act-2001-015",
        "https://www.tro.tas.gov.au/rates-and-calculators/motor-vehicle-duty-rates",
    ],
    "law_keywords": ["Duties Act 2001", "motor vehicle duty", "dutiable value", "Tasmanian Revenue Online"],
}

INPUTS = {
    "Vehicle (dutiable value, AUD)": "value (assets[].value or price)",
    "VehicleType": "Passenger (default for vehicleKind == 'car')",
    "vehicleFleetDiscount": "N (default)",
}

_PW = None
_BROWSER = None
_CTX = None
_PAGE = None
_LAST_TS = 0.0


def _close_pw():
    global _PW, _BROWSER, _CTX, _PAGE
    for obj in (_CTX, _BROWSER):
        try:
            if obj is not None:
                obj.close()
        except Exception:
            pass
    try:
        if _PW is not None:
            _PW.stop()
    except Exception:
        pass
    _PW = _BROWSER = _CTX = _PAGE = None


atexit.register(_close_pw)


def _wait():
    global _LAST_TS
    wait = 2.05 - (time.monotonic() - _LAST_TS)
    if wait > 0:
        time.sleep(wait)
    _LAST_TS = time.monotonic()


def _route_filter(route):
    u = route.request.url
    low = u.lower().split("?", 1)[0]
    if "tro.tas.gov.au" not in u or any(low.endswith(ext) for ext in SKIP_EXTS):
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
    _CTX = _BROWSER.new_context(locale="en-AU", viewport={"width": 1280, "height": 900})
    _PAGE = _CTX.new_page()
    _PAGE.route("**/*", _route_filter)
    resp = _PAGE.goto(URL, wait_until="domcontentloaded", timeout=30000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f"{URL}: HTTP {resp.status}")
    txt = (_PAGE.content() or "").lower()
    for m in ("cf-turnstile", "verify you are human"):
        if m in txt:
            raise Refused(f"{URL}: challenge marker {m}")
    _PAGE.wait_for_selector("#Vehicle", timeout=15000)
    _PAGE.wait_for_selector("#bVehicle", timeout=15000)
    return _PAGE


def snap(x):
    return max(0, int(round(float(x))))


def run(case):
    val = snap(case.get("value", case.get("price", case.get("listPrice", 0))))
    vehicle_type = "Passenger"
    fleet_discount = "N"

    key = {
        "value": val,
        "vehicleType": vehicle_type,
        "fleetDiscount": fleet_discount,
    }

    def get():
        if net.NONET:
            raise FetchError("offline (--no-net)")
        page = _ensure_page()
        page.fill("#Vehicle", str(val))
        page.check(f"input[name=VehicleType][value={vehicle_type}]")
        page.check(f"input[name=vehicleFleetDiscount][value={fleet_discount}]")
        page.click("#bVehicle")
        time.sleep(0.05)
        raw_res = page.input_value("#VehicleResult")
        if not raw_res:
            raise FetchError("Empty result in #VehicleResult")
        return json.dumps({"value": val, "result": raw_res}).encode("utf-8")

    def parse(b):
        d = json.loads(b)
        raw_val = d.get("result", "")
        clean = re.sub(r"[^\d.]", "", raw_val)
        if not clean:
            raise FetchError(f"Cannot parse duty value from: {raw_val}")
        return {"5200": float(clean)}

    return cached(ID, key, get, parse)
