"""Taiwan: Bureau of Labor Insurance (BLI, www.bli.gov.tw)
Labor Insurance Late-Payment Surcharge Calculator (勞保費滯納金試算, 2026 / ROC 115).
Kind: html-form (ASP.NET WebForms via Playwright worker obeying net.py rate limits).
Statute: Labor Insurance Act (勞工保險條例) Art. 17 (0.1%/day after 15-day grace period,
from day after grace expiry through day before payment, capped at 20%).
Heading 6000 (statutory late-payment surcharge; model gap).
"""
import atexit
from datetime import date, timedelta
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import FetchError

ID = "TW_bli0102618ht"
URL = "https://www.bli.gov.tw/0102618.html"

# Billing period: 115-01 (Jan 2026). Statutory due date under Art. 16(1): 2026-02-28.
# 15-day grace period expiry under Art. 17: 2026-03-15.
# Chargeable days run from 2026-03-16 through (payment_date - 1 day) inclusive.
DUE_DATE = date(2026, 2, 28)
GRACE_EXPIRY = date(2026, 3, 15)

# (family, payment_date_iso, principals)
SCENARIOS = [
    ("grace_15d", "2026-03-15", [100000]),
    ("day_after_grace", "2026-03-16", [100000]),
    ("chargeable_1d", "2026-03-17", [100000]),
    ("chargeable_30d", "2026-04-15", [10000, 50000, 100000]),
    ("chargeable_46d", "2026-05-01", [100000, 123456]),
    ("chargeable_100d", "2026-06-24", [50000, 100000]),
    ("chargeable_200d_cap", "2026-10-02", [100000]),
    ("chargeable_235d_capped", "2026-11-06", [50000, 100000]),
]

META = {
    "id": ID,
    "country": "TW",
    "tax": "Labor insurance late-payment surcharge (勞保費滯納金, Art. 17 Labor Insurance Act)",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "html-form",
    "currency": "TWD",
    "points": True,
    "headings": {
        "6000": "Labor insurance late-payment surcharge (勞保滯納金額, TWD)",
    },
    "families": [{"name": fam} for fam, _, _ in SCENARIOS],
    "edges": [],
    "law_urls": [
        "https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=N0050001&flno=17",
    ],
    "law_keywords": ["勞工保險條例", "第 17 條", "寬限十五日", "百分之零點一", "百分之二十"],
}

INPUTS = {
    "ddl_Year1_1/ddl_Month1_1": "unpaid billing year/month (2026-01 / ROC 115-01)",
    "ddl_rYear1/ddl_rMonth1/ddl_rDay1": "expected payment date (2026-MM-DD)",
    "txb_Fee1": "unpaid Labor Insurance premium (TWD)",
}


def points():
    pts = []
    for fam, pay_iso, principals in SCENARIOS:
        pay_d = date.fromisoformat(pay_iso)
        for amt in principals:
            case = {
                "wages": amt,
                "extra": {
                    "unpaidPremium": amt,
                    "billingPeriod": "2026-01",
                    "dueDate": DUE_DATE.isoformat(),
                    "graceExpiry": GRACE_EXPIRY.isoformat(),
                    "paymentDate": pay_iso,
                },
            }
            pts.append({"family": fam, "case": case, "amount": amt, "edges": []})
    return pts


