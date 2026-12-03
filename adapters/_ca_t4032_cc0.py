"""Canada (CRA T4032-ON, January 2026): Federal payroll income tax deductions, Claim Code 0.

Reads the held official CRA T4032-ON 2026 PDF text extracts (raw/CA_canada_<hash>/t4032-on-<B>pp-26-eng.txt)
for pay frequencies B in {52, 26, 24, 12}. Claim Code 0 is the first tax deduction column (m.group(3)) in
Section D (Federal tax deductions), used for non-residents or employees claiming zero personal tax credits
under ITA s. 153(1) and ITR (C.R.C., c. 945) s. 102(1)(c)-(i).
Fixed-point adapter returning per-pay-period federal tax withholding (CAD) under named heading
'1100:Federal payroll withholding (Claim Code 0)'.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
HEAD = '1100:Federal payroll withholding (Claim Code 0)'
_CACHE = {}


def load_cc0_table(raw_dir, pays):
    key = (raw_dir, pays)
    if key in _CACHE:
        return _CACHE[key]
    txt_path = os.path.join(RAW, raw_dir, f't4032-on-{pays}pp-26-eng.txt')
    rows = []
    sec = None
    with open(txt_path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            s = line.lstrip('\f').strip()
            if s.startswith('Federal tax deductions'):
                sec = 'federal'
            elif s.startswith('Ontario provincial tax deductions'):
                sec = 'ontario'
            if sec != 'federal':
                continue
            m = re.match(r'([\d,]+\.?\d*)\s+-\s+([\d,]+\.?\d*)\s+([\d,]*\.?\d+)\s+([\d,]*\.?\d+)', s)
            if m:
                lo = float(m.group(1).replace(',', ''))
                hi = float(m.group(2).replace(',', ''))
                cc0 = float(m.group(3).replace(',', ''))
                rows.append((lo, hi, cc0))
    _CACHE[key] = rows
    return rows


def make(aid, raw_dir, pays, url, label):
    pdf_path = os.path.join(RAW, raw_dir, f't4032-on-{pays}pp-26-eng.pdf')
    meta = {
        'id': aid,
        'country': 'CA',
        'tax': f'CRA T4032-ON 2026 federal payroll tax deductions, {label}, Claim Code 0',
        'tax_year': '2026',
        'model_year': 2026,
        'kind': 'table',
        'case_kind': 'household',
        'points': True,
        'currency': 'CAD',
        'url': url,
        'headings': {
            HEAD: f'Per-pay-period federal payroll tax withholding, Claim Code 0 (T4032-ON Jan 2026, {pays} pay periods/yr)',
        },
        'families': [
            {
                'name': f'cc0_on_{pays}pp',
                'income_key': 'wages',
                'case': {'age': 40, 'provinceDec31': 'ON', 'payPeriodsPerYear': pays, 'claimCode': 0},
            },
        ],
        'range': [0, 0],
        'step': 1,
        'edges': [],
        'law_urls': [
            'https://laws-lois.justice.gc.ca/eng/regulations/C.R.C.,_c._945/section-102.html',
            url,
        ],
    }

    def points():
        rows = load_cc0_table(raw_dir, pays)
        step = max(1, len(rows) // 31)
        picked = rows[::step]
        if rows and picked[-1] != rows[-1]:
            picked.append(rows[-1])
        pts = []
        for lo, hi, cc0 in picked:
            mid = (lo + hi) / 2.0
            ann = round(mid * pays, 2)
            case = {
                'wages': ann,
                'age': 40,
                'provinceDec31': 'ON',
                'payPeriodsPerYear': pays,
                'claimCode': 0,
            }
            pts.append(F.pt(
                f'cc0_on_{pays}pp', case, ann, {HEAD: round(cc0, 2)},
                note=f'pay range {lo:.2f}-{hi:.2f} (mid {mid:.2f}), {pays}pp, CC0={cc0:.2f}',
            ))
        return F.number(pts)

    def run(case):
        pts = points()
        target = float(case.get('wages', 0))
        best = min(pts, key=lambda p: abs(float(p['case']['wages']) - target))
        return {'outputs': dict(best['outputs']), 'raw_file': pdf_path}

    return meta, points, run
