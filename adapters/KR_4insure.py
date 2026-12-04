"""South Korea: 4 Major Social Insurances Information Link Center (4insure.or.kr)
Employee Social Security Contributions Calculator (2026). Kind js-app."""
import atexit
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
import net
from net import FetchError

ID = "KR_4insure"
URL = "https://www.4insure.or.kr/pbiz/ntcn/inscSmlCalcView.do"

META = {
    "id": ID,
    "country": "KR",
    "tax": "Four Major Social Insurances Employee Contributions (4insure)",
    "tax_year": "2026",
    "url": URL,
    "kind": "js-app",
    "model_year": 2026,
    "currency": "KRW",
    "headings": {
        "2100": "12 * (npsWrkrAmt + nhiWrkrAmt + nhiLngtCnvlWrkrAmt + epiWrkrAmt)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 35, "adult": {"monthlyHours": 60}}},
    ],
    "range": [6000000, 180000000],
    "step": 12000,
    "edges": [4920000, 79080000],
}

INPUTS = {
    "salAmt": "wages",
}


def snap(x):
    return int(round(float(x) / 12000.0)) * 12000


_WORKER_CODE = r"""
import fcntl, json, os, sys
sys.path.insert(0, sys.argv[1])
import net
from playwright.sync_api import sync_playwright

URL = "https://www.4insure.or.kr/pbiz/ntcn/inscSmlCalcView.do"
HOST = "www.4insure.or.kr"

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
        if not u.startswith("https://www.4insure.or.kr/"):
            return route.abort()
        p_clean = u.split("?")[0].lower()
        if p_clean.endswith((".css", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ico", ".ttf")):
            return route.fulfill(status=200, body=b"")
        return route.continue_()

    page.route("**/*", route_filter)
    wait_host()
    resp = page.goto(URL, wait_until="domcontentloaded", timeout=20000)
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

    csrf_hdr = page.locator("meta[name=_csrf_header]").get_attribute("content") or ""
    csrf_tok = page.locator("meta[name=_csrf]").get_attribute("content") or ""

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            form = json.loads(line)
            wait_host()
            res = page.evaluate('''async ([hdr, tok, sal, wrkr]) => {
                const headers = {"Content-Type": "application/json"};
                if (hdr && tok) headers[hdr] = tok;
                const r = await fetch("/pbiz/ntcn/selectInscSmlCalcAjax.do", {
                    method: "POST",
                    headers,
                    body: JSON.stringify({salAmt: String(sal), wrkrCntSeCd: wrkr, tranType: "TranAjax"})
                });
                return {status: r.status, text: await r.text()};
            }''', [csrf_hdr, csrf_tok, form["salAmt"], form["wrkrCntSeCd"]])
            st = int(res.get("status", 0))
            if st in (401, 403, 429):
                sys.stdout.write(json.dumps({"ok": False, "err": f"Refused: HTTP {st}"}) + "\n")
            elif st != 200:
                sys.stdout.write(json.dumps({"ok": False, "err": f"HTTP {st}"}) + "\n")
            else:
                sys.stdout.write(json.dumps({"ok": True, "body": res.get("text", "")}) + "\n")
            sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(json.dumps({"ok": False, "err": str(e)}) + "\n")
            sys.stdout.flush()
    browser.close()
"""

_PROC = None


def _close_worker():
    global _PROC
    if _PROC is not None:
        try:
            _PROC.stdin.close()
            _PROC.wait(timeout=5)
        except Exception:
            try:
                _PROC.terminate()
            except Exception:
                pass
        _PROC = None


atexit.register(_close_worker)


def _eval_in_worker(form):
    global _PROC
    calc_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _PROC is None or _PROC.poll() is not None:
        env = dict(os.environ)
        home = os.path.expanduser("~")
        env["LD_LIBRARY_PATH"] = f"{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu"
        env["PLAYWRIGHT_BROWSERS_PATH"] = f"{home}/.cache/ms-playwright"
        _PROC = subprocess.Popen(
            [f"{home}/pw/venv/bin/python", "-c", _WORKER_CODE, calc_dir],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
    _PROC.stdin.write(json.dumps(form) + "\n")
    _PROC.stdin.flush()
    resp_line = _PROC.stdout.readline()
    if not resp_line:
        _close_worker()
        raise FetchError("Playwright worker exited unexpectedly")
    resp = json.loads(resp_line)
    if not resp.get("ok"):
        err = resp.get("err", "Playwright error")
        if "Refused" in err and hasattr(net, "Refused"):
            raise net.Refused(err)
        raise FetchError(err)
    return resp["body"].encode("utf-8")


def run(case):
    annual = snap(case.get("wages", 0))
    monthly = max(0, int(round(annual / 12.0)))
    form = {"salAmt": str(monthly), "wrkrCntSeCd": "A"}

    def get():
        return _eval_in_worker(form)

    def parse(raw):
        data = json.loads(raw.decode("utf-8"))
        cr = data.get("calcResult") or {}
        if not cr:
            raise FetchError("missing calcResult in 4insure response")
        monthly_emp = (
            float(cr.get("npsWrkrAmt", 0))
            + float(cr.get("nhiWrkrAmt", 0))
            + float(cr.get("nhiLngtCnvlWrkrAmt", 0))
            + float(cr.get("epiWrkrAmt", 0))
        )
        return {"2100": round(monthly_emp * 12.0, 2)}

    return cached(ID, form, get, parse)
