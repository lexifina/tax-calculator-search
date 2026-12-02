"""Rwanda: Rwanda Revenue Authority (RRA) Kinyarwanda PAYE Calculator (annual gross pay, RWF). Kind js-app."""
import atexit
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError

ID = "RW_rratranslate8"
URL = "https://www.rra.gov.rw/uko-umusoro-ubarwa/translate-to-kinyarwanda-paye-calculator"

META = {
    "id": ID,
    "country": "RW",
    "tax": "personal_income_tax",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "currency": "RWF",
    "headings": {"1100": "payeOut (PAYE, Annual mode, RWF)"},
    "families": [{"name": "single", "income_key": "wages", "case": {"age": 35}}],
    "range": [100000, 12000000],
    "step": 1,
    "edges": [720000, 1200000, 2400000],
    "law_urls": [],
    "law_keywords": ["PAYE", "personal income tax", "Rwanda Revenue Authority"],
}

INPUTS = {
    "mode": "annual (Income period)",
    "grossPay": "wages (Annual gross pay, RWF)",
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
            document.getElementById("mode").value = "annual";
            document.getElementById("grossPay").value = String(inp.wages);
            document.getElementById("btnCalc").click();
            return {
                payeOut: document.getElementById("payeOut").value,
                breakdown: document.getElementById("breakdown").textContent || ""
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
            raise FetchError(f"RW_rratranslate8 HTML HTTP {st}")
        html = body.decode("utf-8", "replace")
    # Remove external script tags so offline execution does not stall
    html = re.sub(r'<script[^>]+src=["\'][^"\']+["\'][^>]*>\s*</script>', "", html)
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
    _proc.stdin.write(json.dumps({"html": html, "inp": {"wages": wages}}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Playwright worker returned empty output")
    return out.encode("utf-8")


def snap(x):
    return int(round(x))


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    val = str(d.get("payeOut", "")).replace(",", "").strip()
    if not val:
        raise FetchError(f"Empty payeOut from RRA calculator: {d}")
    return {"1100": float(val)}


def run(case):
    wages = snap(case.get("wages", 0))
    return cached(ID, {"mode": "annual", "wages": wages}, lambda: _eval_dom(wages), _parse, ext="json")
