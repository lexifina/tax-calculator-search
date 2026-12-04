"""Switzerland (Canton Luzern): Corporate Income and Capital Tax Calculator for Kapitalgesellschaften (AG, GmbH).
URL: https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_juristische_personen/kapitalgesellschaften
Kind: js-app (ASP.NET WebForms partial postback automated via headless Chromium).
Computes corporate income tax (OECD 1200: Cantonal/communal Gewinnsteuer + Direkte Bundessteuer)
and capital tax (OECD 4200: Cantonal/communal Kapitalsteuer).
"""
import atexit, html, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "CH_steuernkapitalges_2026"
URL = "https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_juristische_personen/kapitalgesellschaften"

META = {
    "id": ID,
    "country": "CH",
    "tax": "corporate income and capital tax",
    "name": "Canton Luzern Corporate Tax Calculator",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "case_kind": "company",
    "currency": "CHF",
    "headings": {
        "1200": "Gewinnsteuer (Kanton, Gemeinde und Bund)",
        "4200": "Kapitalsteuer (Kanton und Gemeinde)",
    },
    "families": [
        {"name": "company_capital_500k", "income_key": "profit", "case": {"kind": "company", "turnover": 1000000, "capital": 500000}},
    ],
    "range": [10000, 1000000],
    "step": 10000,
    "edges": [50000, 100000, 250000, 500000],
    "law_urls": [URL],
    "law_keywords": ["Gewinnsteuer", "Kapitalsteuer", "Luzern", "Kapitalgesellschaften"],
}

INPUTS = {
    "maincontent_1$txtSteuerbarerGewinn": "profit (taxable net profit, CHF)",
    "maincontent_1$txtKapitalSchlussbilanz": "capital (taxable equity / closing capital, CHF)",
}

_WORKER_CODE = r"""
import html, json, os, re, sys
from playwright.sync_api import sync_playwright

url = "https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_juristische_personen/kapitalgesellschaften"

def parse_val(name, body):
    m = re.search(r"<input[^>]*" + name + r"[^>]*>", body)
    if m:
        vm = re.search(r'value="([^"]*)"', m.group(0))
        if vm:
            raw = html.unescape(vm.group(1)).replace("'", "").replace("&#39;", "").strip()
            if raw:
                try:
                    return float(raw)
                except ValueError:
                    return 0.0
    return 0.0

pw = sync_playwright().start()
browser = pw.chromium.launch(headless=True)
page = browser.new_page()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    profit = req.get("profit", 0)
    capital = req.get("capital", 500000)

    try:
        page.goto(url, wait_until="networkidle")
        page.evaluate(f'''() => {{
            document.querySelector("[id$=txtFirma]").value = "Test AG";
            document.querySelector("[id$=txtBeginnRechnungsperiode]").value = "01.01.2026";
            document.querySelector("[id$=txtEndeRechnungsperiode]").value = "31.12.2026";
            document.querySelector("[id$=txtSteuerbarerGewinn]").value = "{profit}";
            document.querySelector("[id$=txtKapitalSchlussbilanz]").value = "{capital}";
            document.querySelector("[id$=txtGrundkapital]").value = "100000";
        }}''')
        btn = page.query_selector("[id$=btnSubmit]")
        with page.expect_response(lambda r: "kapitalgesellschaften" in r.url and r.request.method == "POST") as resp_info:
            btn.click()
        body = resp_info.value.text()
        gewinn = parse_val("txtGewinnSteuerbetrag", body)
        kapital_val = parse_val("txtKapitalSteuerbetrag", body)
        bs = parse_val("txtSteuerbetragBs", body)
        # Total profit tax (OECD 1200) is cantonal/communal profit tax (gewinn) + direct federal tax (bs)
        cit_1200 = round(gewinn + bs, 2)
        cap_4200 = round(kapital_val, 2)
        print(json.dumps({"1200": cit_1200, "4200": cap_4200}), flush=True)
    except Exception as e:
        print(json.dumps({"error": str(e), "1200": 0.0, "4200": 0.0}), flush=True)

browser.close()
pw.stop()
"""

_proc = None


def _eval_calc(profit, capital):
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

    _proc.stdin.write(json.dumps({"profit": profit, "capital": capital}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Worker returned empty output")
    res = json.loads(out)
    if "error" in res and res.get("1200") == 0.0 and res.get("4200") == 0.0:
        raise FetchError(f"Worker calculation error: {res['error']}")
    return res


def snap(x):
    return max(0, int(round(x)))


def run(case):
    profit = snap(case.get("profit", 0))
    capital = snap(case.get("capital", 500000))
    inp = {"profit": profit, "capital": capital}

    def get():
        res = _eval_calc(profit, capital)
        return json.dumps({"url": URL, "inputs": inp, "result": res}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))["result"]
        return {
            "1200": float(d.get("1200", 0.0)),
            "4200": float(d.get("4200", 0.0)),
        }

    return cached(ID, inp, get, parse, ext="json")
