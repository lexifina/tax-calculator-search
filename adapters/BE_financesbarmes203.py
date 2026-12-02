"""Belgium: SPF Finances — Barèmes du précompte professionnel 2013 (Barèmes 2013.pdf).
URL: https://finances.belgium.be/sites/default/files/downloads/Barèmes 2013.pdf
Fixed-point adapter (40 points across Barème I and Barème II for single/married employees and pensioners).
Monthly précompte professionnel from Colonne (2) (travailleurs) and Colonne (4) (pensions) annualized 12x.
Taxable monthly remuneration in Colonne (1) is gross remuneration net of mandatory employee ONSS (13.07%).
"""
import os
import re
import subprocess
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "BE_financesbarmes203"
URL = "https://finances.belgium.be/sites/default/files/downloads/Barèmes 2013.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
TXT_PATH = os.path.join(RAW_DIR, "source.txt")
DOC_PATH = os.path.join(RAW_DIR, "doc.pdf")

ONSS_RATE = 0.1307

FAMILIES = [
    {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    {"name": "married_0c", "income_key": "wages", "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": []}},
    {"name": "pension_single", "income_key": "pension", "case": {"age": 68, "married": False, "children": []}},
    {"name": "pension_married", "income_key": "pension", "case": {"age": 68, "married": True, "spouse": {"wages": 0}, "children": []}},
]

META = {
    "id": ID,
    "country": "BE",
    "tax": "Barèmes du précompte professionnel 2013 (Annexe III AR/CIR 92)",
    "tax_year": "2013 (applicable à partir du 1er janvier 2013)",
    "model_year": 2013,
    "kind": "pdf-example",
    "url": URL,
    "currency": "EUR",
    "points": True,
    "headings": {
        "1100": "12 * précompte professionnel mensuel (Barèmes I et II, Colonne 2 rémunérations ou Colonne 4 pensions, EUR)",
    },
    "families": FAMILIES,
    "range": [10000, 100000],
    "step": 1,
    "edges": [],
    "law_urls": [URL],
    "law_keywords": ["précompte professionnel", "barèmes", "rémunérations", "pensions"],
}

INPUTS = {
    "age": "age (40 for wage earners, 68 for pensioners)",
    "married": "married (False -> Barème I isolés/deux conjoints avec revenus, True -> Barème II conjoint sans revenus)",
    "children": "children ([] = charges de famille de base)",
    "wages": "annual gross wages -> monthly taxable = round(wages * (1 - 0.1307) / 12, 2)",
    "pension": "annual pension -> monthly taxable = round(pension / 12, 2)",
}

_POINTS_CACHE = None


def _ensure_txt():
    if os.path.exists(TXT_PATH):
        return TXT_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    if not os.path.exists(DOC_PATH):
        u_enc = urllib.parse.quote(URL, safe=":/%?&=")
        st, data = net.fetch(u_enc)
        if st != 200:
            raise FetchError(f"Fetch failed with status {st}")
        with open(DOC_PATH, "wb") as f:
            f.write(data)
    subprocess.run(["pdftotext", "-layout", DOC_PATH, TXT_PATH], check=True)
    return TXT_PATH


