"""El Salvador 2026 Income Tax Withholding Tables (Decreto Ejecutivo No. 10 / 2025).

Route 3 (official-tables): www.mh.gob.sv/descarga/decreto-ejecutivo-n-10-tablas-de-retencion-del-impuesto-sobre-la-renta/
is not machine-readable. Official Decreto Ejecutivo No. 10 (30 Apr 2025, effective 2025-2026) is held from
transparenciafiscal.gob.sv (700-DGII-DC-2025-01.pdf, sha256 0d833a3a6acd826c8e28c6c8396e452f561711f76dffa94c1dda322deab32b94).
Implements Art. 1(f)(2) December annual recalculation table (matching Art. 37 LISR as reformed by D.L. 293/2025),
Art. 1(d) deduction of employee social security & pension contributions (svEmployeeContrib: ISSS 3% up to $1,000/mo + AFP 7.25%),
and Art. 1(e) / Art. 29(7) LISR $1,600 fixed deduction for annual wages <= $9,100.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SV_flmhgobsv0'
META = {
    'id': ID,
    'country': 'SV',
    'tax': 'income tax withholding',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'USD',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [{'name': 'wages_withholding'}, {'name': 'wages_with_contrib'}],
    'headings': {
        '1100:incomeTax': 'Retención Impuesto sobre la Renta (D.E. 10/2025)',
    },
    'url': 'https://www.mh.gob.sv/descarga/decreto-ejecutivo-n-10-tablas-de-retencion-del-impuesto-sobre-la-renta/',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.transparenciafiscal.gob.sv/downloads/pdf/700-DGII-DC-2025-01.pdf',
        'snapshot': '2025-04-30 (D.E. 10/2025 held in exchange/law/SV/ownsv-DE10-2025.pdf)',
        'note': (
            'www.mh.gob.sv returned HTTP 403; official Decreto Ejecutivo No. 10 (Tablas de Retencion ISR) '
            'held from transparenciafiscal.gob.sv. Uses Art. 1(f)(2) December annual recalculation table, '
            'Art. 1(d) deduction of employee social/pension contributions, and Art. 1(e)/Art. 29(7) LISR '
            '$1,600 fixed deduction for annual salary <= $9,100.'
        ),
    },
}


def _de10_annual(wages: float, sv_contrib: float = 0.0) -> float:
    base = max(0.0, wages - sv_contrib)
    if 0 < wages <= 9100:
        base = max(0.0, base - 1600.0)
    if base <= 6600.00:
        return 0.0
    if base <= 10742.86:
        return round(212.12 + 0.10 * (base - 6600.00), 2)
    if base <= 24457.14:
        return round(720.00 + 0.20 * (base - 10742.86), 2)
    return round(3462.86 + 0.30 * (base - 24457.14), 2)


def _std_contrib(wages: float) -> float:
    # ISSS employee 3% capped at $1,000/month ($12,000/yr -> max $360/yr) + AFP 7.25%
    isss = round(0.03 * min(wages, 12000.0), 2)
    afp = round(0.0725 * wages, 2)
    return round(isss + afp, 2)


def points():
    pts = []
    edges = [6600, 9100, 10743, 24457]
    for w in [0, 3600, 6600, 8000, 9000, 9100, 9500, 10743, 12000, 15000, 20000, 24457, 30000, 50000]:
        tax = _de10_annual(w, 0.0)
        pts.append(F.pt(
            'wages_withholding',
            {'wages': w},
            w,
            {'1100:incomeTax': tax},
            edges=edges,
            note=f'D.E. 10/2025 Art. 1(f)(2) annual recalculation on taxable wages={w}',
        ))

    for w in [6600, 9000, 10000, 12000, 15000, 20000, 25000, 30000, 40000, 60000]:
        contrib = _std_contrib(w)
        tax = _de10_annual(w, contrib)
        pts.append(F.pt(
            'wages_with_contrib',
            {'wages': w, 'household': {'svEmployeeContrib': contrib}},
            w,
            {'1100:incomeTax': tax},
            edges=[6600, 9100, 12000, 24457],
            note=f'D.E. 10/2025 Art. 1(d)+(f)(2) wages={w}, svEmployeeContrib={contrib}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
