"""Guernsey: 2026 Tax Reform Package Calculator. Kind js-app.

Computes personal income tax (OECD 1100) and employee social security contributions (OECD 2100)
for Guernsey tax year 2026 under the current taxation baseline system.
"""
import atexit, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "GG_2026impac"
URL = "https://2026-impact-calc-updates.gov.gg/"

META = {
    "id": ID,
    "country": "GG",
    "tax": "personal income tax",
    "name": "Guernsey 2026 Tax Reform Package Calculator",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "GBP",
    "headings": {
        "1100": "Income Tax (Under current taxation 2026, GBP)",
        # R3 30 Nov 2026: 2100 (social security) is not compared: the GG model marks 2100 not modelled and the household
        # path reads it as 0, so every case with contributions was flagged. NOTES.tsv model_gap. run() still records the figure.
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35}},
    ],
    "range": [5000, 220000],
    "step": 500,
    "edges": [9984, 15200, 85000, 161000, 196560],
    "law_urls": ["https://2026-impact-calc-updates.gov.gg/"],
    "law_keywords": ["Income Tax", "Social Security Contributions", "Guernsey", "2026"],
}

INPUTS = {
    "adult1-employment": "wages (annual gross employment income, GBP)",
}

_WORKER_CODE = r"""
import json, os, re, sys
from playwright.sync_api import sync_playwright

def parse_num(s):
    if not s:
        return 0.0
    clean = re.sub(r"[^\d.]", "", s.replace(",", ""))
    return float(clean) if clean else 0.0

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    html = req["html"]
    wages = req["inp"].get("wages", 0)

    try:
        page.set_content(html, wait_until="domcontentloaded")
        page.check(".landing-page__checkbox-input")
        page.click("button:has-text(\"Start calculator\")")

        # Step 1: Household details (1 adult, no income support, no mortgage relief, no child allowance)
        page.click("#num-adults-option-0")
        page.click("#income-support-option-1")
        page.click("#mortgage-relief-option-1")
        page.click("#child-allowance-option-1")
        page.click("button:has-text(\"Continue to Step 2\")")

        # Step 2: Income (not pension age, employment primary source, wages)
        page.click("#adult1-pension-age-option-1")
        page.click("#adult1-income-source-option-0")
        page.fill("#adult1-employment", str(wages))
        page.click("button:has-text(\"Continue to Step 3\")")

        # Step 3: Deductions & expenses (zeros)
        page.fill("#adult1-rent-mortgage", "0")
        page.fill("#adult1-pension-contrib", "0")
        page.fill("#adult1-childcare-healthcare", "0")
        page.fill("#adult1-savings-abroad", "0")
        page.click("button:has-text(\"Continue to Step 4\")")

        # Step 4: Motor expenses (zeros)
        page.fill("#fuel-spend", "0")
        page.click("#vehicle-count-option-0")
        page.click("button:has-text(\"Continue to Step 5\")")

        # Step 5: Acknowledgment
        page.click("button:has-text(\"Continue to see your results\")")

        # Step 6: Parse results
        rows = page.evaluate('''() => {
            const rows = Array.from(document.querySelectorAll("table tr"));
            return rows.map(r => Array.from(r.querySelectorAll("th, td")).map(c => c.innerText.trim()));
        }''')

        it_val = 0.0
        ssc_val = 0.0
        for r in rows:
            if not r:
                continue
            head = r[0]
            val = r[1] if len(r) > 1 else ""
            if head == "Income Tax":
                it_val = parse_num(val)
            elif head == "Social Security Contributions":
                ssc_val = parse_num(val)

        print(json.dumps({"income_tax": it_val, "social_security": ssc_val, "rows": rows}), flush=True)
    except Exception as e:
        print(json.dumps({"error": str(e), "income_tax": 0.0, "social_security": 0.0}), flush=True)

browser.close()
pw.stop()
"""

_proc = None
_cached_html = None


def _get_html():
    global _cached_html
    if _cached_html is not None:
        return _cached_html
    st, body = fetch(URL)
    if st != 200:
        raise FetchError(f"{ID} fetch HTTP {st}")
    _cached_html = body.decode("utf-8", "replace")
    return _cached_html


def _eval_calc(wages):
    global _proc
    html = _get_html()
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

    _proc.stdin.write(json.dumps({"html": html, "inp": {"wages": wages}}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Worker returned empty output")
    res = json.loads(out)
    if "error" in res and res.get("income_tax") == 0.0 and res.get("social_security") == 0.0 and "rows" not in res:
        raise FetchError(f"Worker calculation error: {res['error']}")
    return res


def snap(x):
    return max(0, int(round(x)))


def run(case):
    wages = snap(case.get("wages", 0))
    inp = {"wages": wages}

    def get():
        res = _eval_calc(wages)
        return json.dumps({"url": URL, "inputs": inp, "result": res}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))["result"]
        return {
            "1100": round(float(d.get("income_tax", 0.0)), 2),
            "2100": round(float(d.get("social_security", 0.0)), 2),
        }

    return cached(ID, inp, get, parse, ext="json")
