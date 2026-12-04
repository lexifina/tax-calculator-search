"""Official Dutch payroll withholding specification (Belastingdienst, 2025).

Source document (held locally at raw/NL_belastingdienst_85e4/page.html):
  Belastingdienst, "Rekenvoorschriften voor de geautomatiseerde loonadministratie 2025
  – Uitgave januari 2025"
  URL: https://download.belastingdienst.nl/belastingdienst/docs/rekenvoorschriften_voor_geautomatiseerde_loonadministratie_lh991z52fd.pdf

Implements the official 2025 annual brontabel rules (Sections 2.2.1-2.2.4, Tables 1a, 2, 3, 4, 6)
and the Chapter 9 split (pp. 29-31) between loonbelasting (OECD 1100) and premie
volksverzekeringen (OECD 2100: AOW 17.90% + Anw 0.10% + Wlz 9.65% under AOW age;
Anw 0.10% + Wlz 9.65% at/above AOW age, born 1946 or later).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "NL_belastingdienst_85e4"
URL = (
    "https://download.belastingdienst.nl/belastingdienst/docs/"
    "rekenvoorschriften_voor_geautomatiseerde_loonadministratie_lh991z52fd.pdf"
)
RAW_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "raw", ID, "page.html",
)

META = {
    "id": ID,
    "country": "NL",
    "tax": "Belastingdienst Rekenvoorschriften loonbelasting/premie volksverzekeringen 2025",
    "tax_year": "2025",
    "model_year": 2025,
    "kind": "pdf-example",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "1100": "Loonbelasting (LB-deel, Sections 2.2 & Ch. 9, EUR/year)",
        "2100": "Premie volksverzekeringen (PH-deel: AOW+Anw+Wlz, Sections 2.2 & Ch. 9, EUR/year)",
    },
    "families": [
        {"name": "employee_under_aow", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "employee_aow", "income_key": "wages", "case": {"age": 68, "married": True, "spouse": {"age": 60}, "children": []}},
        {"name": "pensioner_aow", "income_key": "pension", "case": {"age": 70, "married": True, "spouse": {"age": 60}, "children": []}},
    ],
    "range": [10800, 200000],
    "step": 54,
    "points": True,
    "note": (
        "Official 2025 Belastingdienst Rekenvoorschriften (Uitgave januari 2025) "
        "annual brontabel points (exact multiples of Lv=EUR 54 up to Lmax=EUR 129,330 "
        "and whole EUR above Lmax), split into LB (1100) and PH (2100) per Chapter 9."
    ),
}

INPUTS = {
    "L (witte tabel)": "wages (annual employment income, EUR; AHK + ARK [+ OUK if age >= 67])",
    "L (groene tabel)": "pension (annual pension income, EUR; AHK + OUK if age >= 67, no ARK)",
    "AOW-leeftijd": "age (67+ in 2025, born >= 1946 -> Tabel 2/3/4/6 AOW parameters)",
}

# Table 1a (p. 7)
LV = 54
LMAX = 129330

# Chapter 9 first-bracket rates (p. 29)
LB_RATE_1 = 0.0817
PH_AOW = 0.1790
PH_ANW = 0.0010
PH_WLZ = 0.0965
PH_RATE_UNDER_AOW = PH_AOW + PH_ANW + PH_WLZ  # 0.2765
PH_RATE_AOW = PH_ANW + PH_WLZ                 # 0.0975
TOT_RATE_UNDER_AOW = LB_RATE_1 + PH_RATE_UNDER_AOW  # 0.3582
TOT_RATE_AOW = LB_RATE_1 + PH_RATE_AOW              # 0.1792

# Bracket thresholds (Table 2, p. 9, born >= 1946)
A2 = 38441
A3 = 76817
RATE_2 = 0.3748
RATE_3 = 0.4950


def _round_half_up(x, ndigits=0):
    p = 10 ** ndigits
    return math.floor(x * p + 0.5) / p


def _calc_nl_2025(amount, age, is_wages):
    """Evaluate Sections 2.2.1-2.2.4 + Chapter 9 LB/PH split for 2025."""
    aow = age >= 67
    # Section 2.2.1: round down to multiples of Lv=54 up to Lmax, else whole EUR
    if amount <= LMAX:
        L = (int(amount) // LV) * LV
    else:
        L = int(amount)

    # Gross combined tax X1 (Table 2, p. 9)
    if not aow:
        if L <= A2:
            X1 = math.floor(L * 0.3582)
        elif L <= A3:
            X1 = math.floor((L - A2) * 0.3748 + 13769)
        else:
            X1 = math.floor((L - A3) * 0.4950 + 28152)
    else:
        if L <= A2:
            X1 = math.floor(L * 0.1792)
        elif L <= A3:
            X1 = math.floor((L - A2) * 0.3748 + 6888)
        else:
            X1 = math.floor((L - A3) * 0.4950 + 21271)

    # Gross LB (1100) and PH (2100) before credits (Ch. 9, p. 29)
    l1 = min(L, A2)
    l2 = max(0, min(L, A3) - A2)
    l3 = max(0, L - A3)
    ph_rate = PH_RATE_AOW if aow else PH_RATE_UNDER_AOW
    gross_lb = l1 * LB_RATE_1 + l2 * RATE_2 + l3 * RATE_3
    gross_ph = l1 * ph_rate

    # Section 2.2.3.1: Algemene heffingskorting (AHK, Table 3, p. 10)
    if not aow:
        if L <= 28406:
            ahk = 3068
        elif L <= 76817:
            ahk = max(0, math.ceil(3068 - (L - 28406) * 0.06337))
        else:
            ahk = 0
    else:
        if L <= 28406:
            ahk = 1536
        elif L <= 76817:
            ahk = max(0, math.ceil(1536 - (L - 28406) * 0.03170))
        else:
            ahk = 0

    # Section 2.2.3.2: Ouderenkorting (OUK, Table 4, p. 11)
    if not aow:
        ouk = 0
    else:
        if L <= 45308:
            ouk = 2035
        elif L <= 58875:
            ouk = max(0, math.ceil(2035 - (L - 45308) * 0.15000))
        else:
            ouk = 0

    # Section 2.2.3.4: Arbeidskorting (ARK, Table 6, p. 12-13, witte tabel only)
    ark = 0
    if is_wages and L <= 129078:
        if not aow:
            o1, o2, o3, a1 = 0.08053, 0.30030, 0.02258, 0.06510
            m1, m2, m3 = 980, 5220, 5599
        else:
            o1, o2, o3, a1 = 0.04029, 0.15023, 0.01130, 0.03257
            m1, m2, m3 = 491, 2612, 2802
        p1 = min(_round_half_up(o1 * L, 5), m1)
        p2 = min(p1 + _round_half_up(o2 * max(0, L - 12169), 5), m2)
        p3 = min(p2 + _round_half_up(o3 * max(0, L - 26288), 5), m3)
        sub = _round_half_up(a1 * max(0, L - 43071), 5)
        ark = max(0, math.ceil(p3 - sub))

    # Section 2.2.4: combined annual withholding X
    credits_total = ahk + ouk + ark
    X = max(0, X1 - credits_total)

    # Chapter 9 (pp. 29-31): apportion credits proportionally to LB vs PH first-bracket shares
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


# Fixed evaluation grid: exact multiples of Lv=54 up to Lmax=129330 + high incomes
_WAGE_POINTS_UNDER_AOW = [
    10800, 12150, 16200, 21600, 24948, 26298, 28404, 32400,
    38448, 43092, 50004, 64800, 76842, 99954, 129060, 129330,
    150000, 200000,
]
_WAGE_POINTS_AOW = [
    16200, 25002, 32400, 38448, 45306, 58860, 76842, 100008, 150000,
]
_PENSION_POINTS_AOW = [
    16200, 25002, 28404, 35046, 45306, 52002, 58860, 76842, 100008,
]


def points():
    pts = []
    for w in _WAGE_POINTS_UNDER_AOW:
        pts.append({
            "family": "employee_under_aow",
            "case": {"wages": w, "age": 40, "married": False, "children": []},
            "amount": w,
            "edges": [12169, 26288, 28406, 38441, 43071, 76817, 129078],
        })
    for w in _WAGE_POINTS_AOW:
        pts.append({
            "family": "employee_aow",
            "case": {"wages": w, "age": 68, "married": True, "spouse": {"age": 60}, "children": []},
            "amount": w,
            "edges": [12169, 26288, 28406, 38441, 43071, 45308, 58875, 76817, 129078],
        })
    for p in _PENSION_POINTS_AOW:
        pts.append({
            "family": "pensioner_aow",
            "case": {"pension": p, "age": 70, "married": True, "spouse": {"age": 60}, "children": []},
            "amount": p,
            "edges": [28406, 38441, 45308, 58875, 76817],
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
    res = _calc_nl_2025(amount, age, is_wages)
    # Brontabel covers loonbelasting (1100) and premie volksverzekeringen (2100)
    # only. For pension income, the NL model bundles employee-borne Zvw (5.26%)
    # into the single employeeSocial [2100] head, so compare 1100 only on
    # pensioner_aow (both 1100 and 2100 are compared on wage families).
    outputs = {"1100": res["1100"]}
    if is_wages:
        outputs["2100"] = res["2100"]
    return {
        "outputs": outputs,
        "raw_file": RAW_FILE,
        "extra": res,
    }
