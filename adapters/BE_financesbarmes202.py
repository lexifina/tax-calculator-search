"""Belgium: SPF Finances — Barèmes du précompte professionnel au 1er janvier 2012 (Barèmes 2012.pdf).
Fixed-point adapter (points=True) parsing Barème I (single) and Barème II (married one-earner), Colonne (2) employee remunerations.
"""
import os
import re
import subprocess
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "BE_financesbarmes202"
URL = "https://finances.belgium.be/sites/default/files/downloads/Barèmes 2012.pdf"
ONSS_EMPLOYEE_RATE = 0.1307

RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
PDF_PATH = os.path.join(RAW_DIR, "doc.pdf")
TXT_PATH = os.path.join(RAW_DIR, "source.txt")

GRID_COL1 = [2400.0 + 270.0 * i for i in range(19)] + [7500.0]

META = {
    "id": ID,
    "country": "BE",
    "tax": "Barèmes du précompte professionnel 2012 — Barèmes I & II",
    "url": URL,
    "tax_year": "2012",
    "kind": "pdf-example",
    "model_year": 2025,
    "points": True,
    "headings": {"1100": "precompte_professionnel_annuel"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "married_one_earner", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": []}},
    ],
    "range": [33000, 104000],
    "step": 3700,
}

INPUTS = {
    "remuneration_imposable_mensuelle_col1": "wages",
    "bareme_ii_conjoint_sans_revenus": "married",
}

_POINTS_CACHE = None


def _ensure_txt():
    if os.path.exists(TXT_PATH) and os.path.getsize(TXT_PATH) > 1000:
        return TXT_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    target_pdf = PDF_PATH
    if not os.path.exists(target_pdf):
        alt_pdf = os.path.join(RAW_DIR, "source.pdf")
        if os.path.exists(alt_pdf):
            target_pdf = alt_pdf
        else:
            import net
            u_enc = urllib.parse.quote(URL, safe=":/%?&=")
            st, data = net.fetch(u_enc)
            if st != 200:
                raise RuntimeError(f"Fetch failed with status {st}")
            with open(target_pdf, "wb") as f:
                f.write(data)
    subprocess.run(["pdftotext", "-layout", target_pdf, TXT_PATH], check=True)
    return TXT_PATH


def _parse_tables():
    txt_path = _ensure_txt()
    with open(txt_path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    b1, b2 = {}, {}
    sec = 0
    for ln in lines:
        if "BAREME I" in ln and "BAREME II" not in ln and "BAREME III" not in ln:
            sec = 1
        elif "BAREME II" in ln and "BAREME III" not in ln:
            sec = 2
        elif "BAREME III" in ln:
            sec = 3
        if sec in (1, 2):
            for chunk in re.split(r"\s{6,}", ln.strip()):
                nums = [float(x.replace(",", ".")) for x in re.findall(r"\d+,\d{2}", chunk)]
                if len(nums) == 4 and abs(nums[0] % 15.0) < 1e-6 and nums[0] > nums[1]:
                    (b1 if sec == 1 else b2)[round(nums[0], 2)] = nums[1]
    return b1, b2


def _load_points():
    global _POINTS_CACHE
    if _POINTS_CACHE is not None:
        return _POINTS_CACHE
    b1, b2 = _parse_tables()
    pts = []
    for married, tbl, fam in [(False, b1, "single"), (True, b2, "married_one_earner")]:
        for col1 in GRID_COL1:
            c1 = round(col1, 2)
            if c1 not in tbl:
                raise KeyError(f"Missing col1={c1} in {fam}")
            wages_yr = round((c1 * 12.0) / (1.0 - ONSS_EMPLOYEE_RATE), 2)
            pp_yr = round(tbl[c1] * 12.0, 2)
            case = {
                "wages": wages_yr,
                "age": 40,
                "married": married,
                "children": [],
            }
            if married:
                case["spouse"] = {"wages": 0}
            pts.append({
                "family": fam,
                "case": case,
                "outputs": {"precompte_professionnel_annuel": pp_yr},
            })
    _POINTS_CACHE = pts
    return pts


def points():
    return [{"family": p["family"], "case": dict(p["case"]), "amount": p["case"]["wages"], "edges": []} for p in _load_points()]


def _key(case):
    return (round(float(case.get("wages", 0)), 2), bool(case.get("married", False)), len(case.get("children") or []))


def run(case):
    src = _ensure_txt()
    k = _key(case)
    for p in _load_points():
        if _key(p["case"]) == k:
            return {"outputs": dict(p["outputs"]), "raw_file": src}
    raise KeyError(f"Point not in published table grid: {case}")


def snap(x):
    return round(float(x), 2)
