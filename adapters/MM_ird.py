"""Myanmar — IRD Non-Resident Citizen Foreign-Currency Salary PAYE Calculator (FY 2026-2027)."""
from adapters import _fixed as F

ID = 'MM_ird'
URL = 'https://paye.ird.gov.mm/'

META = {
    'id': ID,
    'country': 'MM',
    'tax': 'Non-resident citizen foreign-currency salary income tax (PAYE)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'client_js',
    'access': 'client_js',
    'case_kind': 'household',
    'points': True,
    'currency': 'MMK',
    'url': URL,
    'headings': {
        '1100': 'Non-resident citizen annual salary tax (min of 2% flat and progressive), MMK',
    },
    'families': [],
    'note': 'Official IRD paye.ird.gov.mm client-side JS (fiscalYear=4, 2026-2027 default): exempt <=4.8M, else min(2% flat, progressive after allowances).',
}


def _js_calc(gross, parents=0, married=False, children=0):
    if gross <= 4_800_000:
        return 0.0
    fix_rate = gross * 0.02
    basic = min(gross * 0.20, 10_000_000)
    allow = basic + parents * 1_000_000 + (1_000_000 if married else 0) + children * 500_000
    net = max(0.0, gross - allow)
    layer = F.brackets(net, [
        (2_000_000, 0.0), (10_000_000, 0.05), (30_000_000, 0.10),
        (50_000_000, 0.15), (70_000_000, 0.20), (None, 0.25),
    ])
    return round(min(fix_rate, layer), 2)


def points():
    pts = []
    for g in [2_400_000, 4_800_000, 4_800_001, 5_000_000]:
        pts.append(F.pt(
            'threshold_edges',
            {'kind': 'household', 'gross': g, 'parents': 0, 'married': False, 'num_children': 0},
            g,
            {'1100': _js_calc(g)},
            edges=[4_800_000],
            note=f'Gross {g}',
        ))
    for g in [6_000_000, 10_000_000, 20_000_000, 40_000_000, 80_000_000, 150_000_000]:
        pts.append(F.pt(
            'single_nrc',
            {'kind': 'household', 'gross': g, 'parents': 0, 'married': False, 'num_children': 0},
            g,
            {'1100': _js_calc(g)},
            note=f'Single gross {g}',
        ))
    fam_cases = [
        (5_000_000, 2, True, 2, 'layer=0 beats 2% flat'),
        (6_000_000, 1, True, 1, 'layer<2% flat'),
        (10_000_000, 2, True, 2, 'layer vs 2% flat'),
        (15_000_000, 2, True, 3, '2% flat beats layer'),
        (40_000_000, 2, True, 2, 'high income 2% cap'),
        (75_000_000, 0, True, 2, 'high income 2% cap'),
    ]
    for g, p, m, ch, note in fam_cases:
        pts.append(F.pt(
            'family_allowances_nrc',
            {'kind': 'household', 'gross': g, 'parents': p, 'married': m, 'num_children': ch},
            g,
            {'1100': _js_calc(g, p, m, ch)},
            note=note,
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
