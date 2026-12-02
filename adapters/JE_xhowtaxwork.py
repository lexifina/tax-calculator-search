"""Jersey: Government of Jersey How Tax Works Calculator. Kind js-app.

Official source: Government of Jersey (gov.je)
URL: https://www.gov.je/TaxesMoney/IncomeTax/Technical/Guidelines/Pages/HowTaxWorks.aspx#/
Page saved: raw/JE_xhowtaxwork/page.html

Client-side single-page application computing 2026 personal income tax (OECD 1100)
and Long-Term Care (LTC) contribution (OECD 2100).
Under Jersey independent taxation for 2026, individual liability is calculated
via standard allowances and marginal relief rate.
"""
import atexit
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import fetch, FetchError

ID = "JE_xhowtaxwork"
URL = "https://www.gov.je/TaxesMoney/IncomeTax/Technical/Guidelines/Pages/HowTaxWorks.aspx#/"

META = {
    "id": ID,
    "country": "JE",
    "tax": "personal income tax",
    "name": "Jersey How Tax Works Calculator",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "GBP",
    "headings": {
        "1100": "Personal Income Tax (spouse-a-results-table data-selected-tax), GBP",
        "2100": "Long-term Care Contribution (spouse-a-results-table data-selected-ltc), GBP",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35}},
        {"name": "single_child", "income_key": "wages", "case": {"age": 35, "children": [8]}},
    ],
    "range": [15000, 150000],
    "step": 1000,
    "edges": [20000, 20700, 26000, 40000, 50000],
    "law_urls": ["https://www.gov.je/TaxesMoney/IncomeTax/Technical/Guidelines/Pages/HowTaxWorks.aspx"],
    "law_keywords": ["Jersey", "Income Tax", "Long-term care", "LTC"],
}

INPUTS = {
    "spouse_a_salary": "wages",
    "dependent_children": "len(children)",
}

_WORKER_CODE = r"""
import json, sys, time
from playwright.sync_api import sync_playwright

URL = "https://www.gov.je/TaxesMoney/IncomeTax/Technical/Guidelines/Pages/HowTaxWorks.aspx#/"

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

try:
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.click("ion-button.table")
    time.sleep(0.5)
except Exception as e:
    sys.stderr.write(f"Init error: {e}\n")
    sys.stderr.flush()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    wages = req.get("wages", 0)
    children = req.get("children", 0)

    try:
        salary_inp = page.wait_for_selector('[data-testid="spouse_a_salary"] input', timeout=5000)
        salary_inp.fill(str(wages))
        salary_inp.press("Tab")

        if children > 0:
            yes_btn = page.query_selector('[data-testid="have-children-yes"]')
            if yes_btn:
                yes_btn.click()
            ch_inp = page.wait_for_selector('[data-testid="dependent_children"] input', timeout=5000)
            ch_inp.fill(str(children))
            ch_inp.press("Tab")
        else:
            no_btn = page.query_selector('[data-testid="have-children-no"]')
            if no_btn:
                no_btn.click()

        time.sleep(0.3)
        res = page.query_selector('[data-testid="spouse-a-results-table"]')
        tax_str = res.get_attribute("data-selected-tax") if res else "0"
        ltc_str = res.get_attribute("data-selected-ltc") if res else "0"
        tax = float(tax_str) if tax_str else 0.0
        ltc = float(ltc_str) if ltc_str else 0.0

        print(json.dumps({"income_tax": tax, "ltc": ltc}), flush=True)
    except Exception as e:
        print(json.dumps({"error": str(e), "income_tax": 0.0, "ltc": 0.0}), flush=True)

browser.close()
pw.stop()
"""

_proc = None


def _eval_calc(wages, children):
    global _proc
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser("~")
        env = dict(os.environ)
        libs = "%s/pw/libs/usr/lib/x86_64-linux-gnu:%s/pw/libs/lib/x86_64-linux-gnu" % (home, home)
        env["LD_LIBRARY_PATH"] = libs + (":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
        env["PLAYWRIGHT_BROWSERS_PATH"] = "%s/.cache/ms-playwright" % home
        _proc = subprocess.Popen(
            [home + "/pw/venv/bin/python", "-c", _WORKER_CODE],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p and p.poll() is None else None)

    _proc.stdin.write(json.dumps({"wages": wages, "children": children}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Worker returned empty output")
    res = json.loads(out)
    if "error" in res and res.get("income_tax") == 0.0 and res.get("ltc") == 0.0:
        raise FetchError(f"Worker calculation error: {res['error']}")
    return res


def snap(x):
    return max(0, int(round(x)))


def run(case):
    wages = snap(case.get("wages", 0))
    children = case.get("children", [])
    num_children = len(children) if isinstance(children, list) else int(children or 0)
    inp = {"wages": wages, "children": num_children}

    def get():
        if net.NONET:
            raise FetchError("offline (--no-net)")
        res = _eval_calc(wages, num_children)
        return json.dumps({"url": URL, "inputs": inp, "result": res}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))["result"]
        return {
            "1100": round(float(d.get("income_tax", 0.0)), 2),
            "2100": round(float(d.get("ltc", 0.0)), 2),
        }

    return cached(ID, inp, get, parse, ext="json")
