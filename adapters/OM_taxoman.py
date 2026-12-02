"""Oman: Oman Tax Authority 'VAT Taxpayer Guide - Commercial Agencies' (Version 1, June 2023).
URL: https://tms.taxoman.gov.om/portal/documents/20126/1414820/VAT+Taxpayer+Guide+%28Commercial+Agencies%29.pdf/ef75de76-49e5-6010-d78e-1242fd28f9d1?t=1733169614264
Fixed-point adapter. Source saved once: raw/OM_taxoman/page.html (PDF).
Published: standard VAT rate 5 % on taxable supplies (p. 13, 17, 22, 24); mandatory registration threshold OMR 38,500,
voluntary OMR 19,250. Worked examples (p. 17): VAT-registered undisclosed reviewer supply OMR 100 -> VAT OMR 5.000;
principal-to-reviewer supply OMR 94 -> VAT OMR 4.700; disclosed reviewer services OMR 100 -> VAT OMR 5.000 (p. 22).
extra_points(): export of agency services to non-GCC principal (0 %) and disbursement recovery (disbursement OMR 20 outside VAT)."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'OM_taxoman'
META = {
    'id': ID,
    'country': 'OM',
    'tax': 'Value Added Tax (VAT)',
    'tax_year': '2023 (5% standard rate unchanged)',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'OMR',
    'url': 'https://tms.taxoman.gov.om/portal/documents/20126/1414820/VAT+Taxpayer+Guide+%28Commercial+Agencies%29.pdf/ef75de76-49e5-6010-d78e-1242fd28f9d1?t=1733169614264',
    'headings': {'5111': 'Oman VAT (5% standard rate, OMR)'},
    'families': [{'name': 'standard', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}}],
    'extra_inputs': {
        'export_service': 'agency service supplied to non-GCC resident principal (zero-rated, 0%)',
        'disbursement': 'third-party disbursement recovered on behalf of principal (outside VAT scope)',
    },
    'note': 'Worked examples (OMR 94 -> 4.70, OMR 100 -> 5.00) and 5% standard-rate points; OM model does not apply the OMR 38,500 threshold.',
}
INPUTS = {'taxable supply value (OMR)': 'net'}
NETS = [94, 100, 1_000, 19_250, 38_500, 50_000, 100_000, 500_000]


def points():
    return F.number([
        F.pt('standard', {'kind': 'supply', 'good': 'other', 'net': n}, n, {'5111': round(n * 0.05, 3)}, [19_250, 38_500])
        for n in NETS
    ])


def extra_points():
    return [
        F.pt('export_zero', {'kind': 'supply', 'good': 'other', 'net': 100, 'extra': {'export_service': True}}, 100, {'5111': 0.0}),
        F.pt('disbursement_example', {'kind': 'supply', 'good': 'other', 'net': 120, 'extra': {'disbursement': 20}}, 120, {'5111': 5.0}),
    ]


run = F.runner(ID, points, raw_name='page.html')


def snap(x):
    return round(x, 3)
