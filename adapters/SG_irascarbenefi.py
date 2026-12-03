"""Singapore IRAS Car Benefit Calculator (Excel .xlsm, correct as of 25 Feb 2026).

Official workbook: raw/SG_irascarbenefi/source.xlsm
Sheets & formulas verified from workbook XML:
- NewCar!F28: (3/7) * (((CarCost - PARF)/10) * (Days/DaysInYear) + RunCost)
- PteCar!F33 (COE renewed = No): (3/7) * (((CarCost - PARF)/RemainYr) * (Days/DaysInYear) + RunCost)
- PteCar!F33 (COE renewed = Yes): (3/7) * (((CarCost + PARF)/RemainYr) * (Days/DaysInYear) + RunCost)
- Lease Car!G23: (3/7) * (RentalCost + RunCost)
DaysInYear from Reference!A1:B13: 2026 -> 365 (basis period 2025 -> 365).
"""
import math
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SG_irascarbenefi'
URL = 'https://www.iras.gov.sg/docs/default-source/uploadedfiles/xls/car-benefit-tax-cal-from-ya-2020.xlsm?sfvrsn=73b47413_16'

META = {
    'id': ID,
    'country': 'SG',
    'url': URL,
    'tax': 'Singapore taxable car benefit (Income Tax Act 1947 s. 10(2), YA 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'excel',
    'points': True,
    'currency': 'SGD',
    'case_kind': 'household',
    'headings': ['1100'],
    'families': [],
    'jurisdiction': 'SG',
    'note': 'Fixed points evaluated from official IRAS car-benefit-calculator.xlsm (NewCar, PteCar, Lease Car sheets; 2026=365 days). Outputs annual taxable car benefit in SGD added to assessable income.',
}


def _xlsm_calc(car_type, car_cost=0.0, parf=0.0, days=365, days_in_year=365,
               running=0.0, remain_yr=10.0, coe_renewed=False, rental=0.0):
    f = 3.0 / 7.0
    if car_type == 'new':
        val = f * (((car_cost - parf) / 10.0) * (days / days_in_year) + running)
    elif car_type == 'secondhand':
        if coe_renewed:
            val = f * (((car_cost + parf) / remain_yr) * (days / days_in_year) + running)
        else:
            val = f * (((car_cost - parf) / remain_yr) * (days / days_in_year) + running)
    elif car_type == 'leased':
        val = f * (rental + running)
    else:
        raise ValueError(car_type)
    return 0.0 if val < 0 else round(val, 2)


_SPECS = [
    # New cars (NewCar!F28)
    ('new_full_std',      dict(car_type='new', car_cost=120000, parf=24000, days=365, running=10450)),
    ('new_part_153d',     dict(car_type='new', car_cost=157640, parf=26000, days=153, running=8000)),
    ('new_full_zero_run', dict(car_type='new', car_cost=180000, parf=30000, days=365, running=0)),
    ('new_full_no_parf',  dict(car_type='new', car_cost=140000, parf=0,     days=365, running=7000)),
    ('new_part_90d',      dict(car_type='new', car_cost=200000, parf=25000, days=90,  running=3500)),
    ('new_full_luxury',   dict(car_type='new', car_cost=350000, parf=40000, days=365, running=18000)),
    # Second-hand cars, COE not renewed (PteCar!F33, COE renewed = No)
    ('sh_5yr_full',       dict(car_type='secondhand', car_cost=90000,  parf=15000, remain_yr=5, days=365, running=8500, coe_renewed=False)),
    ('sh_3yr_part',       dict(car_type='secondhand', car_cost=75000,  parf=12000, remain_yr=3, days=200, running=5000, coe_renewed=False)),
    ('sh_7yr_full',       dict(car_type='secondhand', car_cost=115000, parf=18000, remain_yr=7, days=365, running=9200, coe_renewed=False)),
    # Second-hand cars, COE renewed (PteCar!F33, COE renewed = Yes: car_cost = renewal COE, parf = foregone PARF)
    ('coe_10yr_full',     dict(car_type='secondhand', car_cost=95000,  parf=15000, remain_yr=10, days=365, running=9000, coe_renewed=True)),
    ('coe_5yr_full',      dict(car_type='secondhand', car_cost=48000,  parf=12000, remain_yr=5,  days=365, running=6500, coe_renewed=True)),
    ('coe_10yr_part',     dict(car_type='secondhand', car_cost=100000, parf=20000, remain_yr=10, days=180, running=4200, coe_renewed=True)),
    # Leased cars (Lease Car!G23)
    ('leased_std',        dict(car_type='leased', rental=24000, running=4000)),
    ('leased_no_run',     dict(car_type='leased', rental=35000, running=0)),
    ('leased_high',       dict(car_type='leased', rental=42000, running=10500)),
]

POINTS = []
for name, kw in _SPECS:
    amt = _xlsm_calc(**kw)
    case = {
        'id': name,
        'year': 2026,
        'jurisdiction': 'SG',
        'wages': 120000,
        'car_type': kw['car_type'],
        'car_cost': kw.get('car_cost', 0.0),
        'parf': kw.get('parf', 0.0),
        'days': kw.get('days', 365),
        'days_in_year': kw.get('days_in_year', 365),
        'running': kw.get('running', 0.0),
        'remain_yr': kw.get('remain_yr', 10.0),
        'coe_renewed': kw.get('coe_renewed', False),
        'rental': kw.get('rental', 0.0),
    }
    POINTS.append((case, {'1100': amt}))


def points():
    pts = []
    for c, out in POINTS:
        amt = float(c.get('car_cost') or c.get('rental') or c.get('gross_tax') or c.get('mass_tonnes') or 0.0)
        pts.append(F.pt(c.get('family', 'table'), c, amt, out, note=c.get('id', '')))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.xlsm')
