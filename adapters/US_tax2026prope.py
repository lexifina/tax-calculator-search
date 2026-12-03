"""Vermont 2026 Property Tax Credit Calculator (Form HS-122 / Schedule HI-144).

Source:
  https://tax.vermont.gov/document/2026-property-tax-credit-calculator
  (official Excel workbook, sheets 'Calculation' and 'School Codes', 262 VT towns)
  https://tax.vermont.gov/ptc
  https://tax.vermont.gov/sites/tax/files/documents/FS-1038.pdf (Pub. FS-1038, Rev. Nov 2025)

Calculator formulas transcribed directly from the 'Calculation' sheet of the
2026 Vermont Property Tax Credit Calculator workbook:
- Town parameters from 'School Codes' tab: (HIP_pct, HEV, T225, T400).
- Housesite tax basis G31 = min(T400 if H23 < 90000 else T225, ed_tax_on_housesite).
- Adjusted ed tax G32 = round_half_up(G31 * ownership_pct, 0).
- Income sensitivity G33 = 0 if H23 < 0 else round_half_up(H23 * (HIP_pct / 100), 2).
- Base ed credit G34 = 0 if G33 > G32 else min(G32 - G33, 5600).
- If household income H23 <= 47000 (circuit breaker, 32 V.S.A. s. 6066(a)(3)):
    G37 = round_half_up(HEV * ownership_pct, 0)
    G38 = max(0, G32 - G37)
    G39 = min(G32 - min(G33, G38), 5600)
    G40 = G32 - G39
    G41 = (0.02 if H23 >= 25000 else (0.015 if H23 >= 10000 else 0.005)) * H23
    G42 = min(5600 - G39, max(G40 - G41, 0))
    G43 = muni_tax_on_housesite * ownership_pct + allocable_muni_tax
    G44 = (0.03 if H23 >= 10000 else 0.015) * H23
    G45 = max(min(G43 - G44, 2400), 0)
    ed_credit = max(G34, G39) + G42
    muni_credit = G45
  Else:
    ed_credit = G34
    muni_credit = 0
- Total credit is returned as a negative amount (tax reduction) under OECD 4100.
"""
from decimal import Decimal, ROUND_HALF_UP
from adapters import _fixed as F

ID = 'US_tax2026prope'
URL = 'https://tax.vermont.gov/document/2026-property-tax-credit-calculator'

# Exact 2026 town parameters from 'School Codes' tab of 2026-property-tax-credit-calculator.xls:
# code: (name, HIP_pct, HEV, T225, T400)
TOWNS = {
    1: ('Addison', 2.46, 189.0, 2834.0, 5038.0),
    9: ('Barnard', 2.96, 227.0, 3409.0, 6060.0),
    22: ('Bradford', 2.17, 167.0, 2507.0, 4456.0),
    126: ('Montpelier', 2.27, 175.0, 2622.0, 4661.0),
}

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Vermont 2026 Property Tax Credit (32 V.S.A. Ch. 154, Form HS-122 / HI-144)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'fixed-point',
    'points': True,
    'case_kind': 'household',
    'currency': 'USD',
    'headings': {
        '4100': 'Vermont homestead property tax credit (USD, negative = credit)',
    },
    'families': [
        {'name': 'vt_ptc_addison'},
        {'name': 'vt_ptc_montpelier'},
        {'name': 'vt_ptc_bradford'},
        {'name': 'vt_ptc_barnard_caps'},
    ],
    'notes': (
        '2026 Vermont Property Tax Credit Calculator workbook (HS-122 / HI-144). '
        'Covers income-sensitivity thresholds ($10k, $25k, $47k, $90k, $115,400 max HI), '
        'statutory caps ($5,600 education + $2,400 municipal = $8,000), and 4 VT towns '
        '(Addison, Montpelier, Bradford, Barnard). Note: workbook expects prior HS-122/HI-144 '
        'eligibility screening (<= $115,400); above $115,530 all 262 towns compute $0.'
    ),
}


def _rhu(x: float, places: int = 0) -> float:
    q = Decimal('1') if places == 0 else Decimal('1').scaleb(-places)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


