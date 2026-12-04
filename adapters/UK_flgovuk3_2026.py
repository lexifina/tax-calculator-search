"""United Kingdom: GOV.UK 'Taxable Pay Tables Manual Method - Tables B to D (April 2026)' (PAYE Income Tax, 2026 to 2027).
Landing URL: https://www.gov.uk/government/publications/taxable-pay-tables-manual-method
PDF URL: https://assets.publishing.service.gov.uk/media/69a05a803e672177d0bc773f/Tax_Tables_B-D_2026_to_2027.pdf
Employers' rates/thresholds 2026-27 URL: https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2026-to-2027
Fixed-point adapter (b122, 4 Dec 2026).
Published (Page 3 'Details of annual tax rates', verified against Month 12 Tables C1-C3):
- Personal Allowance (Code 1257L, 2026 to 2027): £12,570.
- England, Northern Ireland & Wales (Tables B, C1, C2, D1, D2; Month 12 full year):
  Basic rate 20% on taxable income £1 to £37,700, higher rate 40% £37,701 to £125,140, additional rate 45% £125,141 and above.
- Scotland (Scottish Tables B, C1-C5, D1-D5; Month 12 full year):
  Starter rate 19% on taxable income £1 to £3,967, basic rate 20% £3,968 to £16,956,
  intermediate rate 21% £16,957 to £31,092, higher rate 42% £31,093 to £62,430,
  advanced rate 45% £62,431 to £125,140, top rate 48% £125,141 and above.
Annual figures for a standard 1257L employee. Points stop at £100,000 (above £100,000 personal allowance tapers).
Scottish rates tested in extra_points() with region='Scotland'.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'UK_flgovuk3_2026'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'PAYE Income Tax (Tables B to D)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'GBP',
    'url': 'https://www.gov.uk/government/publications/taxable-pay-tables-manual-method',
    'headings': {'1100': 'PAYE income tax (Table B to D, 1257L)'},
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
    'extra_inputs': {'region': 'Scotland (starter 19 %, basic 20 %, intermediate 21 %, higher 42 %, advanced 45 %, top 48 %)'},
}
INPUTS = {'annual gross pay': 'wages'}

PA = 12_570
IT = [(37_700, 0.20), (125_140, 0.40), (None, 0.45)]
SCOT = [(3_967, 0.19), (16_956, 0.20), (31_092, 0.21), (62_430, 0.42), (125_140, 0.45), (None, 0.48)]
WAGES = [8_000, 12_570, 13_000, 20_000, 30_000, 40_000, 50_000, 50_270, 60_000, 80_000, 100_000]


def points():
    out = []
    for w in WAGES:
        tax = F.brackets(max(0, w - PA), IT)
        out.append(F.pt('employee', {'wages': w, 'age': 40}, w, {'1100': tax}, [PA, PA + 37_700]))
    return F.number(out)


def extra_points():
    out = []
    for w in WAGES:
        tax = F.brackets(max(0, w - PA), SCOT)
        out.append(F.pt('scotland', {'wages': w, 'age': 40, 'extra': {'region': 'Scotland'}}, w, {'1100': tax}))
    return out


run = F.runner(ID, points, raw_name='Tax_Tables_B-D_2026_to_2027.pdf')


def snap(x):
    return int(round(x))
