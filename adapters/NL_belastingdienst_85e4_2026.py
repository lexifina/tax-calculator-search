"""Official Dutch payroll withholding specification (Belastingdienst, 2026).

Source document:
  Belastingdienst, "Rekenvoorschriften voor de geautomatiseerde loonadministratie 2026
  – Uitgave januari 2026, versie 2"
  URL: https://download.belastingdienst.nl/belastingdienst/docs/rekenvoorschriften_voor_geautomatiseerde_loonadministratie_lh991z62fd.pdf

Implements the official 2026 annual brontabel rules (Sections 2.2.1-2.2.4, Tables 1a, 2, 3, 4, 6)
and the Chapter 9 split between loonbelasting (OECD 1100) and premie volksverzekeringen
(OECD 2100: AOW 17.90% + Anw 0.10% + Wlz 9.65% under AOW age; Anw 0.10% + Wlz 9.65%
at/above AOW age, born 1946 or later).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "NL_belastingdienst_85e4_2026"
URL = (
    "https://download.belastingdienst.nl/belastingdienst/docs/"
    "rekenvoorschriften_voor_geautomatiseerde_loonadministratie_lh991z62fd.pdf"
)

META = {
    "id": ID,
    "country": "NL",
    "tax": "Belastingdienst Rekenvoorschriften loonbelasting/premie volksverzekeringen 2026",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "pdf-example",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "1100": "Loonbelasting (LB-deel, Sections 2.2 & Ch. 9, EUR/year)",
        "2100": "Premie volksverzekeringen (PH-deel: AOW+Anw+Wlz, Sections 2.2 & Ch. 9, EUR/year)",
    },
    "families": [
        {"name": "employee_under_aow", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "employee_aow", "income_key": "wages", "case": {"age": 68, "married": True, "children": []}},
        {"name": "pensioner_aow", "income_key": "pension", "case": {"age": 70, "married": True, "children": []}},
    ],
    "range": [10800, 200000],
    "step": 54,
    "points": True,
    "note": (
        "Official 2026 Belastingdienst Rekenvoorschriften (Uitgave januari 2026, versie 2) "
        "annual brontabel points (exact multiples of Lv=EUR 54 up to Lmax=EUR 133,110 "
        "and whole EUR above Lmax), split into LB (1100) and PH (2100) per Chapter 9."
    ),
}

INPUTS = {
    "L (witte tabel)": "wages (annual employment income, EUR; AHK + ARK [+ OUK if age >= 67])",
    "L (groene tabel)": "pension (annual pension income, EUR; AHK + OUK if age >= 67, no ARK)",
    "AOW-leeftijd": "age (67+ in 2026, born >= 1946 -> Tabel 2/3/4/6 AOW parameters)",
}

# Table 1a (2026)
LV = 54
LMAX = 133110

# Chapter 9 first-bracket rates (2026)
LB_RATE_1 = 0.0810
PH_AOW = 0.1790
PH_ANW = 0.0010
PH_WLZ = 0.0965
PH_RATE_UNDER_AOW = PH_AOW + PH_ANW + PH_WLZ        # 0.2765
PH_RATE_AOW = PH_ANW + PH_WLZ                       # 0.0975
TOT_RATE_UNDER_AOW = LB_RATE_1 + PH_RATE_UNDER_AOW  # 0.3575
TOT_RATE_AOW = LB_RATE_1 + PH_RATE_AOW              # 0.1785

# Bracket thresholds (Table 2, 2026, born >= 1946)
A2 = 38883
A3 = 78426
RATE_2 = 0.3756
RATE_3 = 0.4950


def _round_half_up(x, ndigits=0):
    p = 10 ** ndigits
    return math.floor(x * p + 0.5) / p


def _calc_nl_2026(amount, age, is_wages):
    """Evaluate Sections 2.2.1-2.2.4 + Chapter 9 LB/PH split for 2026."""
    aow = age >= 67
    # Section 2.2.1: round down to multiples of Lv=54 up to Lmax, else whole EUR
    if amount <= LMAX:
        L = (int(amount) // LV) * LV
    else:
        L = int(amount)

    # Gross combined tax X1 (Table 2, 2026)
    if not aow:
        if L <= A2:
            X1 = math.floor(L * 0.3575)
        elif L <= A3:
            X1 = math.floor((L - A2) * 0.3756 + 13900)
        else:
            X1 = math.floor((L - A3) * 0.4950 + 28752)
    else:
        if L <= A2:
            X1 = math.floor(L * 0.1785)
        elif L <= A3:
            X1 = math.floor((L - A2) * 0.3756 + 6940)
        else:
            X1 = math.floor((L - A3) * 0.4950 + 21792)

    # Gross LB (1100) and PH (2100) before credits (Ch. 9)
    l1 = min(L, A2)
    l2 = max(0, min(L, A3) - A2)
    l3 = max(0, L - A3)
    ph_rate = PH_RATE_AOW if aow else PH_RATE_UNDER_AOW
    gross_lb = l1 * LB_RATE_1 + l2 * RATE_2 + l3 * RATE_3
    gross_ph = l1 * ph_rate

    # Section 2.2.3.1: Algemene heffingskorting (AHK, Table 3, 2026)
    if not aow:
        if L <= 29736:
            ahk = 3115
        elif L <= 78426:
            ahk = max(0, math.ceil(3115 - (L - 29736) * 0.06398))
        else:
            ahk = 0
    else:
        if L <= 29736:
            ahk = 1556
        elif L <= 78426:
            ahk = max(0, math.ceil(1556 - (L - 29736) * 0.03195))
        else:
            ahk = 0

    # Section 2.2.3.2: Ouderenkorting (OUK, Table 4, 2026)
    if not aow:
        ouk = 0
    else:
        if L <= 46002:
            ouk = 2067
        elif L <= 59782:
            ouk = max(0, math.ceil(2067 - (L - 46002) * 0.15000))
        else:
            ouk = 0

    # Section 2.2.3.4: Arbeidskorting (ARK, Table 6, 2026, witte tabel only)
    ark = 0
    if is_wages and L <= 132920:
        if not aow:
            o1, o2, o3, a1 = 0.08324, 0.31009, 0.01950, 0.06510
            m1, m2, m3 = 996, 5300, 5685
        else:
            o1, o2, o3, a1 = 0.04156, 0.15483, 0.00974, 0.03250
            m1, m2, m3 = 498, 2647, 2840
        p1 = min(_round_half_up(o1 * L, 5), m1)
        p2 = min(p1 + _round_half_up(o2 * max(0, L - 11965), 5), m2)
        p3 = min(p2 + _round_half_up(o3 * max(0, L - 25845), 5), m3)
        sub = _round_half_up(a1 * max(0, L - 45592), 5)
        ark = max(0, math.ceil(p3 - sub))

    # Section 2.2.4: combined annual withholding X
    credits_total = ahk + ouk + ark
    X = max(0, X1 - credits_total)

    # Chapter 9: apportion credits proportionally to LB vs PH first-bracket shares
    tot_r1 = TOT_RATE_AOW if aow else TOT_RATE_UNDER_AOW
    lb_share = LB_RATE_1 / tot_r1
    ph_share = ph_rate / tot_r1

    lb_credit = credits_total * lb_share
    ph_credit = credits_total * ph_share
    net_lb = max(0.0, gross_lb - lb_credit)
    net_ph = max(0.0, gross_ph - ph_credit)

    # Reconcile rounding so 1100 + 2100 == X (whole EUR)
    if X == 0:
        out_1100, out_2100 = 0.0, 0.0
    else:
        out_2100 = float(min(X, max(0, round(net_ph))))
        out_1100 = float(max(0, X - int(out_2100)))

    return {
        "L": L,
        "X1": X1,
        "AHK": ahk,
        "OUK": ouk,
        "ARK": ark,
        "X": X,
        "1100": out_1100,
        "2100": out_2100,
    }


# Fixed evaluation grid: exact multiples of Lv=54 up to Lmax=133110 + high incomes
_WAGE_POINTS_UNDER_AOW = [
    10800, 11988, 16200, 21600, 25866, 29754, 32400,
    38880, 45576, 50004, 64800, 78408, 99954, 132894, 133110,
    150000, 200000,
]
_WAGE_POINTS_AOW = [
    16200, 25002, 32400, 38880, 46008, 59778, 78408, 100008, 150000,
]
_PENSION_POINTS_AOW = [
    16200, 25002, 29754, 35046, 46008, 52002, 59778, 78408, 100008,
]


def points():
    pts = []
    for w in _WAGE_POINTS_UNDER_AOW:
        pts.append({
            "family": "employee_under_aow",
            "case": {"wages": w, "age": 40, "married": False, "children": []},
            "amount": w,
            "edges": [11965, 25845, 29736, 38883, 45592, 78426, 132920],
        })
    for w in _WAGE_POINTS_AOW:
        pts.append({
            "family": "employee_aow",
            "case": {"wages": w, "age": 68, "married": True, "children": []},
            "amount": w,
            "edges": [11965, 25845, 29736, 38883, 45592, 46002, 59782, 78426, 132920],
        })
    for p in _PENSION_POINTS_AOW:
        pts.append({
            "family": "pensioner_aow",
            "case": {"pension": p, "age": 70, "married": True, "children": []},
            "amount": p,
            "edges": [29736, 38883, 46002, 59782, 78426],
        })
    return pts


def snap(x):
    x = max(10800, min(200000, int(round(x))))
    return (x // LV) * LV if x <= LMAX else x


def run(case):
    age = int(case.get("age", 40))
    if "pension" in case and case.get("pension", 0) > 0 and not case.get("wages"):
        amount = float(case["pension"])
        is_wages = False
    else:
        amount = float(case.get("wages", 0))
        is_wages = True
    res = _calc_nl_2026(amount, age, is_wages)
    return {
        "outputs": {
            "1100": res["1100"],
            "2100": res["2100"],
        },
        "raw_file": "rekenvoorschriften_2026_v2.pdf",
        "extra": res,
    }
