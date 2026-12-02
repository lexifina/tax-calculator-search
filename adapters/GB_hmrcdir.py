"""GB — HMRC Work out a director's National Insurance contributions (2026/27).

Multi-step HTML form wizard on www.tax.service.gov.uk:
  /guidance/work-out-directors-national-insurance-contributions/start/category-letter
Computes annual Primary (director/employee, 2100) and Secondary (employer, 2200)
Class 1 National Insurance contributions for company directors starting on or before
6 April 2026 (full annual earnings period, category A or C if age >= 66).
"""
import fcntl, http.cookiejar, json, os, re, sys, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "GB_hmrcdir"
BASE = "https://www.tax.service.gov.uk/guidance/work-out-directors-national-insurance-contributions"
START_URL = BASE + "/start/category-letter"
HOST = net.host_of(START_URL)

META = {
    "id": ID,
    "country": "UK",
    "tax": "HMRC director National Insurance calculator (Class 1 Primary & Secondary)",
    "tax_year": "2026-27",
    "model_year": 2026,
    "kind": "html-form",
    "url": "https://www.gov.uk/guidance/work-out-directors-national-insurance-contributions",
    "currency": "GBP",
    "headings": {
        "2100": "Director National Insurance contributions due",
        "2200": "Employer National Insurance contributions due",
    },
    "families": [
        {"name": "single", "case": {"age": 40}, "income_key": "wages"},
    ],
    "range": [5000, 200000],
    "step": 2000,
    "note": "Annual earnings period (started on or before 6 April 2026); Cat A (<66) or Cat C (>=66).",
}

INPUTS = {
    "total-cumulative-pay": "wages",
    "category-letter": "age (<66 -> A, >=66 -> C)",
}


def _wait_turn():
    why = net.blocked(START_URL)
    if why:
        raise Refused(f"{HOST}: {why}")
    fd = net._wait_turn(HOST)
    fcntl.flock(fd, fcntl.LOCK_UN)
    os.close(fd)


def _parse_gbp(s):
    m = re.search(r"-?[\d,]+(?:\.\d+)?", s.replace("£", ""))
    if not m:
        raise FetchError(f"{ID}: cannot parse GBP amount from {s!r}")
    return float(m.group(0).replace(",", ""))


def _http(opener, url, data=None):
    if getattr(net, "NONET", False):
        raise FetchError("offline (--no-net)")
    _wait_turn()
    hdrs = {
        "User-Agent": getattr(net, "UA", "Mozilla/5.0 (compatible; Lexifina-TaxAudit/1.0)"),
        "Accept": "text/html,application/xhtml+xml",
    }
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode("utf-8")
        hdrs["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=body, headers=hdrs)
    try:
        with opener.open(req, timeout=25) as resp:
            st = resp.getcode()
            final_url = resp.geturl()
            html = resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            net._dead.add(HOST)
            net._log_refusal(url, f"HTTP {e.code}")
            raise Refused(f"{HOST}: HTTP {e.code}")
        raise FetchError(f"{ID}: HTTP {e.code} on {url}")
    except Exception as e:
        raise FetchError(f"{ID}: {e}")
    low = html[:4000].lower()
    if st in (401, 403, 429) or "cf-challenge" in low:
        net._dead.add(HOST)
        net._log_refusal(final_url, f"HTTP {st} / challenge")
        raise Refused(f"{HOST}: refused ({st})")
    return final_url, html


def _post_step(opener, cur_url, html, field, val):
    m_act = re.search(r"<form[^>]*action=[\"']([^\"']+)[\"']", html)
    act = urllib.parse.urljoin(cur_url, m_act.group(1)) if m_act else cur_url
    m_tok = re.search(r"name=[\"']csrfToken[\"'][^>]*value=[\"']([^\"']+)[\"']", html)
    if not m_tok:
        raise FetchError(f"{ID}: missing csrfToken on {cur_url}")
    return _http(opener, act, {"csrfToken": m_tok.group(1), field: str(val)})


def _eval_once(req_meta, wages, cat):
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    u, h = _http(opener, START_URL)
    u, h = _post_step(opener, u, h, "category-letter", cat)
    u, h = _post_step(opener, u, h, "6-april-start-date", "0")
    u, h = _post_step(opener, u, h, "total-cumulative-pay", f"{wages:.2f}")
    u, h = _post_step(opener, u, h, "employer-contributions", "0")
    u, h = _post_step(opener, u, h, "director-contributions", "0")
    u, h = _http(opener, BASE + "/outcome/results")
    pairs = re.findall(
        r"govuk-summary-list__key[^>]*>(.*?)</dt>\s*<dd[^>]*govuk-summary-list__value[^>]*>(.*?)</dd>",
        h,
        re.S,
    )
    items = {}
    for k, v in pairs:
        kk = re.sub(r"<[^>]+>|\s+", " ", k).strip()
        vv = re.sub(r"<[^>]+>|\s+", " ", v).strip()
        items[kk] = vv
    if "Director National Insurance contributions due" not in items:
        raise FetchError(f"{ID}: missing Director NI row on {u}")
    emp_ni = _parse_gbp(items["Director National Insurance contributions due"])
    er_ni = _parse_gbp(items.get("Employer National Insurance contributions due", "0"))
    return json.dumps({
        "inputs": req_meta,
        "items": items,
        "employee_ni_2100": emp_ni,
        "employer_ni_2200": er_ni,
    }).encode("utf-8")


def snap(x):
    return int(round(x))


def run(case):
    age = int(case.get("age", 40))
    cat = "C" if age >= 66 else "A"
    wages = round(float(case.get("wages", 0)), 2)
    req_meta = {
        "tax_year": "2026-27",
        "wages": wages,
        "category_letter": cat,
    }

    def get():
        if wages <= 0:
            return json.dumps({
                "inputs": req_meta,
                "items": {},
                "employee_ni_2100": 0.0,
                "employer_ni_2200": 0.0,
            }).encode("utf-8")
        return _eval_once(req_meta, wages, cat)

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {
            "2100": round(float(d["employee_ni_2100"]), 2),
            "2200": round(float(d["employer_ni_2200"]), 2),
        }

    return cached(ID, req_meta, get, parse)