_WORKER_CODE = r'''
import fcntl, json, os, sys
sys.path.insert(0, sys.argv[1])
import net
from playwright.sync_api import sync_playwright

URL = "https://www.bli.gov.tw/0102618.html"
HOST = "www.bli.gov.tw"

def wait_host():
    if net.blocked(HOST):
        raise RuntimeError(f"Refused: host {HOST} is blocked")
    fd = net._wait_turn(HOST)
    try:
        pass
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context()
    page = ctx.new_page()

    def route_filter(route):
        u = route.request.url
        if not u.startswith("https://www.bli.gov.tw/"):
            return route.abort()
        p_clean = u.split("?")[0].lower()
        if p_clean.endswith((".css", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ico", ".ttf")):
            return route.fulfill(status=200, body=b"")
        return route.continue_()

    page.route("**/*", route_filter)
    wait_host()
    resp = page.goto(URL, wait_until="domcontentloaded", timeout=25000)
    if resp is None or resp.status in (401, 403, 429):
        st = resp.status if resp else 0
        sys.stderr.write(f"Refused: HTTP {st}\n")
        browser.close()
        sys.exit(2)
    html_head = page.content()[:8192].lower()
    if any(k in html_head for k in ("cf-turnstile", "verify you are human")):
        sys.stderr.write("Refused: challenge page\n")
        browser.close()
        sys.exit(2)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        try:
            wait_host()
            with page.expect_navigation(timeout=20000):
                page.evaluate("""([y, m, ry, rm, rd, fee1]) => {
                    const p = "";
                    const setVal = (id, v) => {
                        const el = document.getElementById(p + id);
                        if (el) el.value = String(v);
                    };
                    setVal("ddl_Year1_1", y);
                    setVal("ddl_Month1_1", m);
                    setVal("ddl_Year1_2", y);
                    setVal("ddl_Month1_2", m);
                    setVal("ddl_rYear1", ry);
                    setVal("ddl_rMonth1", rm);
                    setVal("ddl_rDay1", rd);
                    setVal("txb_Fee1", fee1);
                    setVal("txb_Fee2", "0");
                    __doPostBack("ctl00$ctl00$ContentPlaceHolder1$ContentPlaceHolder1$ctl00$btnCal1", "");
                }""", [req["y"], req["m"], req["ry"], req["rm"], req["rd"], req["fee1"]])
            rows = page.evaluate("""() => {
                const out = [];
                for (const tr of document.querySelectorAll("table tr")) {
                    const cells = Array.from(tr.querySelectorAll("td,th")).map(c => c.innerText.trim().replace(/\\s+/g, " "));
                    if (cells.length >= 8) out.push(cells);
                }
                return out;
            }""")
            sys.stdout.write(json.dumps({"ok": True, "rows": rows}) + "\n")
            sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(json.dumps({"ok": False, "error": str(e)}) + "\n")
            sys.stdout.flush()
    browser.close()
'''

_WORKER = None


def _get_worker():
    global _WORKER
    if _WORKER is not None and _WORKER.poll() is None:
        return _WORKER
    home = os.path.expanduser("~")
    pw_py = os.path.join(home, "pw/venv/bin/python")
    calc_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = os.environ.copy()
    ld_extra = os.path.join(home, "pw/libs/usr/lib/x86_64-linux-gnu")
    env["LD_LIBRARY_PATH"] = ld_extra + (":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
    env["PLAYWRIGHT_BROWSERS_PATH"] = os.path.join(home, ".cache/ms-playwright")
    _WORKER = subprocess.Popen(
        [pw_py, "-c", _WORKER_CODE, calc_dir],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    return _WORKER


@atexit.register
def _close_worker():
    global _WORKER
    if _WORKER is not None and _WORKER.poll() is None:
        try:
            _WORKER.stdin.close()
            _WORKER.wait(timeout=5)
        except Exception:
            _WORKER.terminate()
        _WORKER = None


def _parse_int(s):
    return int(re.sub(r"[^0-9-]", "", s))


def run(case):
    ex = case.get("extra") or {}
    amt = int(round(ex.get("unpaidPremium", case.get("wages", 0))))
    pay_iso = ex.get("paymentDate", "2026-05-01")
    pay_d = date.fromisoformat(pay_iso)
    by, bm = (ex.get("billingPeriod") or "2026-01").split("-")
    req = {
        "y": str(int(by)),
        "m": str(int(bm)),
        "ry": str(pay_d.year),
        "rm": str(pay_d.month),
        "rd": str(pay_d.day),
        "fee1": str(amt),
    }
    roc_ym = f"{int(by) - 1911}-{int(bm):02d}"
    roc_pay = f"{pay_d.year - 1911}-{pay_d.month}-{pay_d.day}"

    def get():
        w = _get_worker()
        w.stdin.write(json.dumps(req) + "\n")
        w.stdin.flush()
        line = w.stdout.readline()
        if not line:
            err = w.stderr.read()
            raise FetchError(f"Playwright worker exited: {err[:200]}")
        res = json.loads(line)
        if not res.get("ok"):
            raise FetchError(f"BLI query failed: {res.get('error')}")
        return json.dumps(res["rows"]).encode("utf-8")

    def parse(b):
        rows = json.loads(b.decode("utf-8"))
        # Search from last row backwards for matching (roc_ym, roc_pay, fee1)
        for cells in reversed(rows):
            if len(cells) >= 8 and cells[0] == roc_ym and cells[1] == roc_pay:
                if _parse_int(cells[2]) == amt:
                    return {"6000": float(_parse_int(cells[6]))}
        raise FetchError(f"No matching row for {roc_ym} / {roc_pay} / {amt} in {rows[-3:]}")

    return cached(ID, req, get, parse)
