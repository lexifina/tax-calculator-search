"""Israel: Salary Income Tax & Credit Points (2026) — Route 3 official statutory consolidation.

Original calculator URL:
  https://www.gov.il/he/service/tax-deduction-from-salary-credit-points-calculator

Secondary source (Route 3 — official statutory text):
  1) Income Tax Ordinance [New Version] (פקודת מס הכנסה [נוסח חדש]), Hebrew Wikisource
     API revision 3080806 (2026-09-06T21:30:18Z):
     https://he.wikisource.org/w/api.php?action=query&titles=%D7%A4%D7%A7%D7%95%D7%93%D7%AA_%D7%9E%D7%A1_%D7%94%D7%9B%D7%A0%D7%A1%D7%94&prop=revisions&rvprop=timestamp|ids&format=json
     Held copy sha256: b87f2cf437ccfed35c3164681f4fc7ee015a111633454622751930c8894b81b6
  2) Economic Efficiency Law (Legislative Amendments for 2026 Budget, Amendment 288,
     תשפ״ו־6) held copy sha256: 0b7963a2da3412e74f5f1894d2b24a2ef7456c6a93fd36e74417ee417562c303

2026 statutory rules (frozen 2025-2027 by Amendment 288):
  - Brackets (s. 121(a)): 10% <= 84,120; 14% <= 120,720; 20% <= 228,000;
    31% <= 301,200; 35% <= 560,280; 47% > 560,280 ILS/year.
  - Surtax (מס נוסף, s. 121B(a)): 3% on taxable income > 721,560 ILS/year.
  - Credit point value (s. 33A): 2,904 ILS/year (242 ILS/month).
  - Base resident + travel credit points (s. 34, s. 36): 2.00 + 0.25 = 2.25 pts;
    female taxpayer additional (s. 36A / s. 66(c)(4)): +0.50 pt.
  - Child credit points per child under s. 66(c)(4)-(5) & s. 40(b)(1):
    age 0: 2.5 (each parent); age 1-2: 4.5 (each); age 3: 3.5 (each);
    age 4-5: 2.5 (each); age 6-17: 2.0 (mother / single parent) / 1.0 (father);
    age 18: 0.5 (mother / single parent) / 0.0 (father).
"""
import os, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "IL_flgovil0"
URL = "https://www.gov.il/he/service/tax-deduction-from-salary-credit-points-calculator"
ALT_URL = (
    "https://he.wikisource.org/w/api.php?action=query&titles="
    + urllib.parse.quote("פקודת_מס_הכנסה")
    + "&prop=revisions&rvprop=timestamp|ids&format=json"
)

HEAD_PIT = "1100:incomeTax"
HEAD_SUR = "1100:s121b"

META = {
    "id": ID,
    "country": "IL",
    "tax": "Personal income tax (מס הכנסה ונקודות זיכוי)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "official-tables",
    "case_kind": "household",
    "points": True,
    "url": URL,
    "secondary_source": {
        "route": 3,
        "url": ALT_URL,
        "snapshot": "2026-09-06T21:30:18Z (revid 3080806)",
        "note": (
            "Hebrew Wikisource Income Tax Ordinance [New Version] + Amendment 288 (2026-2027 freeze): "
            "s. 121(a) brackets, s. 121B surtax, s. 33A credit point (2,904 ILS), s. 34/36/36A/40/66 credit points."
        ),
    },
    "currency": "ILS",
    "headings": {
        HEAD_PIT: "Income tax after credit points (מס הכנסה, ILS)",
        HEAD_SUR: "Surtax s. 121B (מס נוסף, ILS)",
    },
    "families": [
        {"name": "single_employee", "income_key": "wages", "case": {"married": False}},
        {"name": "married_two_earner", "income_key": "wages", "case": {"married": True, "spouse": {"wages": 100000}}},
        {"name": "single_parent_children", "income_key": "wages", "case": {"married": False}},
        {"name": "married_children", "income_key": "wages", "case": {"married": True, "spouse": {"wages": 100000}}},
    ],
    "note": (
        "Fixed-point adapter from Income Tax Ordinance ss. 121, 121B, 33A, 34, 36, 36A, 40, 66 (2026). "
        "Covers single wage earners, two-earner married couples, child credit points across ages 0-18, and s. 121B surtax."
    ),
}

INPUTS = {
    "wages": "Annual gross employment income of primary earner (ILS)",
    "married": "True if married (separate assessment per s. 66(a) with spouse wages)",
    "spouse": "Spouse dict with wages (ILS)",
    "children": "List of child ages (years)",
}

BRACKETS = [
    (84120, 0.10),
    (120720, 0.14),
    (228000, 0.20),
    (301200, 0.31),
    (560280, 0.35),
    (None, 0.47),
]
SURTAX_THRESHOLD = 721560
SURTAX_RATE = 0.03
CP_VALUE = 2904


def _child_pts(age, is_mother_or_single):
    if age == 0:
        return 2.5
    if 1 <= age <= 2:
        return 4.5
    if age == 3:
        return 3.5
    if 4 <= age <= 5:
        return 2.5
    if 6 <= age <= 17:
        return 2.0 if is_mother_or_single else 1.0
    if age == 18:
        return 0.5 if is_mother_or_single else 0.0
    return 0.0


def _person_pit(wages, pts):
    gross = F.brackets(wages, BRACKETS)
    net = max(0.0, gross - pts * CP_VALUE)
    sur = max(0.0, wages - SURTAX_THRESHOLD) * SURTAX_RATE
    return net, sur


def _calc(wages, married=False, spouse_wages=0, children=()):
    primary_pts = 2.25 + sum(_child_pts(a, not married) for a in children)
    p_pit, p_sur = _person_pit(wages, primary_pts)
    if married and spouse_wages > 0:
        spouse_pts = 2.75 + sum(_child_pts(a, True) for a in children)
        s_pit, s_sur = _person_pit(spouse_wages, spouse_pts)
    else:
        s_pit, s_sur = 0.0, 0.0
    out = {HEAD_PIT: round(p_pit + s_pit)}
    sur_total = round(p_sur + s_sur)
    if sur_total > 0 or wages >= SURTAX_THRESHOLD:
        out[HEAD_SUR] = sur_total
    return out


def points():
    pts = []
    edges = [84120, 120720, 228000, 301200, 560280, 721560]
    for w in [50000, 84120, 100000, 120720, 200000, 228000, 301200, 400000, 560280, 721560, 800000, 1000000]:
        pts.append(F.pt("single_employee", {"wages": w, "married": False}, w, _calc(w, False, 0, ()), edges=edges))
    for w in [100000, 200000, 400000, 800000]:
        pts.append(F.pt(
            "married_two_earner",
            {"wages": w, "married": True, "spouse": {"wages": 100000}},
            w,
            _calc(w, True, 100000, ()),
            edges=edges,
        ))
    for ch in ([0], [1], [3], [4], [6], [18]):
        pts.append(F.pt(
            "single_parent_children",
            {"wages": 200000, "married": False, "children": ch},
            200000,
            _calc(200000, False, 0, ch),
            edges=edges,
        ))
        pts.append(F.pt(
            "married_children",
            {"wages": 200000, "married": True, "spouse": {"wages": 100000}, "children": ch},
            200000,
            _calc(200000, True, 100000, ch),
            edges=edges,
        ))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return x
