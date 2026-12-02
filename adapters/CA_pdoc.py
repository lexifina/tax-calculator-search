"""Canada: CRA Payroll Deductions Online Calculator (PDOC), 2025, Ontario.
Calls the official CRA PDOC REST API (apps.cra-arc.gc.ca/ebci/rhpd/rest/api/ext/priv/calculator/SALARY/calculate)
with session XSRF token, respecting net.py politeness and caching."""
import http.cookiejar, json, os, sys, urllib.error, urllib.request, uuid

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _base import cached
import net
from net import FetchError, Refused

ID = "CA_pdoc"
HOST = "apps.cra-arc.gc.ca"
BASE = "https://apps.cra-arc.gc.ca/ebci/rhpd"
ENTRY_URL = BASE + "/beta/entry/en"
NOOP_URL = BASE + "/rest/api/ext/priv/log/noop"
CODES_URL = BASE + "/rest/api/ext/priv/calculator/SALARY/calculateClaimCodes"
CALC_URL = BASE + "/rest/api/ext/priv/calculator/SALARY/calculate"

META = {
    "id": ID,
    "country": "CA",
    "tax": "CRA Payroll Deductions Online Calculator (federal + Ontario income tax)",
    "tax_year": "2025",
    "model_year": 2025,
    "url": ENTRY_URL,
    "kind": "json-api",
    "currency": "CAD",
    "headings": {
        "1100": "totalTaxDeductions * 12 (Federal + Ontario provincial income tax deduction, annualised from 12 monthly pay periods, 2025)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 45}},
    ],
    "range": [12000, 300000],
    "step": 12,
    "edges": [16129, 52886, 57375, 105775, 114750, 150000, 177882, 220000, 253414],
}

INPUTS = {
    "incomeAmount": "wages / 12 (monthly salary in CAD for MONTHLY_12PP)",
    "jurisdiction": "ONTARIO (matches model default province)",
    "datePaid": "2025-06-15T12:00:00.000Z (2025 tax year)",
    "td1ClaimAmountFed": "federalBasicPersonalAmount from calculateClaimCodes (16129 CAD for 2025)",
    "td1ClaimAmountProv": "provincialTerritoryBasicPersonalAmount from calculateClaimCodes (12747 CAD for Ontario 2025)",
}

_SESSION = None


def snap(x):
    return max(0, int(round(float(x) / 12.0)) * 12)


def _strip_xssi(text):
    if text.startswith(")]}\x27,"):
        return text[5:].lstrip()
    return text


def _polite_open(op, req_or_url):
    if net.NONET:
        raise FetchError("no-net: cached responses only")
    url = req_or_url.full_url if isinstance(req_or_url, urllib.request.Request) else req_or_url
    why = net.blocked(url)
    if why:
        raise Refused("%s: %s" % (HOST, why))
    fd = net._wait_turn(HOST)
    try:
        try:
            with op.open(req_or_url, timeout=35) as r:
                st, body = r.status, r.read(2_000_000)
        except urllib.error.HTTPError as e:
            st, body = e.code, e.read(200_000)
        except Exception as e:
            raise FetchError("%s: %s" % (HOST, e))
    finally:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    if st in (401, 403, 429):
        net._dead.add(HOST)
        net._log_refusal(url, "HTTP %s" % st)
        raise Refused("%s answered %s" % (HOST, st))
    if st != 200:
        raise FetchError("%s returned HTTP %s" % (HOST, st))
    return body.decode("utf-8", errors="replace")


def _get_session():
    global _SESSION
    if _SESSION is not None:
        return _SESSION
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    op.addheaders = [("User-Agent", "Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)")]
    cid = str(uuid.uuid4())
    _polite_open(op, ENTRY_URL)
    req0 = urllib.request.Request(
        NOOP_URL,
        data=b"{}",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "rccr-client-id": cid,
            "Referer": ENTRY_URL,
        },
    )
    _polite_open(op, req0)
    xsrf = next((c.value for c in cj if c.name.upper() == "XSRF-TOKEN"), "")
    if not xsrf:
        raise FetchError("missing XSRF-TOKEN cookie from CRA PDOC")
    # Query official 2025 Ontario basic personal amounts
    codes_payload = {
        "cppEqualizationFlag": False,
        "clergyFlag": "FALSE",
        "calculationType": "SALARY",
        "td1ClaimAmountFed": None,
        "td1ClaimAmountProv": None,
        "quebecTaxableBenefitsFlag": False,
        "quebecTaxableBenefits": None,
        "jurisdiction": "ONTARIO",
        "payPeriodFrequency": "MONTHLY_12PP",
        "datePaid": "2025-06-15T12:00:00.000Z",
        "incomeAmount": 5000,
        "salaryType": "NO_BONUS_PAY_NO_RETROACTIVE_PAY",
    }
    req_c = urllib.request.Request(
        CODES_URL,
        data=json.dumps(codes_payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "rccr-client-id": cid,
            "x-xsrf-token": xsrf,
            "Referer": BASE + "/beta/step2",
        },
    )
    cd = json.loads(_strip_xssi(_polite_open(op, req_c)))
    fed_bpa = float(cd["federalBasicPersonalAmount"])
    prov_bpa = float(cd["provincialTerritoryBasicPersonalAmount"])
    _SESSION = (op, cid, xsrf, fed_bpa, prov_bpa)
    return _SESSION


def _fetch_calc(inp):
    op, cid, xsrf, fed_bpa, prov_bpa = _get_session()
    payload = {
        "cppEqualizationFlag": False,
        "clergyFlag": "FALSE",
        "calculationType": "SALARY",
        "td1ClaimAmountFed": fed_bpa,
        "td1ClaimAmountProv": prov_bpa,
        "quebecTaxableBenefitsFlag": False,
        "quebecTaxableBenefits": None,
        "jurisdiction": inp["jurisdiction"],
        "payPeriodFrequency": "MONTHLY_12PP",
        "datePaid": inp["datePaid"],
        "incomeAmount": inp["incomeAmount"],
        "salaryType": "NO_BONUS_PAY_NO_RETROACTIVE_PAY",
        "td1ClaimCodeType": "CLAIM_AMOUNT_TD1",
        "cppContributionOption": "DOES_NOT_REACH_MAX",
        "eiContributionOption": "DOES_NOT_REACH_MAX",
        "eiRate": 1.4,
        "numberPensionableMonths": 12,
    }
    req = urllib.request.Request(
        CALC_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "rccr-client-id": cid,
            "x-xsrf-token": xsrf,
            "Referer": BASE + "/beta/step3",
        },
    )
    txt = _strip_xssi(_polite_open(op, req))
    return txt.encode("utf-8")


def _parse_calc(raw):
    data = json.loads(raw.decode("utf-8"))
    tot_tax = float(data["totalTaxDeductions"])
    return {"1100": round(tot_tax * 12.0, 2)}


def run(case):
    wages = snap(case.get("wages", 0))
    monthly = round(wages / 12.0, 2)
    inp = {
        "jurisdiction": "ONTARIO",
        "datePaid": "2025-06-15T12:00:00.000Z",
        "incomeAmount": monthly,
    }
    return cached(ID, inp, lambda: _fetch_calc(inp), _parse_calc, ext="json")