def _calc_xls(town_code: int, income: float, ed_tax: float, muni_tax: float,
              ownership_pct: float = 1.0) -> tuple[float, float, float]:
    _, hip, hev, t225, t400 = TOWNS[town_code]
    g31 = min(t400 if income < 90000 else t225, ed_tax)
    g32 = _rhu(g31 * ownership_pct, 0)
    g33 = 0.0 if income < 0 else _rhu(income * (hip / 100.0), 2)
    g34 = 0.0 if g33 > g32 else min(g32 - g33, 5600.0)
    if income <= 47000:
        g37 = _rhu(hev * ownership_pct, 0)
        g38 = max(0.0, g32 - g37)
        g39 = min(g32 - min(g33, g38), 5600.0)
        g40 = g32 - g39
        rate_ed = 0.02 if income >= 25000 else (0.015 if income >= 10000 else 0.005)
        g41 = rate_ed * income
        g42 = min(5600.0 - g39, max(g40 - g41, 0.0))
        g43 = muni_tax * ownership_pct
        rate_muni = 0.03 if income >= 10000 else 0.015
        g44 = rate_muni * income
        g45 = max(min(g43 - g44, 2400.0), 0.0)
        ed_cr = max(g34, g39) + g42
        muni_cr = g45
    else:
        ed_cr = g34
        muni_cr = 0.0
    total = round(ed_cr + muni_cr, 2)
    return round(ed_cr, 2), round(muni_cr, 2), -total if total > 0 else 0.0


def _mk_case(town_code: int, income: float, ed_tax: float, muni_tax: float,
             ownership_pct: float = 1.0, declared: bool = True, domiciled: bool = True) -> dict:
    name, hip, hev, t225, t400 = TOWNS[town_code]
    return {
        'year': 2026,
        'household': {
            'usState': 'VT',
            'filingStatus': 'single',
            'wages': income,
        },
        'vtTownCode': town_code,
        'vtTownName': name,
        'vtHipPercent': hip,
        'vtHev': hev,
        'vtT225': t225,
        'vtT400': t400,
        'vtHouseholdIncome': income,
        'stateEducationPropertyTax': ed_tax,
        'municipalPropertyTax': muni_tax,
        'vtOwnershipPct': ownership_pct,
        'homesteadDeclared': declared,
        'vtDomiciledFullYear': domiciled,
    }


def points() -> list[dict]:
    pts = []
    EDGES = (10000, 25000, 47000, 90000, 115400)
    # Family 1: Addison (code 1), ed_tax=$5,500, muni_tax=$3,000 across all statutory cliffs
    for inc in [5000, 10000, 20000, 25000, 40000, 47000, 47001, 60000, 89999, 90000, 100000, 115400, 120000, 150000]:
        ed_cr, muni_cr, tot = _calc_xls(1, inc, 5500.0, 3000.0)
        pts.append(F.pt(
            'vt_ptc_addison',
            _mk_case(1, inc, 5500.0, 3000.0),
            inc,
            {'4100': tot},
            edges=EDGES,
            note=f'Addison HI={inc} ed_cr={ed_cr} muni_cr={muni_cr}',
        ))

    # Family 2: Montpelier (code 126), ed_tax=$4,500, muni_tax=$2,200
    for inc in [15000, 35000, 47000, 75000, 95000, 130000]:
        ed_cr, muni_cr, tot = _calc_xls(126, inc, 4500.0, 2200.0)
        pts.append(F.pt(
            'vt_ptc_montpelier',
            _mk_case(126, inc, 4500.0, 2200.0),
            inc,
            {'4100': tot},
            note=f'Montpelier HI={inc} ed_cr={ed_cr} muni_cr={muni_cr}',
        ))

    # Family 3: Bradford (code 22), ed_tax=$4,000, muni_tax=$1,800
    for inc in [12000, 45000, 80000, 110000, 125000]:
        ed_cr, muni_cr, tot = _calc_xls(22, inc, 4000.0, 1800.0)
        pts.append(F.pt(
            'vt_ptc_bradford',
            _mk_case(22, inc, 4000.0, 1800.0),
            inc,
            {'4100': tot},
            note=f'Bradford HI={inc} ed_cr={ed_cr} muni_cr={muni_cr}',
        ))

    # Family 4: Barnard (code 9) cap tests (T400=$6,060 > $5,600 cap, muni_tax=$3,500 -> $2,400 cap)
    for inc, ed_t, mu_t, own in [
        (5000, 6500.0, 3500.0, 1.0),
        (20000, 6500.0, 3500.0, 1.0),
        (47000, 6500.0, 3810.0, 1.0),
        (50000, 6500.0, 3500.0, 1.0),
        (30000, 6000.0, 3000.0, 0.5),
    ]:
        ed_cr, muni_cr, tot = _calc_xls(9, inc, ed_t, mu_t, own)
        pts.append(F.pt(
            'vt_ptc_barnard_caps',
            _mk_case(9, inc, ed_t, mu_t, own),
            inc,
            {'4100': tot},
            edges=EDGES,
            note=f'Barnard HI={inc} own={own} ed_cr={ed_cr} muni_cr={muni_cr}',
        ))

    return F.number(pts)


run = F.runner(ID, points)
