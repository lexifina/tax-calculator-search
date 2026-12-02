"""Ecuador: Calculadora Ley Orgánica para el Fortalecimiento de la Economía Familiar (2026).
Route 3 (official tables & statutes):
- IR 2026 progressive table: SRI Resolución Nro. NAC-DGERCGC25-00000043 (2S R.O. 194, 30/12/2025),
  via SRI Alfresco PDF (also held in raw/EC_ir_tablas_2026/source.txt).
- Rebaja por gastos personales: LORTI Art. 10 num. 16 (Ley Orgánica para el Fortalecimiento de la
  Economía Familiar, S.R.O. 335, 20/06/2023) = 18% * min(gastos_personales, cap). With 0 personal
  expenses declared in inputs, rebaja = 0.
- IESS personal contribution (9.45% of wages, deductible from IR base): IESS Resolución C.D. 501 (2015).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'EC_sricalculador'
ORIG_URL = 'https://www.sri.gob.ec/calculadora-ley-economica-familiar'
TABLE_URL = 'https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/58a7f4f6-ab51-48b6-b9ff-a8e97e1a28ef/Tablas%20de%20c%c3%a1lculo%20de%20Impuesto%20a%20la%20Renta.pdf'
LORTI_URL = 'https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/67a341b5-cb7d-4de3-bd9b-b1f0a25b603d/Ley%20de%20R%c3%a9gimen%20Tributario%20Interno.pdf'

META = {
    'id': ID,
    'country': 'EC',
    'tax': 'personal income tax',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'official-tables',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': ORIG_URL,
    'headings': {
        '1100:incomeTax': 'Impuesto a la Renta causado (2026, con rebaja gastos personales=0)',
        '2100:employeeSocial': 'Aporte personal IESS (9.45%)',
    },
    'families': [
        {'name': 'employee_single', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'employee_2deps', 'income_key': 'wages', 'case': {'age': 35, 'children': [4, 8]}},
    ],
    'ready': True,
    'secondary_source': {
        'route': 3,
        'url': TABLE_URL,
        'snapshot': 'NAC-DGERCGC25-00000043 (2025-12-30)',
        'note': 'SRI 2026 IR brackets (NAC-DGERCGC25-00000043) + LORTI Art. 10 num. 16 (Alfresco PDF) + IESS Res. CD 501 (9.45% employee social). Personal expenses input absent (rebaja=0).',
    },
}

IESS_EMP_RATE = 0.0945

# (lower, upper, base_tax, rate) on base imponible (wages - IESS personal)
BRACKETS = [
    (0, 12_208, 0, 0.00),
    (12_208, 15_549, 0, 0.05),
    (15_549, 20_188, 167, 0.10),
    (20_188, 26_700, 631, 0.12),
    (26_700, 35_136, 1_412, 0.15),
    (35_136, 46_575, 2_678, 0.20),
    (46_575, 62_005, 4_965, 0.25),
    (62_005, 82_679, 8_823, 0.30),
    (82_679, 109_956, 15_025, 0.35),
    (109_956, None, 24_572, 0.37),
]
BASE_EDGES = [12_208, 15_549, 20_188, 26_700, 35_136, 46_575, 62_005, 82_679, 109_956]
WAGE_EDGES = [round(e / (1.0 - IESS_EMP_RATE), 2) for e in BASE_EDGES]

AMOUNTS = [
    8_000, 12_000, 13_482, 15_000, 17_172, 20_000, 22_295, 25_000, 29_486,
    35_000, 38_803, 45_000, 51_436, 60_000, 68_476, 80_000, 91_308, 110_000,
    121_431, 150_000,
]


def calc_ir_base(base):
    for lo, hi, btax, rate in BRACKETS:
        if hi is None or base <= hi:
            return btax + max(0.0, base - lo) * rate
    return 0.0


def points():
    out = []
    for fam, extra in [('employee_single', {}), ('employee_2deps', {'children': [4, 8]})]:
        for w in AMOUNTS:
            iess = w * IESS_EMP_RATE
            base = w - iess
            ir = calc_ir_base(base)
            case = {'age': 35, 'wages': w}
            case.update(extra)
            out.append(F.pt(fam, case, w, {'1100:incomeTax': ir, '2100:employeeSocial': iess}, WAGE_EDGES))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
