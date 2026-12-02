"""Singapore: Central Provident Fund (CPF) Board Contribution Calculator (Employer view, 2025).
URL: https://www.cpf.gov.sg/employer/tools-and-services/calculators/cpf-contribution-calculator (kind js-app).
Computes monthly employee and employer CPF contributions for Singapore Citizens (private sector,
Ordinary Wages) and annualises x 12. Uses the calculator page's same-origin JSON endpoint via
headless Chromium with 2 s/host politeness."""
import atexit, json, os, sys, time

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

ID = "SG_flcpfgovsg0"
URL = "https://www.cpf.gov.sg/employer/tools-and-services/calculators/cpf-contribution-calculator"
API_PATH = "/employer/tools-and-services/calculators/cpf-contribution-calculator/_jcr_content.contributionCalculator.json"

META = {
    "id": ID,
    "country": "SG",
    "tax": "CPF Board employee & employer social security contributions (Ordinary Wages)",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "js-app",
    "url": URL,
    "currency": "SGD",
    "headings": {
        "2100": "contributionPayableResponseData.employeeTotalContributionAmount * 12",
        "2200": "(totalContributionAmount - employeeTotalContributionAmount) * 12",
    },
    "families": [
        {"name": "single_35", "case": {"age": 35}, "income_key": "wages"},
        {"name": "single_58", "case": {"age": 58}, "income_key": "wages"},
        {"name": "single_62", "case": {"age": 62}, "income_key": "wages"},
        {"name": "single_67", "case": {"age": 67}, "income_key": "wages"},
    ],
    "range": (6000, 144000),
    "step": 120,
    "edges": [6000, 9000, 88800, 96000],
}

INPUTS = {
    "ordinaryWage": "wages / 12 (monthly Ordinary Wages in SGD)",
    "additionalWage": "0 (fixed)",
    "dateOfBirth": "(2025 - age)-01-01",
    "monthPaid": "2025-06 (fixed; 2025 OW ceiling SGD 7,400/mo)",
    "citizenshipTypeCode": "CTZ (Singapore Citizen)",
    "allocationTypeCode": "PTE (Private sector)",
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
    _CTX = _BROWSER.new_context(locale="en-SG", viewport={"width": 1280, "height": 900})
    _PAGE = _CTX.new_page()
    resp = _PAGE.goto(URL, wait_until="networkidle", timeout=30000)
    if resp is not None and resp.status in (401, 403, 429):
        raise Refused(f"{URL}: HTTP {resp.status}")
    txt = (_PAGE.content() or "").lower()
    for m in ("cf-turnstile", "verify you are human"):
        if m in txt:
            raise Refused(f"{URL}: challenge marker {m}")
    return _PAGE


def snap(x):
    return max(0, int(round(float(x) / 120.0)) * 120)


def run(case):
    age = int(case.get("age", 35))
    wages = snap(case.get("wages", 0))
    ow = wages // 12
    dob = f"{2025 - age:04d}-01-01"
    payload = {
        "monthPaid": "2025-06",
        "dateOfBirth": dob,
        "allocationTypeCode": "PTE",
        "employerContributionCode": "",
        "employeeContributionCode": "",
        "citizenshipTypeCode": "CTZ",
        "yearOfSingaporePermanentResidentCode": "",
        "ordinaryWage": str(ow),
        "additionalWage": "0",
        "calculatorData": "contributionCalculatorPayable",
    }

    def get():
        if getattr(net, "NONET", False):
            raise FetchError("offline (--no-net)")
        page = _ensure_page()
        _wait()
        res = page.evaluate(
            """async ([p, body]) => {
                const r = await fetch(p, {
                    method: "POST",
                    credentials: "same-origin",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify(body),
                });
                return {status: r.status, text: await r.text()};
            }""",
            [API_PATH, payload],
        )
        st = res["status"]
        if st in (401, 403, 429):
            raise Refused(f"{API_PATH}: HTTP {st}")
        if st != 200:
            raise FetchError(f"{ID}: HTTP {st}: {res['text'][:150]}")
        return res["text"].encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        cp = d["result"][0]["payload"]["contributionPayableResponseData"]
        emp = float(cp["employeeTotalContributionAmount"])
        tot = float(cp["totalContributionAmount"])
        er = round(tot - emp, 2)
        return {
            "2100": round(emp * 12.0, 2),
            "2200": round(er * 12.0, 2),
        }

    return cached(ID, payload, get, parse)
