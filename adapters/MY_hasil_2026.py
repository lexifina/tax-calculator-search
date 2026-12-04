"""Malaysia: LHDN (HASiL) Kalkulator PCB Plus (2026 Monthly Tax Deduction / Annual Tax). Kind js-app."""
import atexit, json, os, re, shlex, subprocess, sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _base import cached
from net import fetch, FetchError

ID = "MY_hasil_2026"
GATE_URL = "https://calcpcbplus.hasil.gov.my/HITS_CE/?lang=EN"
URL = "https://calcpcbplus.hasil.gov.my/HITS_CE/x2026?FRS_REC=true&PRV_YEAR=false"

META = {
    "id": ID,
    "country": "MY",
    "tax": "paye_mtd_kalkulator_pcb",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "js-app",
    "currency": "MYR",
    "headings": {"1100": "Total MTD/Annual Tax (RM)"},
    "families": [
        {"name": "employee_single", "income_key": "wages", "case": {"age": 35, "married": False}},
        {"name": "employee_married_2ch", "income_key": "wages", "case": {"age": 35, "married": True, "children": [8, 12]}},
    ],
    "range": [30000, 240000],
    "step": 12,
    "edges": [35000, 50000, 70000, 100000],
    "law_urls": [
        "https://www.hasil.gov.my/en/individu/kadar-cukai/",
        "https://www.hasil.gov.my/en/individu/rebat/",
    ],
    "law_keywords": ["Potongan Cukai Bulanan", "PCB", "Monthly Tax Deduction", "MTD", "KWSP", "Rebat"],
}

INPUTS = {
    "Month_Taxpayer_En": "JANUARY (Previously Not Employed in the Current Year, full 12-month projection)",
    "Status4_Taxpayer_En": "RESIDENT",
    "indv_oku": "NO",
    "status_kawin": "MARRIED AND SPOUSE NOT WORKING if married else SINGLE/SPOUSE DO NOT CLAIM",
    "pasangan_oku": "NO (when married)",
    "ChildUnder18_100": "count of children with age < 18 (100% RM 2,000 child relief each)",
    "Input_MonthIncome": "round(snap(wages) / 12, 2) (monthly gross remuneration, RM)",
    "Input_KWSP": "round(monthly_wages * 0.11, 2) if age < 60 else 0.00 (statutory employee EPF, relief capped at RM 4,000/yr)",
    "Input_PERKESO_CONTRIBUTION3": "min(annual SOCSO+EIS, 350.00) under Act 4 Third Sch. / Act 800 Second Sch. (ages < 60, RM 6,000/mo ceiling)",
}

