"""Taiwan: Ministry of Finance eTax Portal Individual Income Tax Calculator (114年 / 2025).
URL: https://www.etax.nat.gov.tw/etwmain/etw158w/15 (kind json-api).
Calls the portal's public calculation endpoint (POST /etwmain/api/functions/etw158w/calculate/1501)
using net.fetch with standard deduction, salary special deduction, age>=70 exemption, preschool
child deduction (<=6), and basic living expense difference computed by the official server."""
import json, os, socket, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "TW_etax"
URL = "https://www.etax.nat.gov.tw/etwmain/etw158w/15"
API_URL = "https://www.etax.nat.gov.tw/etwmain/api/functions/etw158w/calculate/1501"
HOST = "www.etax.nat.gov.tw"

META = {
    "id": ID,
    "country": "TW",
    "tax": "Individual income tax (綜合所得稅, MOF eTax Portal 114年/2025)",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "json-api",
    "currency": "TWD",
    "headings": {"1100": "result.tax"},
    "families": [
        {"name": "single", "income_key": "wages",
         "case": {"age": 35, "married": False, "children": []}},
        {"name": "single_72", "income_key": "wages",
         "case": {"age": 72, "married": False, "children": []}},
        {"name": "married", "income_key": "wages",
         "case": {"age": 35, "married": True, "spouse": {"age": 35, "wages": 0}, "children": []}},
        {"name": "married_2c_u6", "income_key": "wages",
         "case": {"age": 35, "married": True, "spouse": {"age": 35, "wages": 0}, "children": [3, 5]}},
    ],
    "range": [200000, 10000000],
    "step": 10000,
    "edges": [446000, 590000, 1330000, 2660000, 4980000],
    "law_urls": ["https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=G0340003"],
    "law_keywords": ["綜合所得稅", "免稅額", "標準扣除額", "薪資所得特別扣除額", "幼兒學前特別扣除額"],
}

INPUTS = {
    "isMarried": "married (\"1\" if married else \"0\")",
    "salary": "wages (annual TWD, snapped to 10,000)",
    "spouseSalary": "spouse.wages (0 in single-earner families)",
    "under70": "count of household members aged < 70 (taxpayer + spouse + children)",
    "upward70": "count of household members aged >= 70 (taxpayer + spouse)",
    "standard": "standard deduction (131000 single, 262000 married; also verified by server)",
    "afterSchoolNum": "count of children aged <= 6 (preschool special deduction)",
}


def snap(x):
    return int(round(x / 10000.0)) * 10000


def _ipv4_fetch(url, method="GET", data=None, headers=None):
    orig = socket.getaddrinfo
    def gai(host, port, family=0, *a, **kw):
        if host == HOST:
            family = socket.AF_INET
        return orig(host, port, family, *a, **kw)
    socket.getaddrinfo = gai
    try:
        return fetch(url, method=method, data=data, headers=headers)
    finally:
        socket.getaddrinfo = orig


def run(case):
    wages = snap(case.get("wages", 0))
    married = bool(case.get("married", False))
    age = int(case.get("age", 35))
    spouse = case.get("spouse") or {}
    spouse_age = int(spouse.get("age", age)) if married else None
    spouse_wages = snap(spouse.get("wages", 0)) if married else 0
    children = [int(a) for a in (case.get("children") or [])]

    upward70 = (1 if age >= 70 else 0) + (1 if (married and spouse_age >= 70) else 0)
    under70 = (0 if age >= 70 else 1) + (0 if not married else (0 if spouse_age >= 70 else 1)) + len(children)
    after_school = sum(1 for a in children if a <= 6)

    key = {
        "year": META["tax_year"],
        "married": married,
        "salary": wages,
        "spouseSalary": spouse_wages,
        "under70": under70,
        "upward70": upward70,
        "afterSchoolNum": after_school,
    }

    payload = {
        "isMarried": "1" if married else "0",
        "salary": str(wages),
        "spouseSalary": str(spouse_wages),
        "kindred": "0",
        "sDeduct1": "0", "sDeduct1Result": "0",
        "sDeduct2": "0", "sDeduct2Result": "0",
        "sDeduct3": "0", "sDeduct3Result": "0",
        "interest": "0", "dividend": "0", "tradeIncome": "0", "otherIncome": "0",
        "under70": str(under70),
        "upward70": str(upward70),
        "standard": "262000" if married else "131000",
        "list": "0", "wDeduct": "0", "savingsDeduct": "0",
        "challengedNum": "0", "challengedDeduct": "0",
        "eduNum": "0", "eduDeduct": "0",
        "afterSchoolNum": str(after_school),
        "afterSchoolDeduct": "0",
        "longTimeCareNum": "0", "longTimeCareDeduct": "0",
        "livingExpenses": "0", "rentForHousing": "0", "tax": "0",
        "incomeStatementTypeW1": "1",
        "houseSellAmtW1": "0", "houseBuyCostW1": "0", "houseSellCostW1": "0",
        "houseGroundSellAmtW1": "0", "houseGroundBuyCostW1": "0", "houseGroundSellCostW1": "0",
        "houseGainAmtW1": "0", "landGainAmtW1": "0",
        "btnCal": "試算結果",
    }

    def get():
        st, b = _ipv4_fetch(
            API_URL,
            method="POST",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "Origin": "https://www.etax.nat.gov.tw",
                "Referer": URL,
            },
        )
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        d = json.loads(b.decode("utf-8") if isinstance(b, bytes) else b)
        res = d.get("result")
        if not isinstance(res, dict) or "tax" not in res:
            raise FetchError(f"unexpected response: {str(d)[:160]}")
        tax_str = str(res["tax"]).replace(",", "").strip()
        return {"1100": float(tax_str)}

    return cached(ID, key, get, parse)
