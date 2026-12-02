"""Guatemala 2026 ISR Rentas del Trabajo (Decreto 10-2012, Libro I Título III) & IGSS.

Derived from
held SAT consolidated text of Decreto No. 10-2012 (official page, copy of 2026-04-17
`sat_decreto_10-2012_lat_wb20260417.pdf`, SHA256 e2de77e5e36d616b...):
- Art. 72(a),(c): base imponible = renta neta - Q.48,000 personal expenses - min(VAT, Q.12,000) - IGSS.
- Art. 73: 5% up to Q.300,000; Q.15,000 + 7% on excess above Q.300,000.
- Art. 70 num. 5, 6: aguinaldo & Bono 14 exempt (100% of ordinary monthly salary each; 2/14 of 14 equal pays).
- IGSS employee contribution: 4.83% on wages (Acuerdos 410 art. 62, 1002 art. 46, 1124 art. 40).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GT_flportalsatg0'
META = {
    'id': ID,
    'country': 'GT',
    'tax': 'Income tax (ISR Rentas del Trabajo / Payroll Withholding)',
    'model_year': 2026,
    'tax_year': '2026',
    'currency': 'GTQ',
    'kind': 'table',
    'case_kind': 'household',
    'ready': True,
    'points': True,
    'families': [
        {'name': 'wages_standard'},
        {'name': 'wages_vat_credit'},
        {'name': 'wages_14_pays'},
    ],
    'headings': {
        '1100:incomeTax': 'ISR Rentas del Trabajo (Art. 73)',
        '2100:employeeSocial': 'IGSS Employee Contribution (4.83%)',
    },
    'url': 'https://portal.sat.gob.gt/portal/retenisr/',
    'secondary_source': {
        'route': 3,
        'url': 'https://portal.sat.gob.gt/portal/descarga/1899/legislacion-tributaria/78389/decreto-no-10-2012-ley-de-actualizacion-tributaria-2.pdf',
        'snapshot': '2026-04-17 SAT consolidated Decreto 10-2012 (SHA256 e2de77e5e36d616bc8a856e4fc931df952734c04ea0783479026020c8f2768d8)',
        'note': (
            'Decreto 10-2012 Arts. 70(5)-(6) (aguinaldo + Bono 14), 72 (Q.48,000 + up to Q.12,000 VAT + IGSS), '
            '73 (5% <= Q.300,000; Q.15,000 + 7% > Q.300,000); IGSS 4.83% (Acuerdos 410, 1002, 1124).'
        ),
    },
    'notes': 'Employee payroll ISR and IGSS across Q.48,000 deduction, VAT planilla deduction (up to Q.12,000), Q.300,000 bracket, and 14-payment exemption.',
}


def _half_up_div(num: int, den: int) -> int:
    return (2 * num + den) // (2 * den)


def _calc_gt(wages: int, vat_paid: int = 0, fourteen_pays: bool = False):
    igss = _half_up_div(483 * wages, 10000)
    taxable_wage = wages - (2 * wages) // 14 if fourteen_pays else wages
    base = max(0, taxable_wage - 48_000 - min(vat_paid, 12_000) - igss)
    if base <= 300_000:
        isr = _half_up_div(500 * base, 10000)
    else:
        isr = 15_000 + _half_up_div(700 * (base - 300_000), 10000)
    return isr, igss


def points():
    pts = []
    edges_std = [50_436, 365_620]
    for w in [0, 36_000, 48_000, 50_436, 60_000, 120_000, 240_000, 365_620, 420_000, 600_000, 1_000_000]:
        isr, igss = _calc_gt(w)
        pts.append(F.pt(
            'wages_standard',
            {'wages': w},
            w,
            {'1100:incomeTax': isr, '2100:employeeSocial': igss},
            edges=edges_std,
            note=f'GT 2026 ISR + IGSS at wages={w}',
        ))

    for w, vat in [(120_000, 6_000), (120_000, 12_000), (240_000, 15_000), (500_000, 12_000)]:
        isr, igss = _calc_gt(w, vat_paid=vat)
        pts.append(F.pt(
            'wages_vat_credit',
            {'wages': w, 'household': {'gtVatPaid': vat}},
            w,
            {'1100:incomeTax': isr, '2100:employeeSocial': igss},
            edges=[12_000],
            note=f'GT 2026 ISR with VAT planilla={vat} at wages={w}',
        ))

    for w in [70_000, 140_000, 280_000, 560_000]:
        isr, igss = _calc_gt(w, fourteen_pays=True)
        pts.append(F.pt(
            'wages_14_pays',
            {'wages': w, 'household': {'gtFourteenPays': True}},
            w,
            {'1100:incomeTax': isr, '2100:employeeSocial': igss},
            edges=[59_371],
            note=f'GT 2026 ISR 14 equal pays (aguinaldo+bono14 exempt) at wages={w}',
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='decreto_10_2012_2026.txt')