_WORKER_CODE = """
import json, re, sys, time
from playwright.sync_api import sync_playwright

URL = "https://calcpcbplus.hasil.gov.my/HITS_CE/x2026?FRS_REC=true&PRV_YEAR=false"
last_req = [0.0]

def throttle():
    dt = time.monotonic() - last_req[0]
    if dt < 2.05:
        time.sleep(2.05 - dt)
    last_req[0] = time.monotonic()

def norm(s):
    return " ".join((s or "").split()).upper()

def ensure_dd(pg, sel, target):
    want = norm(target)
    dd = pg.locator(sel)
    dd.wait_for(state="visible", timeout=15000)
    cur = norm((dd.inner_text() or "").splitlines()[0] if dd.inner_text() else "")
    if cur != want:
        dd.click()
        pg.wait_for_timeout(160)
        opts = pg.locator(".dropdown-popup-row:visible")
        n = opts.count()
        clicked = False
        for i in range(n):
            txt = norm(opts.nth(i).inner_text())
            if txt == want:
                opts.nth(i).click()
                clicked = True
                break
        if not clicked:
            for i in range(n):
                txt = norm(opts.nth(i).inner_text())
                if txt.startswith(want):
                    opts.nth(i).click()
                    clicked = True
                    break
        if not clicked:
            raise RuntimeError(f"Dropdown {sel}: option {target!r} not found among {n} visible rows")
        pg.wait_for_timeout(160)
    after = norm((dd.inner_text() or "").splitlines()[0] if dd.inner_text() else "")
    if after != want and not after.startswith(want):
        raise RuntimeError(f"Dropdown {sel}: got {after!r}, want {want!r}")

def fill_rm(pg, sel, amount_rm):
    cents = int(round(float(amount_rm) * 100))
    cents_str = str(max(0, cents))
    loc = pg.locator(sel)
    loc.wait_for(state="visible", timeout=15000)
    for attempt in range(3):
        loc.click()
        pg.keyboard.press("Control+A")
        pg.keyboard.press("Backspace")
        if cents > 0:
            pg.keyboard.type(cents_str)
        else:
            pg.keyboard.type("0")
        pg.keyboard.press("Tab")
        pg.wait_for_timeout(150)
        got = float((loc.input_value() or "0").replace(",", ""))
        if abs(got - round(float(amount_rm), 2)) <= 0.01:
            return got
    raise RuntimeError(f"Currency input {sel} mismatch: got {got}, want {amount_rm}")

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context()
    pg = ctx.new_page()
    throttle()
    pg.goto(URL, wait_until="networkidle", timeout=35000)
    body_low = (pg.title() + " " + pg.locator("body").inner_text()[:1000]).lower()
    if any(w in body_low for w in ("verify you are human", "bot challenge", "access denied")):
        print(json.dumps({"error": "refused_or_challenge"}), flush=True)
        sys.exit(0)
    eng = pg.locator("#b2-English")
    if eng.count() > 0 and eng.first.is_visible():
        eng.first.click()
        pg.wait_for_timeout(300)
    pg.locator("#b4-Month_Taxpayer_En").wait_for(state="visible", timeout=20000)
    pg.wait_for_timeout(250)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        try:
            upd = pg.locator("#b21-Update")
            if upd.count() > 0 and upd.first.is_visible():
                upd.first.click()
                pg.locator("#b21-ResidentCalculate").wait_for(state="visible", timeout=15000)
                pg.wait_for_timeout(200)

            ensure_dd(pg, "#b4-Month_Taxpayer_En", "JANUARY")
            ensure_dd(pg, "#b4-Status4_Taxpayer_En", "RESIDENT")
            ensure_dd(pg, "#b4-indv_oku", "NO")
            ensure_dd(pg, "#b4-status_kawin", req["status_kawin"])
            if req["married"]:
                pg.wait_for_timeout(150)
                ensure_dd(pg, "#b4-pasangan_oku", "NO")

            ch_loc = pg.locator("#b4-ChildUnder18_100")
            ch_loc.wait_for(state="visible", timeout=10000)
            ch_loc.click()
            pg.keyboard.press("Control+A")
            pg.keyboard.press("Backspace")
            ch_loc.fill(str(int(req["ChildUnder18_100"])))
            pg.keyboard.press("Tab")
            pg.wait_for_timeout(80)

            got_inc = fill_rm(pg, "#b11-Input_Monthly_SalaryGross", req["Input_MonthIncome"])
            got_epf = fill_rm(pg, "#b11-Input_KWSP", req["Input_KWSP"])
            got_perkeso = fill_rm(pg, "#b16-Input_PERKESO_CONTRIBUTION3", req["Input_PERKESO_CONTRIBUTION3"])
            pg.wait_for_timeout(150)

            throttle()
            pg.locator("#b21-ResidentCalculate").click()
            pg.locator("#b20-PCBYear16").wait_for(state="visible", timeout=15000)
            pg.wait_for_timeout(350)

            yr_txt = pg.locator("#b20-PCBYear16").inner_text().strip()
            mo_txt = pg.locator("#b20-TableTotal").inner_text().strip()
            m_yr = re.search(r"Total\\s+MTD/Annual\\s+Tax\\s*RM\\s*([\\d,]+\\.\\d{2})", yr_txt, re.I)
            m_mo = re.search(r"([\\d,]+\\.\\d{2})\\s*$", mo_txt)
            if not m_yr:
                raise RuntimeError(f"Could not parse PCBYear16: {yr_txt!r}")
            annual_mtd = float(m_yr.group(1).replace(",", ""))
            jan_mtd = float(m_mo.group(1).replace(",", "")) if m_mo else None
            print(json.dumps({
                "total_annual_mtd": annual_mtd,
                "january_mtd": jan_mtd,
                "pcb_year_note": yr_txt,
                "table_total_text": mo_txt,
                "verified_month_income": got_inc,
                "verified_kwsp": got_epf,
                "verified_perkeso": got_perkeso,
            }), flush=True)
        except Exception as e:
            print(json.dumps({"error": str(e)}), flush=True)
    b.close()
"""

