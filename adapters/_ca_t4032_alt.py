"""(29 Nov 2026): CRA T4032-ON (January 2026) payroll deduction tables, sections D (federal tax) and E (Ontario provincial tax,
which includes the Ontario surtax and health premium), as fixed points. The PDFs were opened in ordinary headless Chromium
from the CRA T4032-ON landing page and saved to raw/<id>/; text by pdftotext -layout.
Heading 1100 = (federal + Ontario tax deduction per pay, claim code 1) x pays a year, at the midpoint of each pay range: the table's
annualised tax of a resident employee with only this pay and the basic personal amounts (T4127 method). The model's 1100 is the annual
federal + Ontario income tax + Ontario Health Premium. Ranges are sampled across the table; no figure is read outside it."""
import os, re

RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
_T = {}


def tables(aid, pays, prov='on'):
    """{'federal': {(lo, hi): cc1}, 'ontario': {(lo, hi): cc1}} from raw/<aid>/t4032-<prov>-<pays>pp-26-eng.txt (QC: federal only)"""
    if aid in _T: return _T[aid]
    sec, out = None, {'federal': {}, 'ontario': {}}
    for line in open(os.path.join(RAW, aid, 't4032-%s-%dpp-26-eng.txt' % (prov, pays)), encoding='utf-8', errors='replace'):
        s = line.lstrip('\f').strip()
        if s.startswith('Federal tax deductions'): sec = 'federal'
        elif s.startswith('Ontario provincial tax deductions'): sec = 'ontario'
        m = re.match(r'([\d,]+\.?\d*)\s+-\s+([\d,]+\.?\d*)\s+([\d,]*\.?\d+)\s+([\d,]*\.?\d+)', s)
        if m and sec:
            lo, hi = float(m.group(1).replace(',', '')), float(m.group(2).replace(',', ''))
            out[sec][(lo, hi)] = float(m.group(4).replace(',', ''))
    _T[aid] = out
    return out


def lookup(aid, pays, per_pay, prov='on'):
    t = tables(aid, pays, prov); r = {}
    for k in (('federal', 'ontario') if prov == 'on' else ('federal',)):
        hit = [v for (lo, hi), v in t[k].items() if lo <= per_pay < hi]
        if not hit: return None
        r[k] = hit[0]
    return r


def sample(aid, pays, n=30, prov='on'):
    """about n federal pay-range midpoints spread over the federal table, kept where the Ontario table also has a range (the two
    tables use different ranges; the figure for a pay is what each table gives for the range holding it)"""
    t = tables(aid, pays, prov)
    fed = sorted(t['federal'])
    if not fed: return []
    step = max(1, len(fed) // n)
    mids = [(lo + hi) / 2.0 for lo, hi in fed[::step]] + [(fed[-1][0] + fed[-1][1]) / 2.0]
    # 52,000 a year and up only: below it the annual tax also has credits a payroll table leaves out on purpose (Ontario LIFT credit,
    # gone at 50,000; Canada Workers Benefit, refundable), so table x pays is not the year's tax there (sweep 29 Nov: 8 such rows).
    return [m for m in mids if m * pays >= 52000 and lookup(aid, pays, m, prov) is not None]


def make(aid, pays, url, label):
    raw_file = os.path.join(RAW, aid, 't4032-on-%dpp-26-eng.pdf' % pays)
    meta = {
        'id': aid, 'country': 'CA', 'tax': 'CRA T4032-ON 2026 payroll deduction tables, %s (federal + Ontario tax, claim code 1)' % label,
        'tax_year': '2026', 'model_year': 2026, 'kind': 'table', 'url': url, 'currency': 'CAD', 'points': True,
        'headings': {'1100': 'annualised federal + Ontario tax deductions, claim code 1 (T4032-ON Jan 2026 sections D + E) x %d' % pays},
        'families': [{'name': 'single_employee_ON', 'income_key': 'wages', 'case': {'age': 40}}],
        'range': [0, 0], 'step': 1, 'edges': [],
        'note': 'fixed points from the row PDF itself (rendered route); see alt/ALT.tsv',
    }

    def out(case):
        per = float(case.get('wages', 0)) / pays
        r = lookup(aid, pays, per)
        return {} if r is None else {'1100': round((r['federal'] + r['ontario']) * pays, 2)}

    def points():
        pts = []
        for mid in sample(aid, pays):
            c = {'wages': round(mid * pays, 2), 'age': 40}
            o = out(c)
            if o: pts.append({'family': 'single_employee_ON', 'case': c, 'amount': c['wages'], 'edges': [], 'outputs': o})
        return pts

    def run(case):
        return {'outputs': out(case), 'raw_file': raw_file}

    return meta, points, run


def make_qc(aid, pays, url, label):
    """T4032-QC (January 2026): the federal tax deduction table for Quebec employees, claim code 1, which applies the 16.5 % Quebec
    abatement (Quebec tax is withheld under Revenu Quebec's own tables). Heading 1100 = federal tax deduction x pays, compared with model 1100 (CA model now applies the 16.5% Quebec abatement on provinceDec31 QC)."""
    raw_file = os.path.join(RAW, aid, 't4032-qc-%dpp-26-eng.pdf' % pays)
    key = '1100'
    meta = {
        'id': aid, 'country': 'CA', 'tax': 'CRA T4032-QC 2026 federal payroll deductions table, %s (claim code 1)' % label,
        'tax_year': '2026', 'model_year': 2026, 'kind': 'table', 'url': url, 'currency': 'CAD', 'points': True,
        'headings': {key: 'annualised federal tax deduction for Quebec, claim code 1 (T4032-QC Jan 2026) x %d' % pays},
        'families': [{'name': 'single_employee_QC', 'income_key': 'wages', 'case': {'age': 40, 'provinceDec31': 'QC'}}],
        'range': [0, 0], 'step': 1, 'edges': [],
        'note': 'fixed points from the row PDF itself (rendered route); see alt/ALT.tsv; model gap CA_calcinput_23',
    }

    def out(case):
        r = lookup(aid, pays, float(case.get('wages', 0)) / pays, 'qc')
        return {} if r is None else {key: round(r['federal'] * pays, 2)}

    def points():
        pts = []
        for mid in sample(aid, pays, prov='qc'):
            c = {'wages': round(mid * pays, 2), 'age': 40, 'provinceDec31': 'QC'}
            o = out(c)
            if o: pts.append({'family': 'single_employee_QC', 'case': c, 'amount': c['wages'], 'edges': [], 'outputs': o})
        return pts

    def run(case):
        return {'outputs': out(case), 'raw_file': raw_file}

    return meta, points, run
