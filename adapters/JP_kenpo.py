"""Japan: Kyokai Kenpo (Japan Health Insurance Association) FY2026 (Reiwa 8) Social Insurance Premium Table (Tokyo).
Source page: https://www.kyoukaikenpo.or.jp/about/business/insurance_rate/premium_prefectures/r08/index.html
Spreadsheet: https://www.kyoukaikenpo.or.jp/assets/r8ippan3.xlsx (sheet: 東京, xl/worksheets/sheet13.xml).
Fixed-point adapter (40 points: 20 standard monthly remuneration grades x 2 age bands: age 35 without nursing care,
age 45 with nursing care). Annualized (12x monthly published employee/employer figures).
"""
import math, os, sys, zipfile, xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "JP_kenpo"
PAGE_URL = "https://www.kyoukaikenpo.or.jp/about/business/insurance_rate/premium_prefectures/r08/index.html"
XLSX_URL = "https://www.kyoukaikenpo.or.jp/assets/r8ippan3.xlsx"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
XLSX_PATH = os.path.join(RAW_DIR, "r8ippan3.xlsx")

META = {
    "id": ID,
    "country": "JP",
    "tax": "Kyokai Kenpo Tokyo health, nursing care, Kodomo-Kosodate support & Kosei Nenkin social insurance table",
    "tax_year": "FY2026 (Reiwa 8)",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "JPY",
    "headings": {
        "2100": "Employee social contributions (12x monthly Tokyo Kyokai Kenpo health [4.925% or 5.735% w/ kaigo] + Kodomo-Kosodate 0.115% + Kosei Nenkin 9.15%)",
        "2200": "Employer social contributions (12x monthly employer half + 0.36% Kodomo-Kosodate Kyoshutsukin on pension SMR)",
    },
    "families": [
        {"name": "tokyo_age35_no_kaigo", "case": {"age": 35, "married": False, "children": []}},
        {"name": "tokyo_age45_kaigo", "case": {"age": 45, "married": False, "children": []}},
    ],
    "range": [696000, 16680000],
    "step": 12000,
    "points": True,
    "note": (
        "Official Reiwa 8 (FY2026) Kyokai Kenpo Tokyo spreadsheet r8ippan3.xlsx. "
        "Published monthly figures (effective Mar/Apr 2026, incl. 0.115% employee / 0.115% employer Kodomo-Kosodate support "
        "from Apr 2026 and 0.36% employer Kodomo-Kosodate Kyoshutsukin) annualized x12. "
        "Excludes employment insurance (not on Kyokai Kenpo table)."
    ),
}

INPUTS = {
    "標準報酬月額 (Standard Monthly Remuneration, col B x12)": "wages",
    "介護保険第2号被保険者 (age 40-64 -> col I, else col G)": "age",
}

# 20 representative grades out of 50 (rows 11..60 -> grade numbers 1..50)
SAMPLE_GRADES = [1, 4, 6, 9, 12, 15, 18, 20, 22, 24, 26, 28, 30, 32, 34, 35, 38, 42, 46, 50]
_CACHE = None


def _round_50sen(x):
    """Kyokai Kenpo payroll withholding rule (note 1): <=0.50 JPY truncated, >0.50 JPY rounded up."""
    f = math.floor(x)
    return f if (x - f) <= 0.5 + 1e-9 else f + 1


def _ensure_xlsx():
    if os.path.exists(XLSX_PATH) and os.path.getsize(XLSX_PATH) > 10000:
        return XLSX_PATH
    os.makedirs(RAW_DIR, exist_ok=True)
    status, body = net.fetch(XLSX_URL)
    if status != 200 or not body:
        raise FetchError(f"JP_kenpo xlsx fetch failed: HTTP {status}")
    with open(XLSX_PATH, "wb") as f:
        f.write(body)
    return XLSX_PATH


