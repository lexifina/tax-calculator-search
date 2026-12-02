"""Norway: Skatteetaten Reisefradragskalkulator (commuting deduction, income year 2025) — Route 2 copy client-side formulaValues.
Original calculator URL:
  https://www.skatteetaten.no/person/skatt/hjelp-til-riktig-skatt/arbeid-trygd-og-pensjon/reise-tilfra-jobb/reisefradragskalkulator/
Secondary source (official page, copy of 2026-03-10, saved in raw/NO_skatteetatreisefradr/wb_20260310.html):
  https://www.skatteetaten.no/person/skatt/hjelp-til-riktig-skatt/arbeid-trygd-og-pensjon/reise-tilfra-jobb/reisefradragskalkulator/
Embedded formulaValues JSON (income year 2025):
  - formulaKilometerRate1Value: 1.83 NOK/km up to 75,000 km (Rate2: 1.70 NOK/km next 25,000 km, Rate3: 0)
  - formulaMaxCosts: 100,880 NOK gross cap (combined work + visit travel, before deductible)
  - formulaDeducibleDeduction (egenandel / bunnfradrag): 15,250 NOK -> max net deduction 85,630 NOK
  - formulaMinimumTollFerryExpensesInclusive: 3,301 NOK (toll/ferry included only if total >= 3,301 NOK)
  - formulaDeductionToTaxReduction: 0.22 (22% ordinary income tax rate reduction)
Model coverage note: Norway KEPT model (NoGlobal/Y2025 and Y2026/Pit/Household.lean) explicitly leaves reisefradrag unmodelled
("deductions not in the household: reisefradrag, saerfradrag"). Thus points() is empty and extra_points() records the schedule.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NO_skatteetatreisefradr'
META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Reisefradrag (commuting expense deduction, PIT)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'points': True,
    'currency': 'NOK',
    'url': 'https://www.skatteetaten.no/person/skatt/hjelp-til-riktig-skatt/arbeid-trygd-og-pensjon/reise-tilfra-jobb/reisefradragskalkulator/',
    'headings': {
        'deduction': 'Net reisefradrag (travel deduction after 15,250 NOK deductible), NOK',
        'tax_reduction': 'Tax reduction (22% of net reisefradrag), NOK',
    },
    'families': [
        {'name': 'commute_work_230d', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'commute_with_toll_ferry', 'income_key': 'wages', 'case': {'age': 40}},
    ],
    'extra_inputs': {
        'distance_one_way_km': 'One-way commuting distance (km)',
        'travel_days': 'Actual commuting days per year (230 full-time standard)',
        'toll_ferry_nok': 'Eligible toll and ferry expenses (NOK; included only if >= 3,301 NOK)',
    },
    'secondary_source': {
        'route': 2,
        'url': 'https://www.skatteetaten.no/person/skatt/hjelp-til-riktig-skatt/arbeid-trygd-og-pensjon/reise-tilfra-jobb/reisefradragskalkulator/',
        'snapshot': '2026-03-10',
        'note': 'copy of Skatteetaten reisefradragskalkulator containing embedded 2025 formulaValues JSON and example calculations.',
    },
}

INPUTS = {
    'distance_one_way_km': 'One-way distance (km)',
    'travel_days': 'Travel days per year',
    'toll_ferry_nok': 'Toll and ferry expenses (NOK)',
}


def snap(x):
    return round(x)


def reisefradrag_2025(distance_one_way_km, travel_days=230, toll_ferry_nok=0):
    km = 2.0 * distance_one_way_km * travel_days
    km_tier1 = min(km, 75_000.0)
    km_tier2 = min(max(0.0, km - 75_000.0), 25_000.0)
    km_cost = km_tier1 * 1.83 + km_tier2 * 1.70
    toll = toll_ferry_nok if toll_ferry_nok >= 3301 else 0.0
    gross = min(100_880.0, km_cost + toll)
    net_ded = max(0.0, round(gross) - 15_250)
    tax_red = round(net_ded * 0.22)
    return net_ded, tax_red


def points():
    # NoGlobal/Y2025 and Y2026 do not model reisefradrag.
    return []


def extra_points():
    pts = []
    # Commuting 230 days/year at various one-way distances (km)
    for d in (15, 20, 30, 50, 100, 150):
        net_ded, tax_red = reisefradrag_2025(d, 230, 0)
        c = {'age': 40, 'wages': 600_000, 'extra': {'distance_one_way_km': d, 'travel_days': 230, 'toll_ferry_nok': 0}}
        pts.append(F.pt('commute_work_230d', c, 600_000, {'deduction': net_ded, 'tax_reduction': tax_red}, []))
    # Commuting 30 km one-way, 230 days, with toll/ferry below and above 3,301 NOK threshold
    for tf in (3_000, 3_301, 10_000):
        net_ded, tax_red = reisefradrag_2025(30, 230, tf)
        c = {'age': 40, 'wages': 600_000, 'extra': {'distance_one_way_km': 30, 'travel_days': 230, 'toll_ferry_nok': tf}}
        pts.append(F.pt('commute_with_toll_ferry', c, 600_000, {'deduction': net_ded, 'tax_reduction': tax_red}, []))
    return F.number(pts)


run = F.runner(ID, points)
