"""Sweden: Skatteverket preliminary A-tax monthly withholding table 2026 (allmanna-tabeller-manad.txt).
URL: https://www.skatteverket.se/download/18.1522bf3f19aea8075ba5af/1765287119989/allmanna-tabeller-manad.txt
Fixed-point adapter (40 rows from Tabell 31 — Stockholm 30.62% municipal + burial rate — across
employee age < 67, senior employee age >= 67, and pensioner age >= 67)."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "SE_skatteverket_4c64"
URL = "https://www.skatteverket.se/download/18.1522bf3f19aea8075ba5af/1765287119989/allmanna-tabeller-manad.txt"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
RAW_PATH = os.path.join(RAW_DIR, "page.html")
TABELLNR = "31"

META = {
    "id": ID,
    "country": "SE",
    "tax": "preliminary A-tax monthly withholding table (allmänna skattetabeller — månadslön, tabell 31 txt)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": URL,
    "currency": "SEK",
    "points": True,
    "headings": {
        "1100": "Annualized preliminary A-tax withholding (12 x monthly table column, SEK)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 40}},
        {"name": "senior_employee", "income_key": "wages", "case": {"age": 70}},
        {"name": "pension", "income_key": "pension", "case": {"age": 70}},
    ],
    "range": [24000, 1440000],
    "step": 12,
    "edges": [],
    "law_urls": ["https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/skatteforfarandelag-20111244_sfs-2011-1244/"],
    "law_keywords": ["skattetabell", "preliminär A-skatt", "skatteavdrag", "jobbskatteavdrag", "grundavdrag"],
    "note": "Official Skatteverket fixed-width monthly A-tax table file (allmanna-tabeller-manad.txt, Tabell 31 = 30.51%-31.50%, matching Stockholm 30.62%); 40 sampled points.",
}

INPUTS = {
    "inkomst (månadslön kr, chars 6-19)": "wages / 12 (employee, senior_employee) | pension / 12 (pension)",
    "kolumn 1 / 3 / 2 (chars 20-34)": "kolumn 1 (wages age 40) | kolumn 3 (wages age 70) | kolumn 2 (pension age 70) -> heading 1100 = 12 x monthly tax",
    "tabell": "30B31 / 30%31 (Tabell 31)",
}

_POINTS_CACHE = None


def _ensure_text():
    if os.path.exists(RAW_PATH) and os.path.getsize(RAW_PATH) > 10000:
        with open(RAW_PATH, "r", encoding="utf-8-sig", errors="replace") as f:
            return f.read()
    os.makedirs(RAW_DIR, exist_ok=True)
    body, status, _ = net.fetch(URL, method="GET", timeout=45)
    if status != 200 or len(body) < 10000:
        raise FetchError(f"HTTP {status} fetching Skatteverket table")
    with open(RAW_PATH, "wb") as f:
        f.write(body)
    return body.decode("utf-8-sig", errors="replace")


def _load_points():
    global _POINTS_CACHE
    if _POINTS_CACHE is not None:
        return _POINTS_CACHE
    txt = _ensure_text()
    b_rows = []
    pct_rows = []
    p_b = f"30B{TABELLNR}"
    p_pct = f"30%{TABELLNR}"
    for line in txt.splitlines():
        if len(line) < 34:
            continue
        tag = line[0:5]
        if tag not in (p_b, p_pct):
            continue
        lo_s = line[5:12].strip()
        hi_s = line[12:19].strip()
        lo = int(lo_s)
        hi = int(hi_s) if hi_s else None
        k1 = int(line[19:24].strip())
        k2 = int(line[24:29].strip())
        k3 = int(line[29:34].strip())
        if tag == p_b:
            b_rows.append((lo, hi, k1, k2, k3))
        else:
            pct_rows.append((lo, hi, k1, k2, k3))

    if len(b_rows) < 400:
        raise FetchError(f"Expected >=400 rows in {p_b}, got {len(b_rows)}")

    def sample_b(k):
        # Skip row 0 (1..2000 -> 0 tax) only after keeping index 0 as low anchor
        return [round(i * (len(b_rows) - 1) / (k - 1)) for i in range(k)]

    pts = []
    # 16 employee points (14 from 30B31 + 2 high-income from 30%31)
    for idx in sample_b(14):
        lo, hi, k1, k2, k3 = b_rows[idx]
        m = hi
        pts.append({
            "family": "employee",
            "case": {"age": 40, "wages": m * 12},
            "amount": m * 12,
            "outputs": {"1100": float(k1 * 12)},
        })
    for m in (95000, 120000):
        for lo, hi, k1, k2, k3 in pct_rows:
            if lo <= m <= (hi or 10**12):
                pts.append({
                    "family": "employee",
                    "case": {"age": 40, "wages": m * 12},
                    "amount": m * 12,
                    "outputs": {"1100": float(((m * k1) // 100) * 12)},
                })
                break

    # 12 senior_employee points (wages, age 70, kolumn 3)
    for idx in sample_b(12):
        lo, hi, k1, k2, k3 = b_rows[idx]
        m = hi
        pts.append({
            "family": "senior_employee",
            "case": {"age": 70, "wages": m * 12},
            "amount": m * 12,
            "outputs": {"1100": float(k3 * 12)},
        })

    # 12 pension points (pension, age 70, kolumn 2)
    for idx in sample_b(12):
        lo, hi, k1, k2, k3 = b_rows[idx]
        m = hi
        pts.append({
            "family": "pension",
            "case": {"age": 70, "pension": m * 12},
            "amount": m * 12,
            "outputs": {"1100": float(k2 * 12)},
        })

    _POINTS_CACHE = pts
    return pts


def points():
    return [
        {"family": p["family"], "case": dict(p["case"]), "amount": p["amount"], "edges": []}
        for p in _load_points()
    ]


def _key(case):
    is_p = bool(case.get("pension"))
    amt = int(round(case["pension"] if is_p else case.get("wages", 0)))
    return (is_p, int(case.get("age", 40)), amt)


def run(case):
    target = _key(case)
    for p in _load_points():
        if _key(p["case"]) == target:
            return {"outputs": dict(p["outputs"]), "raw_file": RAW_PATH}
    raise FetchError(f"No Skatteverket table point for {target}")


def snap(x):
    return int(round(x / 12.0)) * 12
