"""Poland: ZUS Mały ZUS Plus / MDG contribution calculator (art. 18c SUS, 2026) — Route 3 official statute & ZUS rates.
Original calculator URL (server-side Liferay portlet returning "kalkulator jest tymczasowo niedostepny"):
  https://www.zus.pl/firmy/przedsiebiorco-przeczytaj-wazne/maly-zus-mdg-/kalkulator-mdg
Official secondary sources (saved in raw/PL_zuskalkulator2/source.txt and skladki_2026.html.txt):
  - Ustawa z dnia 13 października 1998 r. o systemie ubezpieczeń społecznych (t.j. Dz. U. z 2026 r. poz. 199), Art. 18c:
    https://api.sejm.gov.pl/eli/acts/DU/2026/199/text.pdf
    - Art. 18c ust. 1: eligibility if prior-year business revenue (przychód) <= 120,000 PLN (prorated by active days).
    - Art. 18c ust. 2: monthly base bounded by [30% of Jan minimum wage = 1,441.80 PLN, 60% of forecasted avg wage = 5,652.00 PLN].
    - Art. 18c ust. 3-4: avg_monthly_income = round_half_up((annual_income / active_days) * 30, 2);
      base = clamp(round_half_up(avg_monthly_income * 0.5, 2), 1441.80, 5652.00).
    - Art. 18c ust. 12 pkt 2: for ryczałt taxpayers, annual_income = round_half_up(annual_revenue * 0.5, 2).
  - ZUS 2026 contribution rates & bases:
    https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne
    - 2026 minimum wage: 4,806.00 PLN (30% = 1,441.80 PLN); 2026 forecasted avg wage: 9,420.00 PLN (60% = 5,652.00 PLN).
    - Rates: emerytalne 19.52%, rentowe 8.00%, wypadkowe 1.67% (standard), voluntary chorobowe 2.45%, FP+FS 2.45% (if base >= 4,806.00 PLN).
Model coverage note: PlGlobal/Y2026/Pit/Household.lean models ZusKind as .standard | .preferential | .none only;
Mały ZUS Plus (art. 18c) is not modelled in PlGlobal. Thus points() is empty and extra_points() records the schedule.
"""
from decimal import Decimal, ROUND_HALF_UP
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PL_zuskalkulator2'
MIN_WAGE_2026 = Decimal('4806.00')
FLOOR_BASE_2026 = Decimal('1441.80')   # 30% * 4,806.00
CEIL_BASE_2026 = Decimal('5652.00')    # 60% * 9,420.00
REV_CAP_2026 = Decimal('120000.00')

META = {
    'id': ID,
    'country': 'PL',
    'tax': 'Social security contributions — Mały ZUS Plus / MDG (art. 18c SUS)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'PLN',
    'url': 'https://www.zus.pl/firmy/przedsiebiorco-przeczytaj-wazne/maly-zus-mdg-/kalkulator-mdg',
    'headings': {
        '2000': 'Annual Mały ZUS Plus mandatory SSC (emerytalne 19.52% + rentowe 8% + wypadkowe 1.67% + FP/FS 2.45% if base >= 4,806), PLN',
        'monthly_base': 'Monthly contribution base (podstawa wymiaru składek), PLN',
    },
    'families': [
        {'name': 'maly_zus_plus_general', 'income_key': 'selfEmployment', 'case': {'age': 40}},
    ],
    'extra_inputs': {
        'prev_year_revenue': 'Prior-year business revenue (przychód <= 120,000 PLN)',
        'prev_year_income': 'Prior-year business income (dochód + ZUS deducted as costs)',
        'active_days': 'Days of business activity in prior year (60..365)',
        'sickness_opt_in': 'Voluntary sickness insurance (chorobowe 2.45%) flag',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://api.sejm.gov.pl/eli/acts/DU/2026/199/text.pdf',
        'snapshot': '2026-02-09',
        'note': 'Ustawa o systemie ubezpieczeń społecznych (Dz.U. 2026 poz. 199) art. 18c + ZUS 2026 rates page (4,806 PLN min wage, 9,420 PLN avg wage).',
    },
}

INPUTS = {
    'prev_year_revenue': 'Prior-year revenue (PLN)',
    'prev_year_income': 'Prior-year income (PLN)',
    'active_days': 'Prior-year active days',
}


def _round_grosz(d):
    return d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def compute_maly_zus_plus(prev_year_income, prev_year_revenue, active_days=365, sickness=False, days_in_prev_year=365):
    rev_cap = _round_grosz((REV_CAP_2026 / Decimal(days_in_prev_year)) * Decimal(active_days))
    if Decimal(str(prev_year_revenue)) > rev_cap or active_days < 60:
        raise ValueError('Ineligible for Mały ZUS Plus under art. 18c')
    avg_monthly = _round_grosz((Decimal(str(prev_year_income)) / Decimal(active_days)) * Decimal(30))
    base = _round_grosz(avg_monthly * Decimal('0.5'))
    if base < FLOOR_BASE_2026:
        base = FLOOR_BASE_2026
    elif base > CEIL_BASE_2026:
        base = CEIL_BASE_2026
    em = _round_grosz(base * Decimal('0.1952'))
    re = _round_grosz(base * Decimal('0.0800'))
    wy = _round_grosz(base * Decimal('0.0167'))
    fp = _round_grosz(base * Decimal('0.0245')) if base >= MIN_WAGE_2026 else Decimal('0.00')
    ch = _round_grosz(base * Decimal('0.0245')) if sickness else Decimal('0.00')
    monthly_total = em + re + wy + fp + ch
    return float(base), float(monthly_total * Decimal(12))


def snap(x):
    return int(round(x))


def points():
    # PlGlobal models ZusKind as .standard | .preferential | .none only; Mały ZUS Plus (art. 18c) is unmodelled.
    return []


def extra_points():
    pts = []
    # Representative prior-year business incomes (with revenue <= 120,000 PLN, 365 active days)
    for inc in (20_000, 35_040, 50_000, 73_000, 100_000, 116_800, 140_000):
        rev = min(120_000, max(inc, 60_000))
        base, annual_ssc = compute_maly_zus_plus(inc, rev, active_days=365, sickness=False)
        c = {'age': 40, 'selfEmployment': inc, 'extra': {'prev_year_revenue': rev, 'prev_year_income': inc, 'active_days': 365}}
        pts.append(F.pt('maly_zus_plus_general', c, inc, {'2000': annual_ssc, 'monthly_base': base}, []))
    return F.number(pts)


run = F.runner(ID, points)
