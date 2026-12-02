"""Slovakia: VsZP self-employed (SZCO) 2025 health insurance advance calculator. Kind js-app."""
import atexit, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "SK_vszpkalkulacka2"
URL = (
    "https://www.vszp.sk/platitelia/platenie-poistneho/kalkulacky/"
    "kalkulacka-vypocet-preddavku-poistne-roku-2025-samostatne-zarobkovo-cinne-osoby/"
    "kalkulacka-vypocet-preddavku-poistne-roku-2025-samostatne-zarobkovo-cinne-osoby.html"
)
META = {
    "id": ID,
    "country": "SK",
    "tax": "health_insurance_szco_advance",
    "tax_year": "2025",
    "model_year": 2025,
    "url": URL,
    "kind": "js-app",
    "currency": "EUR",
    "headings": {"2100": "predd (Preddavok na rok 2025, monthly EUR * 12)"},
    "families": [{"name": "self_employed", "income_key": "selfEmployment", "case": {"age": 40}}],
    "range": [2000, 120000],
    "step": 1,
    "edges": [12750],
    "law_urls": [],
    "law_keywords": ["preddavok na poistne", "580/2004", "samostatne zarobkovo"],
}
INPUTS = {
    "zaklad": "selfEmployment (annual SZCO partial tax base under s. 6, EUR)",
    "vydzp": "0 (prior health insurance expense added back)",
    "vydsp": "0 (prior social insurance expense added back)",
    "mesiac": "12 (months of business operation)",
}

_WORKER_CODE = """
import json, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.route("**/*", lambda r: r.abort())
    for line in sys.stdin:
        req = json.loads(line)
        page.set_content(req["html"], wait_until="domcontentloaded")
        for k, v in req["form"].items():
            page.fill("#" + k, str(v))
        page.click("input[name=\\"btnSubmit\\"]")
        print(json.dumps({"predd": page.input_value("#predd")}), flush=True)
    b.close()
"""
_proc = None


def _eval_dom(html, form):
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
    _proc.stdin.write(json.dumps({"html": html, "form": form}) + "\n")
    _proc.stdin.flush()
    out = _proc.stdout.readline()
    if not out:
        raise FetchError("Playwright worker returned empty output")
    return json.loads(out)["predd"]


def snap(x):
    return int(round(x))


def run(case):
    z = round(float(case.get("selfEmployment", 0.0)), 2)
    form = {"zaklad": "%.2f" % z, "vydzp": "0", "vydsp": "0", "mesiac": "12"}

    def get():
        st, b = fetch(URL)
        if st != 200:
            raise FetchError("HTTP %s" % st)
        predd = _eval_dom(b.decode("utf-8", "replace"), form)
        if not predd:
            raise FetchError("missing #predd value from VsZP calculator")
        return json.dumps({"url": URL, "form": form, "predd_monthly": predd}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"2100": round(float(d["predd_monthly"]) * 12.0, 2)}

    return cached(ID, {"form": form, "tax_year": "2025"}, get, parse, ext="json")
