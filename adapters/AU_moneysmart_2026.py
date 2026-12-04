"""Australia: ASIC Moneysmart income tax calculator (2026-27). Kind js-app."""
import atexit, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "AU_moneysmart_2026"
URL = "https://moneysmart.gov.au/work-and-tax/income-tax-calculator"
META = {
    "id": ID, "country": "AU", "tax": "personal_income_tax", "tax_year": "2026-2027",
    "model_year": 2026, "url": URL, "kind": "js-app", "currency": "AUD",
    "headings": {"1100": "ResultIncomeTax.payable + ResultIncomeTax.mlevyPayable (income tax + Medicare levy, AUD)"},
    "families": [{"name": "single", "income_key": "wages", "case": {"age": 35}}],
    "range": [10000, 250000], "step": 1, "edges": [18200, 27222, 34027, 45000, 135000, 190000],
    "law_urls": [], "law_keywords": ["income tax", "Medicare levy", "tax-free threshold", "2026-27"],
}
INPUTS = {
    "fy": "2026-2027 (Australian income year)",
    "grossIncome": "wages (annual gross salary/wages, AUD)",
    "grossIncomeFreq": "1 (annually)",
    "otherIncome": "0 (other taxable income)",
}

_WORKER_CODE = """
import json, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.route("**/*", lambda r: r.abort())
    loaded = False
    for line in sys.stdin:
        req = json.loads(line)
        if not loaded:
            page.set_content(req["html"], wait_until="domcontentloaded")
            loaded = True
        res = page.evaluate('''(inp) => {
            document.getElementById("fy").value = inp.fy;
            document.getElementById("grossIncome").value = String(inp.wages);
            document.getElementById("grossIncomeFreq").value = "1";
            document.getElementById("otherIncome").value = "0";
            SetInputs();
            GetCalculations();
            return {
                payable: Number(ResultIncomeTax.payable || 0),
                mlevy: Number(ResultIncomeTax.mlevyPayable || 0)
            };
        }''', req["inp"])
        print(json.dumps(res), flush=True)
    b.close()
"""
_proc = None
_cached_html = None


def _build_html():
    global _cached_html
    if _cached_html is not None:
        return _cached_html
    st, body = fetch(URL)
    if st != 200:
        raise FetchError(f"AU_moneysmart HTML HTTP {st}")
    html = body.decode("utf-8", "replace")
    def _inline(m):
        src = m.group(1)
        if "static.moneysmart.gov.au" not in src:
            return ""
        sst, sbody = fetch(src)
        if sst != 200:
            raise FetchError(f"AU_moneysmart JS {src} HTTP {sst}")
        js = sbody.decode("utf-8", "replace").replace("</script", "<\\/script")
        return f"<script>{js}</script>"
    html = re.sub(r'<script[^>]+src=["\']([^"\']+)["\'][^>]*>\s*</script>', _inline, html)
    _cached_html = html
    return html


def _eval_dom(wages):
    global _proc
    html = _build_html()
    if _proc is None or _proc.poll() is not None:
        home = os.path.expanduser("~")
        env = dict(os.environ)
        libs = "%s/pw/libs/usr/lib/x86_64-linux-gnu:%s/pw/libs/lib/x86_64-linux-gnu" % (home, home)
        env["LD_LIBRARY_PATH"] = libs + (":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
        env["PLAYWRIGHT_BROWSERS_PATH"] = "%s/.cache/ms-playwright" % home
        _proc = subprocess.Popen([home + "/pw/venv/bin/python", "-c", _WORKER_CODE],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        atexit.register(lambda p=_proc: (p.stdin.close(), p.wait(timeout=5)) if p.poll() is None else None)
    _proc.stdin.write(json.dumps({"html": html, "inp": {"fy": "2026-2027", "wages": wages}}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Playwright worker returned empty output")
    return json.loads(out)


def snap(x):
    return int(round(x))


def run(case):
    wages = snap(case.get("wages", 0))
    inp = {"fy": "2026-2027", "wages": wages}
    def get():
        res = _eval_dom(wages)
        return json.dumps({"url": URL, "inputs": inp, "result": res}, indent=2).encode("utf-8")
    def parse(b):
        d = json.loads(b.decode("utf-8"))["result"]
        return {"1100": round(float(d.get("payable", 0.0)) + float(d.get("mlevy", 0.0)), 2)}
    return cached(ID, inp, get, parse, ext="json")
