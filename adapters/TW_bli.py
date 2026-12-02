"""Taiwan: Bureau of Labor Insurance (BLI, www.bli.gov.tw)
Labour Insurance & Employment Insurance Premium Calculator (2026 / ROC 115). Kind html-form."""
import atexit
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import FetchError

ID = "TW_bli"
URL = "https://www.bli.gov.tw/0014162.html"

LI_GRADES = [
    11100, 12540, 13500, 15840, 16500, 17280, 17880, 19047, 20008, 21009,
    22000, 23100, 24000, 25250, 26400, 27600, 28590, 29500, 30300, 31800,
    33300, 34800, 36300, 38200, 40100, 42000, 43900, 45800,
]
OA_GRADES = [
    29500, 30300, 31800, 33300, 34800, 36300, 38200, 40100, 42000, 43900,
    45800, 48200, 50600, 53000, 55400, 57800, 60800, 63800, 66800, 69800,
    72800,
]

META = {
    "id": ID,
    "country": "TW",
    "tax": "Labour insurance and employment insurance employee contributions (BLI)",
    "tax_year": "2026",
    "url": URL,
    "kind": "html-form",
    "model_year": 2026,
    "currency": "TWD",
    "headings": {
        "2100": "12 * employee_total (Labour Insurance + Employment Insurance)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 35}},
    ],
    "range": [133200, 1200000],
    "step": 12000,
    "edges": [354000, 549600],
}

INPUTS = {
    "ddl_Salary": "wages",
}


def snap(x):
    return int(round(float(x) / 1200.0)) * 1200


def _pick_grade(monthly, grades):
    for g in grades:
        if monthly <= g:
            return g
    return grades[-1]


_WORKER_CODE = r'''
import fcntl, json, os, sys
sys.path.insert(0, sys.argv[1])
import net
from playwright.sync_api import sync_playwright

URL = "https://www.bli.gov.tw/0014162.html"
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

    # Select Role 1 (regular employee with employment insurance) once
    wait_host()
    with page.expect_navigation(timeout=20000):
        page.evaluate("""() => {
            document.getElementById("ContentPlaceHolder1_ContentPlaceHolder1_ctl00_ddl_Role").value = "1";
            __doPostBack("ctl00$ctl00$ContentPlaceHolder1$ContentPlaceHolder1$ctl00$ddl_Role", "");
        }""")

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        s1 = str(req["s1"])
        s2 = str(req["s2"])
        try:
            wait_host()
            with page.expect_navigation(timeout=20000):
                page.evaluate("""([s1, s2]) => {
                    document.getElementById("ContentPlaceHolder1_ContentPlaceHolder1_ctl00_ddl_Year").value = "2026";
                    document.getElementById("ContentPlaceHolder1_ContentPlaceHolder1_ctl00_ddl_Rate").value = "0.12";
                    document.getElementById("ContentPlaceHolder1_ContentPlaceHolder1_ctl00_ddl_Day").value = "30";
                    document.getElementById("ContentPlaceHolder1_ContentPlaceHolder1_ctl00_ddl_Salary").value = s1;
                    document.getElementById("ContentPlaceHolder1_ContentPlaceHolder1_ctl00_ddl_Salary_2").value = s2;
                    __doPostBack("ctl00$ctl00$ContentPlaceHolder1$ContentPlaceHolder1$ctl00$btnCal", "");
                }""", [s1, s2])
            html = page.content()
            sys.stdout.write(json.dumps({"ok": True, "html": html}) + "\n")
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


def _close_worker():
    global _WORKER
    if _WORKER is not None:
        try:
            if _WORKER.stdin:
                _WORKER.stdin.close()
            _WORKER.wait(timeout=5)
        except Exception:
            try:
                _WORKER.kill()
            except Exception:
                pass
        _WORKER = None


atexit.register(_close_worker)


def _fetch_html(s1, s2):
    w = _get_worker()
    try:
        w.stdin.write(json.dumps({"s1": s1, "s2": s2}) + "\n")
        w.stdin.flush()
    except Exception as e:
        _close_worker()
        raise FetchError(f"TW_bli worker write error: {e}")
    out = w.stdout.readline()
    if not out:
        err = w.stderr.read() if w.stderr else ""
        _close_worker()
        raise FetchError(f"TW_bli worker exited: {err.strip()}")
    res = json.loads(out)
    if not res.get("ok"):
        raise FetchError(f"TW_bli query failed: {res.get('error')}")
    return res["html"].encode("utf-8")


def _parse_html(raw):
    html = raw.decode("utf-8", errors="replace")
    m = re.search(r"2\.「個人」應負擔保險費(.*?)(?:3\.「政府」|</table>)", html, re.S)
    if not m:
        raise ValueError("TW_bli: could not find employee section in HTML")
    sec = m.group(1)
    mt = re.search(r"總計.*?<td[^>]*>\s*([0-9,]+)\s*</td>", sec, re.S)
    if not mt:
        # fallback: find last integer after 總計
        idx = sec.find("總計")
        if idx < 0:
            raise ValueError("TW_bli: could not find 總計 in employee section")
        nums = re.findall(r"[0-9][0-9,]*", re.sub(r"<[^>]+>", " ", sec[idx:]))
        if not nums:
            raise ValueError("TW_bli: no number after 總計")
        monthly_emp = float(nums[0].replace(",", ""))
    else:
        monthly_emp = float(mt.group(1).replace(",", ""))
    return {"2100": round(monthly_emp * 12.0, 2)}


def run(case):
    wages = snap(case.get("wages", 0))
    if wages <= 0:
        return {"outputs": {"2100": 0.0}, "raw_file": None}
    monthly = wages / 12.0
    s1 = _pick_grade(monthly, LI_GRADES)
    s2 = _pick_grade(monthly, OA_GRADES)
    key = f"2026_s{s1}_s2{s2}"
    return cached(ID, key, lambda: _fetch_html(s1, s2), _parse_html)
