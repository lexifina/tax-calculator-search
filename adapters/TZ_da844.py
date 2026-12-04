"""Fixed-point adapter for Tanzania Revenue Authority (TRA) Withholding Tax on Royalties (2026).

Official source: https://www.tra.go.tz/page/withholding-tax (fetched to raw/TZ_da844/page.html, copyright 2026).
Published table row ("Withholding Tax"):
  Royalties | Resident: 10% | Non Resident: 10%

Comparable points price payments of royalties abroad by a Tanzanian company (`paymentsAbroad` with
kind='royalty', profit=0 so CIT is 0) against heading `1200:Withholding tax (non-residents)`.
Resident royalty payments (also 10% in the TRA table) are stored in `extra_points()`.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed

URL = 'https://www.tra.go.tz/page/withholding-tax'

META = {
    'id': 'TZ_da844',
    'country': 'TZ',
    'tax': 'Withholding Tax on Royalties',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'url': URL,
    'currency': 'TZS',
    'headings': {
        '1200:Withholding tax (non-residents)': 'Withholding tax on royalties paid to non-residents (TRA table: 10%), TZS',
    },
    'points': True,
    'extra_inputs': ['recipient_residency'],
    'notes': 'Fixed-point adapter from TRA Withholding Tax schedule (Royalties: Resident 10%, Non-Resident 10%).',
}

AMOUNTS = [1_000_000, 5_000_000, 10_000_000, 25_000_000, 50_000_000, 100_000_000, 500_000_000]


def points():
    pts = []
    for amt in AMOUNTS:
        tax = round(amt * 0.10, 2)
        case = {
            'kind': 'company',
            'profit': 0,
            'turnover': amt,
            'paymentsAbroad': [{'kind': 'royalty', 'amount': amt}],
        }
        pts.append(_fixed.pt(
            'non_resident_royalties',
            case,
            amt,
            {'1200:Withholding tax (non-residents)': tax},
            note='TRA Withholding Tax table: Royalties (Non Resident) 10%',
        ))
    return _fixed.number(pts)


def extra_points():
    pts = []
    for amt in [1_000_000, 10_000_000, 100_000_000]:
        tax = round(amt * 0.10, 2)
        case = {
            'kind': 'company',
            'profit': 0,
            'turnover': amt,
            'extra': {'recipient_residency': 'resident', 'payment_kind': 'royalty', 'amount': amt},
        }
        pts.append(_fixed.pt(
            'resident_royalties',
            case,
            amt,
            {'1200:Withholding tax (non-residents)': tax},
            note='TRA Withholding Tax table: Royalties (Resident) 10%',
        ))
    return pts


run = _fixed.runner(META['id'], points, raw_name='page.html')
