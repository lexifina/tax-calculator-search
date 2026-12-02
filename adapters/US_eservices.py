"""Georgia Department of Revenue — Annual Ad Valorem Tax (AAVT) Estimator (Route 3).

Original calculator: https://eservices.drives.ga.gov/?Link=AAVT (HTTP 404 to automated
requests / SPA endpoint).
Route 3 official tables: Georgia Department of Revenue published rules and rates
(saved in raw/US_eservices/):
- https://dor.georgia.gov/motor-vehicles/vehicle-registration-license-plates/vehicle-taxes-title-ad-valorem-tax-tavt-and
- https://dor.georgia.gov/local-government-services/digest-compliance/property-tax-millage-rates
  (modified 2026-04-01):
  * Annual Ad Valorem Tax applies to most vehicles purchased prior to March 1, 2013 and
    non-titled vehicles/trailers, assessed annually on fair market value and tax district.
  * Assessed value = 40% of fair market value (O.C.G.A. § 48-5-442).
  * 1 mill = $1 per $1,000 of assessed value; State millage = 0 since Jan 1, 2016;
    official Georgia DOR statewide average county and municipal millage rate = 30 mills
    (so average AAVT = 0.40 * value * 30 / 1000 = 0.012 * value).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_eservices'

# Assessed value = 40% FMV; average local millage = 30 mills -> 1.20% of FMV.
_POINTS = [
    (1000,   12),
    (2500,   30),
    (5000,   60),
    (7500,   90),
    (10000,  120),
    (12500,  150),
    (15000,  180),
    (20000,  240),
    (25000,  300),
    (30000,  360),
    (40000,  480),
    (50000,  600),
    (75000,  900),
    (100000, 1200),
]

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Georgia Annual Ad Valorem Tax (AAVT) on pre-2013 / non-titled motor vehicles, DOR',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://eservices.drives.ga.gov/?Link=AAVT',
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'USD',
    'headings': {
        '5200': 'Georgia Annual Ad Valorem Tax (40% assessed value * 30 mills avg), USD',
    },
    'families': [
        {
            'name': 'pre2013_car_30mills_avg',
            'income_key': 'value',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'usState': 'GA',
                'firstRegistrationYear': 2010,
                'registeredThisYear': False,
            },
        },
    ],
    'law_urls': [
        'https://dor.georgia.gov/motor-vehicles/vehicle-registration-license-plates/vehicle-taxes-title-ad-valorem-tax-tavt-and',
        'https://dor.georgia.gov/local-government-services/digest-compliance/property-tax-millage-rates',
    ],
    'law_keywords': ['Annual Ad Valorem Tax', 'AAVT', '40 percent', '30 mills', 'O.C.G.A. 48-5-442'],
    'secondary_source': {
        'route': 3,
        'url': 'https://dor.georgia.gov/local-government-services/digest-compliance/property-tax-millage-rates',
        'snapshot': '2026-04-01',
        'note': 'Official Georgia DOR AAVT formula (40% assessed value, 0 state millage, 30 mills statewide avg local rate) saved in raw/US_eservices/.',
    },
}

INPUTS = {'fair market value': 'value', 'usState': 'usState', 'firstRegistrationYear': 'firstRegistrationYear'}


def points():
    out = []
    for val, tax in _POINTS:
        case = {
            'kind': 'vehicle',
            'vehicleKind': 'car',
            'usState': 'GA',
            'firstRegistrationYear': 2010,
            'registeredThisYear': False,
            'value': val,
        }
        out.append(F.pt('pre2013_car_30mills_avg', case, val, {'5200': tax}))
    return F.number(out)


run = F.runner(ID, points, raw_name='millage_rates.txt')


def snap(x):
    return round(x, 2)