def _load_table():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    path = _ensure_xlsx()
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//m:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)
        ]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rid_map = {r.attrib["Id"]: r.attrib["Target"] for r in rels}
        tokyo_rid = None
        for s in wb.findall(".//m:sheet", ns):
            if s.attrib.get("name") == "東京":
                tokyo_rid = s.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                break
        if not tokyo_rid:
            raise FetchError("Tokyo sheet not found in r8ippan3.xlsx")
        sh = ET.fromstring(z.read("xl/" + rid_map[tokyo_rid].lstrip("/")))

    rows_by_grade = {}
    for r in sh.findall(".//m:sheetData/m:row", ns):
        rnum = int(r.attrib.get("r", "0"))
        if not (11 <= rnum <= 60):
            continue
        vals = {}
        for c in r.findall("m:c", ns):
            ref = c.attrib.get("r", "")
            col = "".join(ch for ch in ref if ch.isalpha())
            v = c.find("m:v", ns)
            if v is None or v.text is None:
                continue
            vals[col] = ss[int(v.text)] if c.attrib.get("t") == "s" else v.text
        grade = rnum - 10  # 1..50
        smr = int(round(float(vals["B"])))
        g_emp = float(vals["G"])  # health employee half (non-kaigo)
        i_emp = float(vals["I"])  # health+kaigo employee half (age 40-64)
        k_emp = float(vals["K"])  # Kodomo-Kosodate support employee half
        m_emp = float(vals["M"]) if "M" in vals else None
        rows_by_grade[grade] = {
            "grade": grade,
            "smr": smr,
            "g_emp": g_emp,
            "i_emp": i_emp,
            "k_emp": k_emp,
            "m_emp": m_emp,
        }

    # Per table notes: grades 1-3 use pension grade 4(1) [SMR 88,000]; grades 36-50 use pension grade 35(32) [SMR 650,000]
    p_min_emp = rows_by_grade[4]["m_emp"]
    p_min_smr = rows_by_grade[4]["smr"]
    p_max_emp = rows_by_grade[35]["m_emp"]
    p_max_smr = rows_by_grade[35]["smr"]

    pts = {}
    for g in SAMPLE_GRADES:
        row = rows_by_grade[g]
        smr = row["smr"]
        wages = smr * 12
        if g < 4:
            pen_emp, pen_smr = p_min_emp, p_min_smr
        elif g > 35:
            pen_emp, pen_smr = p_max_emp, p_max_smr
        else:
            pen_emp, pen_smr = row["m_emp"], smr

        kyoshutsu_mo = pen_smr * 0.0036  # employer-only 0.36% Kodomo-Kosodate Kyoshutsukin
        for fam, age, h_col in (
            ("tokyo_age35_no_kaigo", 35, row["g_emp"]),
            ("tokyo_age45_kaigo", 45, row["i_emp"]),
        ):
            emp_mo = _round_50sen(h_col) + _round_50sen(row["k_emp"]) + _round_50sen(pen_emp)
            er_mo = h_col + row["k_emp"] + pen_emp + kyoshutsu_mo
            pts[(wages, age)] = {
                "family": fam,
                "case": {"wages": wages, "age": age, "married": False, "children": [],
                         # 2 Dec: the Kyokai Kenpo table has no employment insurance; without this status the model adds it to the employee side only
                         "adult": {"jpEmploymentInsuranceStatus": "excluded"}},
                "amount": wages,
                "edges": [],
                "outputs": {
                    "2100": round(emp_mo * 12),
                    "2200": round(er_mo * 12),
                },
            }
    _CACHE = pts
    return _CACHE


def points():
    pts = _load_table()
    out = []
    for g in SAMPLE_GRADES:
        # keep deterministic ordering: family 1 then family 2
        pass
    for fam in ("tokyo_age35_no_kaigo", "tokyo_age45_kaigo"):
        age = 35 if fam == "tokyo_age35_no_kaigo" else 45
        for (w, a), rec in sorted(pts.items()):
            if a == age:
                out.append({"family": rec["family"], "case": rec["case"], "amount": rec["amount"], "edges": []})
    return out


def run(case):
    pts = _load_table()
    key = (int(round(case["wages"])), int(case.get("age", 35)))
    if key not in pts:
        raise FetchError(f"No JP_kenpo table point for {key}")
    return {"outputs": dict(pts[key]["outputs"]), "raw_file": os.path.relpath(XLSX_PATH, os.path.dirname(RAW_DIR))}


def snap(x):
    return int(round(x))
