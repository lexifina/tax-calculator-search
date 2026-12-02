"""Malta: Commissioner for Revenue (MTCA) — PAYE / Final Settlement System (FSS, Basis Year 2026).

Route 3 official-tables adapter replacing the cfr.gov.mt FSS page
https://cfr.gov.mt/en/inlandrevenue/fss/Pages/FSS-Tax-Deduction-and-Exemption-Forms.aspx.
Implements the statutory FSS Main Cumulative Tax Deduction Formula (S.L. 372.14 Rules 6, 7 &
Schedule B: annualised emoluments A=(E/C)*N, tax P from Cap. 123 Art. 56(1), cumulative
deduction D=(P/N)*C rounded to nearest euro with 0.50 rounded down per Rule 6(3)) for full-year
annual employment income (C = N), which equals the statutory Cap. 123 Art. 56(1)(a)-(b)
schedule (as amended by Act III of 2026 for YA 2027 / basis year 2026).
Source held in raw/MT_flcfrgovmt1/source.txt (from legislation.mt / malta-law.git HEAD:
sl/372.14/6.md, sl/372.14/7.md, sl/372.14/schedule-b.md, cap/123/56.md).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'MT_flcfrgovmt1'

# Cap. 123 Art. 56(1) schedules (Act III of 2026, basis year 2026 / YA 2027):
# Each entry: (upper_bound_or_None, rate, subtraction)
SCHEDULES = {
    'single': [          # Art. 56(1)(b)(i)
        (12000, 0.00, 0),
        (16000, 0.15, 1800),
        (60000, 0.25, 3400),
        (None,  0.35, 9400),
    ],
    'married_0c': [      # Art. 56(1)(a)(i)
        (15000, 0.00, 0),
        (23000, 0.15, 2250),
        (60000, 0.25, 4550),
        (None,  0.35, 10550),
    ],
    'married_1c': [      # Art. 56(1)(a)(ii)
        (17500, 0.00, 0),
        (26500, 0.15, 2625),
        (60000, 0.25, 5275),
        (None,  0.35, 11275),
    ],
    'married_2c': [      # Art. 56(1)(a)(iii)
        (22500, 0.00, 0),
        (32000, 0.15, 3375),
        (60000, 0.25, 6575),
        (None,  0.35, 12575),
    ],
    'parent_1c': [       # Art. 56(1)(b)(iv)
        (14500, 0.00, 0),
        (21000, 0.15, 2175),
        (60000, 0.25, 4275),
        (None,  0.35, 10270),
    ],
    'parent_2c': [       # Art. 56(1)(b)(v)
        (18500, 0.00, 0),
        (25500, 0.15, 2775),
        (60000, 0.25, 5325),
        (None,  0.35, 11325),
    ],
}


def _fss_round_euro(val):
    """S.L. 372.14 Rule 6(3): fraction of a euro ignored if <= 0.50, rounded up if > 0.50."""
    whole = int(val)
    frac = val - whole
    return whole + 1 if frac > 0.5 + 1e-9 else whole


def _fss_annual_tax(sched, income):
    for upper, rate, sub in sched:
        if upper is None or income <= upper:
            raw = max(0.0, income * rate - sub)
            return float(_fss_round_euro(raw))
    return 0.0


META = {
    'id': ID,
    'country': 'MT',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'PAYE / Final Settlement System (FSS, S.L. 372.14 & Cap. 123 Art. 56, Basis Year 2026)',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'married': False, 'children': []}},
        {'name': 'married_0c', 'income_key': 'wages', 'case': {'married': True, 'children': []}},
        {'name': 'married_1c', 'income_key': 'wages', 'case': {'married': True, 'children': [5]}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'married': True, 'children': [5, 8]}},
        {'name': 'parent_1c', 'income_key': 'wages', 'case': {'married': False, 'children': [5]}},
        {'name': 'parent_2c', 'income_key': 'wages', 'case': {'married': False, 'children': [5, 8]}},
    ],
    'headings': {'1100:incomeTax': 'Malta FSS PAYE Withholding (S.L. 372.14 / Cap. 123 Art. 56)'},
    'url': 'https://cfr.gov.mt/en/inlandrevenue/fss/Pages/FSS-Tax-Deduction-and-Exemption-Forms.aspx',
    'secondary_source': {
        'route': 3,
        'url': 'https://legislation.mt/eli/sl/372.14/eng',
        'snapshot': 'malta-law.git HEAD:sl/372.14/{6,7,schedule-b}.md + cap/123/56.md',
        'note': 'S.L. 372.14 FSS Rules 6, 7 & Schedule B Main Cumulative Formula using Cap. 123 Art. 56(1) YA 2027 (basis year 2026) rates.',
    },
}


def points():
    pts = []
    specs = [
        # Single: avoid (12000, 12445] where S.L. 123.149 minimum-wage exemption applies
        ('single',     {'married': False, 'children': []},     [10000, 12000, 13500, 16000, 20000, 30000, 60000, 75000], [12000, 16000, 60000]),
        ('married_0c', {'married': True,  'children': []},     [12000, 15000, 19000, 23000, 30000, 60000, 75000],        [15000, 23000, 60000]),
        ('married_1c', {'married': True,  'children': [5]},    [15000, 17500, 22000, 26500, 30000, 60000, 75000],        [17500, 26500, 60000]),
        ('married_2c', {'married': True,  'children': [5, 8]}, [18000, 22500, 27000, 32000, 45000, 60000, 75000],        [22500, 32000, 60000]),
        ('parent_1c',  {'married': False, 'children': [5]},    [12000, 14500, 18000, 21000, 30000, 60000, 75000],        [14500, 21000, 60000]),
        ('parent_2c',  {'married': False, 'children': [5, 8]}, [15000, 18500, 22000, 25500, 30000, 60000, 75000],        [18500, 25500, 60000]),
    ]
    for fam, base, amounts, edges in specs:
        sched = SCHEDULES[fam]
        for w in amounts:
            c = dict(base, wages=w)
            pts.append(F.pt(fam, c, w, {'1100:incomeTax': _fss_annual_tax(sched, w)}, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
