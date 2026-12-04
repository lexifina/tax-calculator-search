"""United States (Missouri): Department of Revenue Form 4783 Motor Fuel Tax Return (2026).

Official form: raw/US_mo/4783.pdf (Form 4783, Revised 10-2021, page 2 Motor Fuel Tax Rate Chart).
Column 'July 1, 2025' onward (in force for calendar year 2026):
- Motor Fuel* (gasoline, diesel fuel, kerosene, blended fuel per RSMo § 142.800): $0.295 / gallon
- CNG / LNG / Propane: $0.17 / GGE, DGE, or gallon
- Aviation Gasoline: $0.09 / gallon
Instructions: 'Round to whole gallons and whole dollars.' Line 2 = Line 1 * applicable tax rate.
"""

from decimal import Decimal, ROUND_HALF_UP
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_mo'
URL = 'https://dor.mo.gov/forms/4783.pdf'
RAW_PDF = os.path.join(F.raw_dir(ID), '4783.pdf')

META = {
    'id': ID,
    'country': 'US',
    'url': URL,
    'tax': 'Missouri Motor Fuel Excise Tax (Form 4783, RSMo § 142.803, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-table',
    'points': True,
    'currency': 'USD',
    'case_kind': 'company',
    'headings': {
        '5121': 'Missouri Motor Fuel Excise Tax (USD)',
    },
    'families': [
        {'name': 'motor_fuel'},
        {'name': 'aviation_gas'},
        {'name': 'alt_fuel'},
    ],
    'notes': (
        'Fixed points evaluated from official Missouri DOR Form 4783 page 2 rate chart '
        '(July 1, 2025 onward: Motor Fuel $0.295/gal, CNG/LNG/Propane $0.17/unit, '
        'Aviation Gasoline $0.09/gal; rounded to whole gallons and whole dollars).'
    ),
}

# Verified against raw/US_mo/4783.pdf page 2 rate chart (column 'July 1, 2025' onward)
_RATES_2026 = {
    'motor_fuel': Decimal('0.295'),
    'cng': Decimal('0.17'),
    'lng': Decimal('0.17'),
    'propane': Decimal('0.17'),
    'aviation_gas': Decimal('0.09'),
}


def _form4783_tax(fuel_type: str, gallons: int) -> float:
    if not os.path.isfile(RAW_PDF):
        raise FileNotFoundError(RAW_PDF)
    g = Decimal(int(Decimal(str(gallons)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)))
    if g <= 0:
        return 0.0
    tax = (g * _RATES_2026[fuel_type]).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return float(tax)


_SPECS = [
    ('motor_fuel',   dict(region='MO', usState='MO', fuelType='motor_fuel',   gallons=0)),
    ('motor_fuel',   dict(region='MO', usState='MO', fuelType='motor_fuel',   gallons=100)),
    ('motor_fuel',   dict(region='MO', usState='MO', fuelType='motor_fuel',   gallons=500)),
    ('motor_fuel',   dict(region='MO', usState='MO', fuelType='motor_fuel',   gallons=1000)),
    ('motor_fuel',   dict(region='MO', usState='MO', fuelType='motor_fuel',   gallons=2500)),
    ('motor_fuel',   dict(region='MO', usState='MO', fuelType='motor_fuel',   gallons=10000)),
    ('aviation_gas', dict(region='MO', usState='MO', fuelType='aviation_gas', gallons=350)),
    ('aviation_gas', dict(region='MO', usState='MO', fuelType='aviation_gas', gallons=1000)),
    ('aviation_gas', dict(region='MO', usState='MO', fuelType='aviation_gas', gallons=5000)),
    ('alt_fuel',     dict(region='MO', usState='MO', fuelType='cng',          gallons=500)),
    ('alt_fuel',     dict(region='MO', usState='MO', fuelType='lng',          gallons=1000)),
    ('alt_fuel',     dict(region='MO', usState='MO', fuelType='propane',      gallons=2000)),
]


_MO_CAT = {
    'motor_fuel': 'gasoline',
    'aviation_gas': 'aviationGasoline',
    'cng': 'CNG',
    'lng': 'LNG',
    'propane': 'propane',
}


def points(year=2026):
    pts = []
    for fam, spec in _SPECS:
        ft = spec['fuelType']
        rec = {
            'region': 'MO',
            'usMoTaxPeriodMonth': 7,
            'usMoTaxUnpaid': True,
            'usMoTaxableUseEstablished': True,
            'usMoNoExemptionOrRefund': True,
            'usMoDedicatedMotorFuelUse': True,
            'usMoTaxableGallonsEquivalent': spec['gallons'],
            'usMoFuelCategory': _MO_CAT[ft],
        }
        if ft in ('cng', 'lng', 'propane'):
            rec['usMoNoAlternativeFuelDecal'] = True
        if ft == 'aviation_gas':
            rec['usMoReciprocatingAircraft'] = True
        case = dict(spec, kind='company', profit=0, turnover=0, ext={'consumption': [rec]})
        val = _form4783_tax(ft, spec['gallons'])
        note = f"MO Form 4783 {ft} {spec['gallons']} gal @ ${_RATES_2026[ft]}/gal"
        pts.append(F.pt(fam, case, spec['gallons'], {'5121': val}, (0,), note=note))
    return F.number(pts)


run = F.runner(ID, points, raw_name='4783.pdf')
