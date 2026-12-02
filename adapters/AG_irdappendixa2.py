"""Antigua and Barbuda: Inland Revenue Department, Tax Year 2020 Tax Liability Calculation Appendix A1 (Sole Trader).
URL: http://ird.gov.ag/wp-content/uploads/2021/06/Appendix-A1-Tax-liability-Sole-Trader-2020.pdf
Fixed-point adapter. Source saved once: raw/AG_irdappendixa2/source.txt.
Published rates (Appendix A1):
  Net Chargeable Income <= $42,000: 0%
  $42,000 - $186,000: 8% on excess over $42,000
  Over $186,000: 25% on excess over $186,000 + $11,520
Worked example published on sheet:
  Net Chargeable Income $100,000 -> Tax Liability $4,640 (Line 80).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AG_irdappendixa2'
META = {
    'id': ID,
    'country': 'AG',
    'tax': 'business tax (sole trader)',
    'tax_year': '2020',
    'model_year': 2020,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'XCD',
    'url': 'http://ird.gov.ag/wp-content/uploads/2021/06/Appendix-A1-Tax-liability-Sole-Trader-2020.pdf',
    'headings': {'1200': 'Tax liability (line 80)'},
    'families': [{'name': 'sole_trader', 'income_key': 'profit', 'case': {'kind': 'company', 'entityKind': 'soleTrader'}}],
    'note': 'Appendix A1 sole trader business tax calculation schedule and worked example.'
}
INPUTS = {'net chargeable income': 'profit'}

PROFITS = [
    10_000, 30_000, 42_000, 50_000, 75_000, 100_000, 150_000, 186_000, 200_000, 250_000, 300_000, 500_000
]


def tax_calc(p):
    if p <= 42_000:
        return 0.0
    elif p <= 186_000:
        return (p - 42_000) * 0.08
    else:
        return 11_520.0 + (p - 186_000) * 0.25


def points():
    pts = []
    for p in PROFITS:
        t = tax_calc(p)
        pts.append(F.pt(
            'sole_trader',
            {'kind': 'company', 'profit': p, 'turnover': max(p, 100_000), 'entityKind': 'soleTrader'},
            p,
            {'1200': t},
            edges=[42_000, 186_000]
        ))
    return F.number(pts)


def extra_points():
    return []


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
