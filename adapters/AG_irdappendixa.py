"""Antigua and Barbuda: Inland Revenue Department, Tax Year 2020 Tax Liability Calculation Appendix A2 (Partnership, 2 Partners).
URL: http://ird.gov.ag/wp-content/uploads/2021/06/Appendix-A-Tax-liability-Partnership-2020-2-Partner.pdf
Fixed-point adapter. Source saved once: raw/AG_irdappendixa/source.txt.
Published rates (Appendix A2):
  Net Chargeable Income <= $84,000: 0%
  $84,000 - $228,000: 8% on excess over $84,000
  Over $228,000: 25% on excess over $228,000 + $11,520
Worked example published on sheet:
  Net Chargeable Income $100,000 -> Tax Liability $1,280 (Line 80).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AG_irdappendixa'
META = {
    'id': ID,
    'country': 'AG',
    'tax': 'business tax (partnership)',
    'tax_year': '2020',
    'model_year': 2020,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'XCD',
    'url': 'http://ird.gov.ag/wp-content/uploads/2021/06/Appendix-A-Tax-liability-Partnership-2020-2-Partner.pdf',
    'headings': {'1200': 'Tax liability (line 80)'},
    'families': [{'name': 'partnership_2partners', 'income_key': 'profit', 'case': {'kind': 'company', 'entityKind': 'partnership'}}],
    'note': 'Appendix A2 partnership tax calculation schedule and worked example.'
}
INPUTS = {'net chargeable income': 'profit'}

PROFITS = [
    10_000, 50_000, 84_000, 90_000, 100_000, 150_000, 200_000, 228_000, 250_000, 300_000, 500_000, 1_000_000
]


def tax_calc(p):
    if p <= 84_000:
        return 0.0
    elif p <= 228_000:
        return (p - 84_000) * 0.08
    else:
        return 11_520.0 + (p - 228_000) * 0.25


def points():
    pts = []
    for p in PROFITS:
        t = tax_calc(p)
        pts.append(F.pt(
            'partnership_2partners',
            {'kind': 'company', 'profit': p, 'turnover': max(p, 100_000), 'entityKind': 'partnership'},
            p,
            {'1200': t},
            edges=[84_000, 228_000]
        ))
    return F.number(pts)


def extra_points():
    return []


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