def _load_points():
    global _POINTS_CACHE
    if _POINTS_CACHE is not None:
        return _POINTS_CACHE

    txt_file = _ensure_txt()
    with open(txt_file, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    pages = text.split("\x0c")

    def parse_pages(page_list):
        records = {}
        for p in page_list:
            lines = p.splitlines()
            cols = []
            header_idx = None
            for idx, l in enumerate(lines):
                if "(1)" in l and "(2)" in l:
                    header_idx = idx
                    matches = list(re.finditer(r"\(([1-4])\)", l))
                    cols = [(int(m.group(1)), m.start(), m.end()) for m in matches]
                    break
            if not cols:
                continue
            bounds = []
            for i in range(len(cols) - 1):
                bounds.append((cols[i][2] + cols[i + 1][1]) / 2.0)

            for l in lines[header_idx + 1:]:
                if not l.strip() or "BAREME" in l:
                    continue
                tokens = list(re.finditer(r"\b\d+,\d\d\b", l))
                if not tokens:
                    continue
                row_l = {}
                row_r = {}
                for t in tokens:
                    pos = (t.start() + t.end()) / 2.0
                    col_idx = 0
                    while col_idx < len(bounds) and pos > bounds[col_idx]:
                        col_idx += 1
                    val = float(t.group(0).replace(",", "."))
                    if col_idx < len(cols):
                        target_col = cols[col_idx][0]
                        if col_idx < 4:
                            row_l[target_col] = val
                        else:
                            row_r[target_col] = val
                if 1 in row_l:
                    records[row_l[1]] = row_l
                if 1 in row_r:
                    records[row_r[1]] = row_r
        return records

    b1 = parse_pages(pages[0:8])
    b2 = parse_pages(pages[8:16])

    # 10 single wage cases (Barème I, Colonne 2)
    w_single = [1500.0, 1800.0, 2100.0, 2400.0, 2700.0, 3000.0, 3600.0, 4200.0, 5010.0, 6000.0]
    # 10 married wage cases (Barème II, Colonne 2)
    w_married = [2100.0, 2400.0, 2700.0, 3000.0, 3300.0, 3600.0, 4200.0, 4800.0, 5400.0, 6000.0]
    # 10 single pension cases (Barème I, Colonne 4)
    p_single = [1500.0, 1800.0, 2100.0, 2400.0, 2700.0, 3000.0, 3600.0, 4200.0, 5010.0, 6000.0]
    # 10 married pension cases (Barème II, Colonne 4)
    p_married = [2100.0, 2400.0, 2700.0, 3000.0, 3300.0, 3600.0, 4200.0, 4800.0, 5400.0, 6000.0]

    pts = []
    for c1 in w_single:
        row = b1[c1]
        ann_w = round((c1 * 12.0) / (1.0 - ONSS_RATE), 2)
        tax = round(row[2] * 12.0, 2)
        pts.append({
            "family": "single",
            "case": {"age": 40, "married": False, "children": [], "wages": ann_w},
            "amount": ann_w,
            "outputs": {"1100": tax},
        })

    for c1 in w_married:
        row = b2[c1]
        ann_w = round((c1 * 12.0) / (1.0 - ONSS_RATE), 2)
        tax = round(row[2] * 12.0, 2)
        pts.append({
            "family": "married_0c",
            "case": {"age": 40, "married": True, "spouse": {"wages": 0}, "children": [], "wages": ann_w},
            "amount": ann_w,
            "outputs": {"1100": tax},
        })

    for c1 in p_single:
        row = b1[c1]
        ann_p = round(c1 * 12.0, 2)
        tax = round(row[4] * 12.0, 2)
        pts.append({
            "family": "pension_single",
            "case": {"age": 68, "married": False, "children": [], "pension": ann_p},
            "amount": ann_p,
            "outputs": {"1100": tax},
        })

    for c1 in p_married:
        row = b2[c1]
        ann_p = round(c1 * 12.0, 2)
        tax = round(row[4] * 12.0, 2)
        pts.append({
            "family": "pension_married",
            "case": {"age": 68, "married": True, "spouse": {"wages": 0}, "children": [], "pension": ann_p},
            "amount": ann_p,
            "outputs": {"1100": tax},
        })

    _POINTS_CACHE = pts
    return pts


def points():
    return [
        {"family": p["family"], "case": dict(p["case"]), "amount": p["amount"], "edges": []}
        for p in _load_points()
    ]


def _key(c):
    return (
        int(c.get("age", 40)),
        bool(c.get("married", False)),
        len(c.get("children") or []),
        int(round(c.get("wages", 0))),
        int(round(c.get("pension", 0))),
    )


def run(case):
    target = _key(case)
    for p in _load_points():
        if _key(p["case"]) == target:
            return {"outputs": dict(p["outputs"]), "raw_file": TXT_PATH}
    raise FetchError(f"No BE Barèmes 2013 point for case {target}")


def snap(x):
    return int(round(x))
