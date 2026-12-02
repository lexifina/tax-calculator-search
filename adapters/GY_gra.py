"""Guyana Revenue Authority (GRA) Personal Income Tax Calculator (2025). Kind js-app."""
import atexit, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "GY_gra"
URL = "https://gra.gov.gy/business/quick-links/calculators/income-tax-calculator-2/"

META = {
    "id": ID,
    "country": "GY",
    "tax": "income_tax",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "currency": "GYD",
    "headings": {
        "1100": "tax (Personal income tax payable, GYD/year)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35}},
    ],
    "range": [500000, 10000000],
    "step": 1000,
    "edges": [1560000, 3120000, 4680000],
    "law_urls": ["https://gra.gov.gy/business/quick-links/calculators/income-tax-calculator-2/"],
    "law_keywords": ["income tax", "Guyana Revenue Authority", "freepay", "2025"],
}

INPUTS = {
    "year": "2025 (Income tax year)",
    "period": "1 (Yearly payment frequency)",
    "grossSalInput": "wages (annual gross salary/wages, GYD)",
    "childInput": "children * 120000 (deductible for children under Income Tax Act Cap. 81:01 s. 20)",
    "nisInput": "calc_nis(wages, age) (employee NIS contribution under Income Tax Act Cap. 81:01 s. 16(1)(k))",
    "medInput": "0 (medical deduction, optional)",
}

def calc_nis(annual_wages, age=35):
    """Statutory employee NIS: 5.6% of monthly earnings up to 280,000 GYD ceiling (divR .down)."""
    if age < 16 or age >= 60:
        return 0
    q = annual_wages // 12
    r = annual_wages % 12
    tot = 0
    for i in range(12):
        m = q + (1 if i < r else 0)
        base = min(max(0, m), 280000)
        tot += (560 * base) // 10000
    return tot

_WORKER_CODE = """
import json, os, sys
from playwright.sync_api import sync_playwright

URL = "https://gra.gov.gy/business/quick-links/calculators/income-tax-calculator-2/"
LOCAL_RAW = "raw/GY_gra/page.html"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    loaded = False
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        if not loaded:
            try:
                page.goto(URL, wait_until="domcontentloaded", timeout=15000)
            except Exception:
                if os.path.exists(LOCAL_RAW):
                    page.goto("file://" + LOCAL_RAW, wait_until="domcontentloaded")
            if not page.evaluate("() => typeof jQuery !== 'undefined'"):
                page.add_script_tag(url="https://gra.gov.gy/lib/js/jquery/jquery.min.js")
            loaded = True
        res = page.evaluate('''(inp) => {
            jQuery('#yearInput').val(String(inp.year));
            jQuery("input[name='period'][value='1']").prop('checked', true);
            jQuery('#grossSalInput').val(inp.wages);
            jQuery('#childInput').val(inp.children || 0);
            jQuery('#nisInput').val(inp.nis || 0);
            jQuery('#medInput').val(0);
            getInputs();
            applyYearRules();
            calc();
            return {
                payable: tax,
                freePay: freePay,
                ci: ci
            };
        }''', req["inp"])
        print(json.dumps(res), flush=True)
    b.close()
"""

_proc = None


def _eval_dom(inp):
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
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
    _proc.stdin.write(json.dumps({"inp": inp}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Playwright worker returned empty output")
    return json.loads(out)


def snap(x):
    return int(round(x))


def run(case):
    wages = snap(case.get("wages", 0))
    age = int(case.get("age", 35))
    children = int(case.get("children", 0))
    nis = calc_nis(wages, age)
    child_ded = children * 120000
    inp = {"year": 2025, "wages": wages, "nis": nis, "children": child_ded}

    def get():
        res = _eval_dom(inp)
        return json.dumps({"url": URL, "inputs": inp, "result": res}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))["result"]
        return {"1100": round(float(d.get("payable", 0.0)), 2)}

    return cached(ID, inp, get, parse, ext="json")