_PROC = None
_GATE_OK = False


def _worker():
    global _PROC, _GATE_OK
    if not _GATE_OK:
        fetch(GATE_URL)
        _GATE_OK = True
    if _PROC is None or _PROC.poll() is not None:
        cmd = "source ~/pw/env.sh && exec ~/pw/venv/bin/python -u -c " + shlex.quote(_WORKER_CODE)
        _PROC = subprocess.Popen(
            ["bash", "-lc", cmd],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
    return _PROC


@atexit.register
def _cleanup():
    global _PROC
    if _PROC is not None and _PROC.poll() is None:
        try:
            _PROC.stdin.close()
            _PROC.wait(timeout=5)
        except Exception:
            _PROC.terminate()


def snap(x):
    return int(round(float(x) / 12.0)) * 12


def _count_children_under_18(ch_raw):
    if isinstance(ch_raw, int) and not isinstance(ch_raw, bool):
        return max(0, ch_raw)
    if isinstance(ch_raw, (list, tuple)):
        return sum(1 for a in ch_raw if int(a) < 18)
    return 0


def _socso_eis_annual(annual_wages, age):
    if age >= 60 or annual_wages <= 0:
        return 0.0
    w = (int(annual_wages) + 11) // 12
    if w <= 30:
        socso_sen = 10
    elif w <= 50:
        socso_sen = 20
    elif w <= 70:
        socso_sen = 30
    elif w <= 100:
        socso_sen = 40
    elif w <= 140:
        socso_sen = 60
    elif w <= 200:
        socso_sen = 85
    else:
        socso_sen = (min(((w + 99) // 100) * 100, 6000) - 50) // 2
    if age < 18:
        eis_sen = 0
    elif w <= 30:
        eis_sen = 5
    elif w <= 50:
        eis_sen = 10
    elif w <= 70:
        eis_sen = 15
    elif w <= 100:
        eis_sen = 20
    elif w <= 140:
        eis_sen = 25
    elif w <= 200:
        eis_sen = 35
    else:
        eis_sen = (min(((w + 99) // 100) * 100, 6000) - 50) // 5
    return min(round(12 * (socso_sen + eis_sen) / 100.0, 2), 350.0)


def run(case):
    annual_wages = snap(case.get("wages", 0.0))
    monthly_wages = round(annual_wages / 12.0, 2)
    age = int(case.get("age", 35) or 35)
    married = bool(case.get("married", False))
    kids = _count_children_under_18(case.get("children"))
    monthly_kwsp = round(monthly_wages * 0.11, 2) if age < 60 else 0.0
    annual_perkeso = _socso_eis_annual(annual_wages, age)

    form = {
        "Month_Taxpayer_En": "JANUARY",
        "Status4_Taxpayer_En": "RESIDENT",
        "indv_oku": "NO",
        "married": married,
        "status_kawin": "MARRIED AND SPOUSE NOT WORKING" if married else "SINGLE/SPOUSE DO NOT CLAIM",
        "pasangan_oku": "NO" if married else None,
        "ChildUnder18_100": kids,
        "Input_MonthIncome": monthly_wages,
        "Input_KWSP": monthly_kwsp,
        "Input_PERKESO_CONTRIBUTION3": annual_perkeso,
    }

    def get():
        proc = _worker()
        proc.stdin.write(json.dumps(form) + "\n")
        proc.stdin.flush()
        resp = proc.stdout.readline()
        if not resp:
            raise FetchError("MY_hasil Playwright worker exited unexpectedly")
        out = json.loads(resp)
        if "error" in out:
            raise FetchError("MY_hasil calculation error: %s" % out["error"])
        if "total_annual_mtd" not in out:
            raise FetchError("MY_hasil missing total_annual_mtd: %s" % resp.strip())
        return json.dumps({"url": URL, "form": form, "result": out}, indent=2).encode("utf-8")

    def parse(b):
        d = json.loads(b.decode("utf-8"))
        return {"1100": round(float(d["result"]["total_annual_mtd"]), 2)}

    return cached(ID, {"form": form, "tax_year": "2026"}, get, parse, ext="json")
