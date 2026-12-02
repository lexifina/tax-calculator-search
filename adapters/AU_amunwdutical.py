"""Australia (Queensland): Payroll tax unpaid tax interest (UTI) calculator (Route 3 official tables & statute).
Original calculator: http://amun.osr.qld.gov.au/sap/osrqld/wd_uti_calc_prt (Queensland OSR SAP WebDynpro endpoint returned HTTP 500 error).
Official Queensland Revenue Office & legislation sources (saved in raw/AU_amunwdutical/source.txt):
  - https://qro.qld.gov.au/payroll-tax/calculate/calculators/interest-help/ (UTI calculator for periodic payroll tax returns under s.54 TAA 2001)
  - https://qro.qld.gov.au/about-qro/payments-refunds-and-fees/interest-penalties/ (2026-27 financial year UTI rate: 12.43% p.a., accruing daily)
  - https://www.legislation.qld.gov.au/view/pdf/inforce/current/act-2001-072 (Taxation Administration Act 2001, current as at 22 Oct 2026, s.54)
Fixed-point adapter: AU KEPT model does not model Queensland payroll tax ('payroll tax of QLD not modelled; NSW payroll tax removed')
nor unpaid tax interest / days overdue. Thus points() is empty and extra_points() records the 2026-27 12.43% p.a. daily UTI schedule.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_amunwdutical'
UTI_RATE_2026_27 = 0.1243

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland payroll tax unpaid tax interest (UTI)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': 'http://amun.osr.qld.gov.au/sap/osrqld/wd_uti_calc_prt',
    'headings': {'3000': 'Queensland payroll tax unpaid tax interest (AUD)'},
    'families': [
        {'name': 'qld_payroll_uti', 'income_key': 'company.payroll', 'case': {'kind': 'company', 'company': {'region': 'QLD'}}},
    ],
    'extra_inputs': {
        'unpaid_primary_tax': 'Unpaid Queensland payroll tax liability (AUD)',
        'days_unpaid': 'Number of days from start date (day after due date) to payment date, inclusive',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://qro.qld.gov.au/about-qro/payments-refunds-and-fees/interest-penalties/',
        'snapshot': '2026-10-22',
        'note': 'QRO 2026-27 UTI rate 12.43% p.a. accruing daily under s.54 Taxation Administration Act 2001 (Qld); QLD payroll tax & UTI not modelled in AU KEPT model.',
    },
}

INPUTS = {
    'Unpaid primary tax (AUD)': 'extra.unpaid_primary_tax',
    'Days unpaid (inclusive)': 'extra.days_unpaid',
}


def snap(x):
    return round(x, 2)


def points():
    # AU KEPT model does not model Queensland payroll tax or unpaid tax interest / days overdue.
    return []


def extra_points():
    pts = []
    for tax_amt in (10_000, 50_000, 100_000):
        for days in (30, 90, 365):
            uti = round(tax_amt * UTI_RATE_2026_27 * days / 365.0, 2)
            c = {
                'kind': 'company',
                'company': {'region': 'QLD', 'payroll': 2_000_000},
                'extra': {'unpaid_primary_tax': tax_amt, 'days_unpaid': days},
            }
            pts.append(F.pt('qld_payroll_uti', c, tax_amt, {'3000': uti}, []))
    return F.number(pts)


run = F.runner(ID, points)
