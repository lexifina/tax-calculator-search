"""Switzerland ESTV Form. 58 c - 2026: Direct Federal Tax Schedule (Direkte Bundessteuer der natürlichen Personen).

Official source: https://www.estv.admin.ch/dam/fr/sd-web/gnde9CmEsalK/dbst-tairfe-58c-2026-dfi.pdf
Fixed-point adapter. Source saved once: raw/CH_1628a/source.txt.
Parses the official 2026 ESTV tariff table (Alleinstehende, Verheiratete und Einelternfamilien, and -263 CHF/child credit).
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_1628a'
URL = 'https://www.estv.admin.ch/dam/fr/sd-web/gnde9CmEsalK/dbst-tairfe-58c-2026-dfi.pdf'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Direct Federal Tax Schedule 2026 (Direkte Bundessteuer, ESTV Form. 58c)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {'1100:incomeTax': 'Direkte Bundessteuer (ESTV Form. 58c 2026)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married_0_children', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': []}},
        {'name': 'married_2_children', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': [6, 11]}},
    ],
    'edges': [18500, 33000, 43400, 57900, 76100, 108600, 144200, 185000, 793800, 941200],
    'note': (
        'ESTV Form. 58c 2026 schedule takes Steuerbares Einkommen (taxable income), whereas model takes gross wages '
        '(before AHV/ALV, professional expenses, insurance, and personal/child deductions). Footnote 3 reduces married/parent tax by CHF 263/child.'
    ),
}
INPUTS = {
    'Steuerbares Einkommen (CHF)': 'wages (gross wages in model; difference reflects statutory deductions)',
    'Tarif': 'Alleinstehende (single) vs Verheiratete (married), -263 CHF/child (Footnote 3)',
}


def _parse_rows():
    lines = open(os.path.join(F.raw_dir(ID), 'source.txt')).read().splitlines()
    rows = []
    for ln in lines:
        for part in (ln[:94], ln[94:]):
            m = re.match(r'^\s*(\d[\d ]*\d|\d+)\s{2,}(\d[\d ]*\.\d{2})(.*)$', part)
            if not m:
                continue
            inc = int(m.group(1).replace(' ', ''))
            s_tax = float(m.group(2).replace(' ', ''))
            m_str = part[44:72].strip() if len(part) > 44 else ''
            mm = re.search(r'(\d[\d ]*\.\d{2})', m_str)
            m_tax = float(mm.group(1).replace(' ', '')) if mm else 0.0
            rows.append((inc, s_tax, m_tax))
    rows.sort()
    assert len(rows) >= 100 and rows[0][0] == 18500 and rows[-1][0] == 950000
    return rows


def points():
    rows = _parse_rows()
    # Select representative subset (~35 increments across all brackets) or all printed points
    pts = []
    for inc, s_tax, m_tax in rows:
        pts.append(F.pt(
            'single',
            {'wages': inc, 'age': 40, 'married': False, 'children': []},
            inc,
            {'1100:incomeTax': s_tax},
            edges=META['edges'],
        ))
        if m_tax > 0:
            pts.append(F.pt(
                'married_0_children',
                {'wages': inc, 'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': []},
                inc,
                {'1100:incomeTax': m_tax},
                edges=META['edges'],
            ))
            pts.append(F.pt(
                'married_2_children',
                {'wages': inc, 'age': 40, 'married': True, 'spouse': {'wages': 0}, 'children': [6, 11]},
                inc,
                {'1100:incomeTax': max(0.0, m_tax - 2 * 263.0)},
                edges=META['edges'],
            ))
    return F.number(pts)


run = F.runner(ID, points)
