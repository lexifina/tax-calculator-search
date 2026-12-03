"""Ireland: Revenue 2026 USC and PAYE Tax Payable interactive PDF worksheet.

Official source:
  https://www.revenue.ie/en/jobs-and-pensions/documents/worksheet-to-calculate-your-tax-payable.pdf
  (XMP ModifyDate 2026-03-19; saved in raw/IE_revenueworksheet/source.pdf and source.txt.)

Transcribed directly from the PDF's embedded Acrobat JavaScript fields:
  - band05 = 12012 (0.5%), band2 = 16688 (2%, to 28700), band3 = 41344 (3%, to 70044), balance 8%.
  - Checkbox USCe (age 70+ or Medical Card holder, reduced USC rate): enabled when income <= 60000;
    when checked, income above 12012 is taxed entirely at 2% (uscincome3 = 0, uscincome8 = 0).
  - Note: the worksheet's embedded JS omits the EUR 13,000 statutory USC exemption threshold
    (it computes 0.5%/2% USC even when income <= 13,000), and enables USCe at income <= 60,000
    (statute / text says less than EUR 60,000). Transcribed exactly as coded in the worksheet.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IE_revenueworksheet'
URL = 'https://www.revenue.ie/en/jobs-and-pensions/documents/worksheet-to-calculate-your-tax-payable.pdf'

META = {
    'id': ID,
    'country': 'IE',
    'tax': 'Universal Social Charge (USC) — Revenue 2026 interactive PDF worksheet',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-form-js',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'url': URL,
    'headings': {
        '1100:USC': 'Universal Social Charge (USC)',
    },
    'families': [
        {
            'name': 'single_paye',
            'income_key': 'wages',
            'case': {'kind': 'household', 'adult': {'age': 40}},
        },
        {
            'name': 'senior_70plus',
            'income_key': 'wages',
            'case': {'kind': 'household', 'adult': {'age': 72}},
        },
    ],
    'edges': [12012, 13000, 28700, 60000, 70044],
    'note': (
        'Transcribed from embedded Acrobat JS of Revenue 2026 worksheet PDF (ModifyDate 2026-03-19). '
        'Covers standard USC (age 40) and age 70+ reduced USC (age 72, <= EUR 60,000 capped at 2%). '
        'Worksheet JS omits EUR 13,000 USC exemption threshold.'
    ),
}

INPUTS = {
    'wages': 'annual gross income (field "income", annual bands week=52 / month=12)',
    'age': 'adult age (>= 70 activates USCe reduced-rate checkbox when income <= 60,000)',
}


def usc_worksheet_2026(income, senior=False):
    b05, b2, b3 = 12012.0, 16688.0, 41344.0
    reduced = senior and (income <= 60000.0)
    inc05 = b05 if income > b05 else income
    if reduced:
        inc2 = 0.0 if b05 > income else (income - b05)
        inc3 = 0.0
        inc8 = 0.0
    else:
        if b05 > income:
            inc2 = 0.0
        elif income > (b05 + b2):
            inc2 = b2
        else:
            inc2 = income - b05
        if (b05 + b2) > income:
            inc3 = 0.0
        elif income > (b05 + b2 + b3):
            inc3 = b3
        else:
            inc3 = income - (b05 + b2)
        inc8 = (income - (b05 + b2 + b3)) if income > (b05 + b2 + b3) else 0.0
    return round(inc05 * 0.005 + inc2 * 0.02 + inc3 * 0.03 + inc8 * 0.08, 2)


WAGES_STD = [10000, 12012, 13000, 13001, 20000, 28700, 40000, 60000, 70044, 100000, 150000]
WAGES_SEN = [10000, 12012, 13000, 13001, 20000, 28700, 40000, 50000, 59999, 60000, 60001, 70044, 100000]


def points():
    pts = []
    for w in WAGES_STD:
        case = {'kind': 'household', 'adult': {'wages': w, 'age': 40}}
        pts.append(F.pt('single_paye', case, w, {'1100:USC': usc_worksheet_2026(w, False)},
                        edges=(12012, 13000, 28700, 70044)))
    for w in WAGES_SEN:
        case = {'kind': 'household', 'adult': {'wages': w, 'age': 72}}
        pts.append(F.pt('senior_70plus', case, w, {'1100:USC': usc_worksheet_2026(w, True)},
                        edges=(12012, 13000, 28700, 60000, 70044)))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
