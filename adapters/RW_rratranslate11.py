"""Rwanda: Rwanda Revenue Authority (RRA) VAT Summary Calculator.
Client-side JS calculator running in headless Chromium.
case_kind: supply, heading 5111 (Value Added Tax at 18%).
"""
import atexit, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError
import net

ID = "RW_rratranslate11"
URL = "https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-vat-calculator"
META = {
    "id": ID,
    "country": "RW",
    "tax": "Value Added Tax (Rwanda Revenue Authority VAT Summary Calculator)",
    "tax_year": "undated",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "case_kind": "supply",
    "currency": "RWF",
    "headings": {
        "5111": "VAT on Taxable Sales (L35) / VAT Due (L95), RWF",
    },
    "families": [
        {
            "name": "sale",
            "income_key": "net",
            "case": {"kind": "supply", "good": "other", "flags": {"consumptionTaxRegistered": True}},
        }
    ],
    "range": [1000, 10000000],
    "step": 1000,
    "edges": [],
    "law_urls": [],
    "law_keywords": ["Value Added Tax", "VAT", "Rwanda Revenue Authority", "18%"],
}

INPUTS = {
    "l5": "net (Total Value of Supplies VAT Exclusive, RWF)",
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
            const el = document.getElementById("l5");
            el.value = String(inp.net);
            document.getElementById("btnCalc").click();
            return {
                l30: document.getElementById("l30").value,
                l35: document.getElementById("l35").value,
                l95: document.getElementById("l95").value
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
    raw_path = os.path.join(RAW, ID, "page.html")
    if os.path.exists(raw_path):
        with open(raw_path, "r", encoding="utf-8") as f:
            html = f.read()
    else:
        st, body = fetch(URL)
        if st != 200:
            raise FetchError(f"RW_rratranslate11 HTML HTTP {st}")
        html = body.decode("utf-8", "replace")
    # Remove external script tags so offline execution does not stall
    html = re.sub(r'<script[^>]+src=["\'][^"\']+["\'][^>]*>\s*</script>', "", html)
    _cached_html = html
    return html


def _eval_dom(net_amount):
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
    _proc.stdin.write(json.dumps({"html": html, "inp": {"net": net_amount}}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Playwright worker returned empty output")
    return out.encode("utf-8")


def snap(x):
    return int(round(x))


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    val = str(d.get("l95", "")).replace(",", "").strip()
    if not val:
        raise FetchError(f"Empty l95 from RRA VAT calculator: {d}")
    return {"5111": float(val)}


def run(case):
    net_val = snap(case.get("net", 0))
    key = {"net": net_val}
    return cached(ID, key, lambda: _eval_dom(net_val), _parse, ext="json")
