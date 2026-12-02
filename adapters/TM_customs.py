"""Turkmenistan: Import Customs Duty, Customs Clearance Fee, and Excise Tax (HS 8703231981).
Calculator URL: https://customs.gov.tm/ru/tariff-calc/import/8703231981 (saved in raw/TM_customs/source.txt).
Fixed-point adapter derived directly from the live calculator's embedded JS calculation logic:
- Customs duty (max of ad-valorem % and USD/ccm specific floor * 3.50 TMT/USD):
  < 1 yr: max(2% of value, 0.10 USD/ccm * 3.5)
  1-2 yr: max(10% of value, 0.30 USD/ccm * 3.5)
  2-3 yr: max(25% of value, 0.50 USD/ccm * 3.5)
  3-4 yr: max(40% of value, 1.00 USD/ccm * 3.5)
  > 4 yr: max(50% of value, 1.50 USD/ccm * 3.5)
- Customs clearance fee: 0.2% of customs value (added to 5121).
- Excise tax (passenger car): 0.30 USD/ccm * 3.50 TMT/USD = 1.05 TMT/ccm (5120).
Headings: 5121 (customs & import duties), 5120 (excises).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TM_customs'
USD_TMT = 3.50
CCM = 2000

TIERS = [
    ('passenger_car_lt_1y', 2026, 2, 0.1),
    ('passenger_car_1_to_2y', 2025, 10, 0.3),
    ('passenger_car_2_to_3y', 2024, 25, 0.5),
    ('passenger_car_3_to_4y', 2023, 40, 1.0),
    ('passenger_car_gt_4y', 2021, 50, 1.5),
]

VALUES = [20_000, 50_000, 100_000, 200_000, 500_000]

META = {
    'id': ID,
    'country': 'TM',
    'tax': 'Turkmenistan import customs duty, fee and excise tax (passenger car HS 8703231981)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'TMT',
    'url': 'https://customs.gov.tm/ru/tariff-calc/import/8703231981',
    'headings': {
        '5121': 'Import customs duty and 0.2% customs clearance fee (TMT)',
        '5120': 'Excise tax on passenger car (TMT)',
    },
    'families': [
        {
            'name': fam,
            'income_key': 'value',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'engineCcm': CCM,
                'fuel': 'petrol',
                'firstRegYear': reg_yr,
            },
        }
        for fam, reg_yr, _, _ in TIERS
    ],
}

INPUTS = {
    'customs value (TMT)': 'value',
    'engine displacement (ccm)': 'engineCcm',
    'vehicle age / registration year': 'firstRegYear',
}


def points():
    pts = []
    excise = round(CCM * 0.30 * USD_TMT, 2)
    for fam, reg_yr, pct, rate_usd in TIERS:
        for val in VALUES:
            duty_adval = round((val / 100.0) * pct, 2)
            duty_spec = round(CCM * rate_usd * USD_TMT, 2)
            duty = max(duty_adval, duty_spec)
            fee = round((val / 100.0) * 0.2, 2)
            c = {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'value': val,
                'engineCcm': CCM,
                'fuel': 'petrol',
                'firstRegYear': reg_yr,
            }
            pts.append(F.pt(
                fam, c, val,
                {'5121': round(duty + fee, 2), '5120': excise},
                note=f'pct={pct}%, spec={rate_usd} USD/ccm, ccm={CCM}',
            ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
