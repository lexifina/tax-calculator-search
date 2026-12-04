"""United States: IRS Form 2290 Heavy Highway Vehicle Use Tax Return (Rev. July 2026).
Tax Period: July 1, 2026, through June 30, 2027.
Official URL: https://www.irs.gov/pub/irs-pdf/f2290.pdf
Archived copy (official page, copy of 2026-10-22):
  https://www.irs.gov/pub/irs-pdf/f2290.pdf
Fixed-point adapter from the printed Form 2290 Tax Computation Table (Categories A through V,
column (1) Annual tax for regular vehicles and logging vehicles).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_272a5'
ORIG_URL = 'https://www.irs.gov/pub/irs-pdf/f2290.pdf'
ARCHIVE_URL = 'https://www.irs.gov/pub/irs-pdf/f2290.pdf'
HEADING = '5200'

META = {
    'id': ID,
    'country': 'US',
    'url': ORIG_URL,
    'source_url': ARCHIVE_URL,
    'tax': 'Federal heavy highway vehicle use tax (Form 2290, Tax Period July 2026 - June 2027)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'USD',
    'headings': {
        HEADING: 'Federal heavy highway vehicle use tax (Form 2290)',
    },
    'families': [
        {
            'name': 'regular_truck',
            'income_key': 'massKg',
            'case': {'kind': 'vehicle', 'vehicleKind': 'truck', 'massKg': 0, 'value': 100000},
        },
        {
            'name': 'logging_truck',
            'income_key': 'massKg',
            'case': {'kind': 'vehicle', 'vehicleKind': 'truck', 'massKg': 0, 'value': 100000, 'logging': True},
        },
    ],
}

# Exact printed Form 2290 (Rev. July 2026) Tax Computation table (Categories A..V):
# (category, rep_lbs, regular_annual_usd, logging_annual_usd, label)
ROWS = [
    ('A', 55000, 100.00, 75.00, '55,000 lbs'),
    ('B', 55500, 122.00, 91.50, '55,001-56,000 lbs'),
    ('C', 56500, 144.00, 108.00, '56,001-57,000 lbs'),
    ('D', 57500, 166.00, 124.50, '57,001-58,000 lbs'),
    ('E', 58500, 188.00, 141.00, '58,001-59,000 lbs'),
    ('F', 59500, 210.00, 157.50, '59,001-60,000 lbs'),
    ('G', 60500, 232.00, 174.00, '60,001-61,000 lbs'),
    ('H', 61500, 254.00, 190.50, '61,001-62,000 lbs'),
    ('I', 62500, 276.00, 207.00, '62,001-63,000 lbs'),
    ('J', 63500, 298.00, 223.50, '63,001-64,000 lbs'),
    ('K', 64500, 320.00, 240.00, '64,001-65,000 lbs'),
    ('L', 65500, 342.00, 256.50, '65,001-66,000 lbs'),
    ('M', 66500, 364.00, 273.00, '66,001-67,000 lbs'),
    ('N', 67500, 386.00, 289.50, '67,001-68,000 lbs'),
    ('O', 68500, 408.00, 306.00, '68,001-69,000 lbs'),
    ('P', 69500, 430.00, 322.50, '69,001-70,000 lbs'),
    ('Q', 70500, 452.00, 339.00, '70,001-71,000 lbs'),
    ('R', 71500, 474.00, 355.50, '71,001-72,000 lbs'),
    ('S', 72500, 496.00, 372.00, '72,001-73,000 lbs'),
    ('T', 73500, 518.00, 388.50, '73,001-74,000 lbs'),
    ('U', 74500, 540.00, 405.00, '74,001-75,000 lbs'),
    ('V', 80000, 550.00, 412.50, 'Over 75,000 lbs'),
]


def points(year=2026):
    pts = []
    for cat, lbs, reg_tax, log_tax, label in ROWS:
        kg = int(round(lbs * 0.45359237))
        c_reg = {'kind': 'vehicle', 'vehicleKind': 'truck', 'massKg': kg, 'value': 100000}
        pts.append(F.pt('regular_truck', c_reg, kg, {HEADING: reg_tax}, [],
                        note=f'Form 2290 Cat {cat} ({label}, {kg} kg) regular vehicle'))
        c_log = {'kind': 'vehicle', 'vehicleKind': 'truck', 'massKg': kg, 'value': 100000, 'logging': True}
        pts.append(F.pt('logging_truck', c_log, kg, {HEADING: log_tax}, [],
                        note=f'Form 2290 Cat {cat} ({label}, {kg} kg) logging vehicle'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='f2290_2026.txt')
