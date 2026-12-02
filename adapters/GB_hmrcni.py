"""United Kingdom: HMRC Employee & Employer National Insurance Calculator (2026 to 2027).
Guidance: https://www.gov.uk/guidance/work-out-an-employees-national-insurance-contributions
Calculator: https://www.tax.service.gov.uk/guidance/work-out-employer-employee-national-insurance-contributions
Computes Class 1 employee NICs (2100) and Secondary Class 1 employer NICs (2200) on monthly pay x 12
for NIC Categories A (standard age 21-65), M (under 21), and C (State Pension age >=66)."""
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "GB_hmrcni"
BASE = "https://www.tax.service.gov.uk/guidance/work-out-employer-employee-national-insurance-contributions"
URL = BASE
HOST = net.host_of(URL)

META = {
    "id": ID,
    "country": "UK",
    "tax": "HMRC employee National Insurance calculator",
    "tax_year": "2026 to 2027",
    "model_year": 2026,
    "kind": "html-form",
    "url": URL,
    "currency": "GBP",
    "headings": {
        "2100": "Employee’s NICs due (monthly x 12)",
        "2200": "Employer’s NICs due (monthly x 12)",
    },
    "families": [
        {"name": "single", "case": {"age": 40}, "income_key": "wages"},
    ],
    "range": [4800, 120000],
    "step": 1200,
    "note": "Monthly pay period (annual wages / 12, results x 12); Cat A (21<=age<66), Cat M (age<21), Cat C (age>=66).",
}

INPUTS = {
    "how-much-is-employee-paid": "wages",
    "employee-category-letter": "age",
}


def snap(x):
    return float(int(round(float(x) / 12.0)) * 12)


_PW = None
_BROWSER = None
_CTX = None
_PAGE = None


def _close():
    global _PW, _BROWSER, _CTX, _PAGE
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
    _PAGE = None
    _CTX = None
    _BROWSER = None
    _PW = None


atexit.register(_close)


def _get_page():
    global _PW, _BROWSER, _CTX, _PAGE
    if _PAGE is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
        _CTX = _BROWSER.new_context(user_agent="Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)")
        _PAGE = _CTX.new_page()
    return _PAGE


def _wait_turn():
    why = net.blocked(URL)
    if why:
        raise Refused(f"{HOST}: {why}")
    fd = net._wait_turn(HOST)
    fcntl.flock(fd, fcntl.LOCK_UN)
    os.close(fd)


def _check_refused(page, resp):
    st = resp.status if resp is not None else 200
    low = page.content()[:4000].lower()
    if st in (401, 403, 429) or "cf-challenge" in low:
        net._dead.add(HOST)
        net._log_refusal(page.url, f"HTTP {st} / challenge page")
        raise Refused(f"{HOST} answered {st}")


def _parse_gbp(s):
    m = re.search(r"-?£?\s*([\d,]+(?:\.\d+)?)", s.replace("\u00a0", " "))
    return float(m.group(1).replace(",", "")) if m else 0.0


def _eval_once(req, monthly_pay, cat):
    page = _get_page()
    _wait_turn()
    resp = page.goto(BASE + "/session-restart", wait_until="domcontentloaded", timeout=25000)
    _check_refused(page, resp)
    if "how-often-is-employee-paid" not in page.url:
        _wait_turn()
        resp = page.goto(BASE, wait_until="domcontentloaded", timeout=25000)
        _check_refused(page, resp)

    page.locator("#how-often-is-employee-paid-3").check()
    _wait_turn()
    page.locator("form button.govuk-button").click()
    page.wait_for_load_state("domcontentloaded", timeout=25000)
    _check_refused(page, None)

    pay_str = f"{monthly_pay:.2f}".rstrip("0").rstrip(".")
    page.fill("#how-much-is-employee-paid-0", pay_str)
    _wait_turn()
    page.locator("form button.govuk-button").click()
    page.wait_for_load_state("domcontentloaded", timeout=25000)
    _check_refused(page, None)

    page.fill("#employee-category-letter-0", cat)
    _wait_turn()
    page.locator("form button.govuk-button").click()
    page.wait_for_load_state("domcontentloaded", timeout=25000)
    _check_refused(page, None)

    _wait_turn()
    resp2 = page.goto(BASE + "/outcome/your-national-insurance-contribution-result", wait_until="domcontentloaded", timeout=25000)
    _check_refused(page, resp2)

    rows = page.locator("table.govuk-table tbody tr")
    n = rows.count()
    body_txt = page.locator("#content, main").first.inner_text()
    if n == 0 and "no national insurance contributions are due" not in body_txt.lower():
        raise FetchError(f"{ID}: no govuk-table result rows at {page.url}")

    items = {}
    emp_ni_m = 0.0
    er_ni_m = 0.0
    for i in range(n):
        tr = rows.nth(i)
        k = re.sub(r"\s+", " ", tr.locator("th").inner_text()).strip()
        v = _parse_gbp(tr.locator("td").inner_text())
        items[k] = v
        kl = k.lower()
        if "employee" in kl and "nic" in kl:
            emp_ni_m = v
        elif "employer" in kl and "nic" in kl:
            er_ni_m = v

    out = {
        "inputs": req,
        "monthly_items": items,
        "employee_ni_2100": round(emp_ni_m * 12.0, 2),
        "employer_ni_2200": round(er_ni_m * 12.0, 2),
    }
    return json.dumps(out, ensure_ascii=False).encode("utf-8")


def _category_for_age(age):
    if age >= 66:
        return "C"
    if age < 21:
        return "M"
    return "A"


def run(case):
    age = int(case.get("age", 40))
    cat = _category_for_age(age)
    wages = round(float(case.get("wages", 0.0)), 2)
    monthly_pay = round(wages / 12.0, 2)
    req = {
        "tax_year": "2026 to 2027",
        "period": "monthly",
        "monthly_pay": monthly_pay,
        "category": cat,
    }

    def get():
        if monthly_pay <= 0:
            return json.dumps({
                "inputs": req,
                "monthly_items": {},
                "employee_ni_2100": 0.0,
                "employer_ni_2200": 0.0,
            }).encode("utf-8")
        if getattr(net, "NONET", False):
            raise FetchError("offline (--no-net)")
        last_err = None
        for _ in range(2):
            try:
                return _eval_once(req, monthly_pay, cat)
            except Refused:
                raise
            except Exception as e:
                last_err = e
                _close()
        raise FetchError(f"{ID}: {last_err}")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {
            "2100": float(d["employee_ni_2100"]),
            "2200": float(d["employer_ni_2200"]),
        }

    return cached(ID, req, get, parse)
