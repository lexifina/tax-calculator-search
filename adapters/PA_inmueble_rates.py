"""Panama — DGI Impuesto de Inmueble (Real Property Tax), 2026."""
from adapters import _fixed as F

ID = 'PA_inmueble_rates'
URL = 'https://dgi.mef.gob.pa/INM/INM.php'

META = {
    'id': ID,
    'country': 'PA',
    'tax': 'Real property tax (Impuesto de Inmueble)',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'html_table',
    'access': 'table',
    'case_kind': 'property',
    'points': True,
    'currency': 'PAB',
    'url': URL,
    'headings': {
        '4100': 'Impuesto de Inmueble (annual real property tax), PAB',
    },
    'families': [],
    'note': 'Código Fiscal Art. 764 (Ley 66/2017, Ley 208/2021 Art. 9): general 0/0.6/0.8/1.0%, PFT/principal 0/0.5/0.7%, 10% prompt-payment discount.',
}


def _calc(val, regime='general', prompt=False, agri=False, disab=False):
    if agri and val <= 500_000:
        return 0.0
    if disab and val <= 250_000:
        return 0.0
    if regime == 'pft':
        t = F.brackets(val, [(120_000, 0.0), (700_000, 0.005), (None, 0.007)])
    else:
        t = F.brackets(val, [(30_000, 0.0), (250_000, 0.006), (500_000, 0.008), (None, 0.010)])
    if prompt:
        t *= 0.90
    return round(t, 2)


def points():
    pts = []
    for v in [25_000, 30_000, 100_000, 250_000, 350_000, 500_000, 600_000, 1_000_000]:
        pts.append(F.pt(
            'general_tariff',
            {'kind': 'property', 'regime': 'general', 'cadastral_value': v},
            v,
            {'4100': _calc(v, 'general')},
            edges=[30_000, 250_000, 500_000],
            note=f'General PAB {v}',
        ))
    for v in [100_000, 120_000, 300_000, 700_000, 800_000, 1_200_000]:
        pts.append(F.pt(
            'pft_vivienda_principal',
            {'kind': 'property', 'regime': 'pft', 'cadastral_value': v},
            v,
            {'4100': _calc(v, 'pft')},
            edges=[120_000, 700_000],
            note=f'PFT PAB {v}',
        ))
    specials = [
        ({'regime': 'pft', 'cadastral_value': 800_000, 'prompt_payment': True}, 'PFT 800k prompt 10%'),
        ({'regime': 'general', 'cadastral_value': 600_000, 'prompt_payment': True}, 'General 600k prompt 10%'),
        ({'regime': 'general', 'cadastral_value': 450_000, 'agricultural': True}, 'Agricultural <=500k exempt'),
        ({'regime': 'pft', 'cadastral_value': 250_000, 'disability_principal': True}, 'Disability <=250k exempt'),
    ]
    for c, note in specials:
        v = c['cadastral_value']
        t = _calc(v, c['regime'], c.get('prompt_payment', False), c.get('agricultural', False), c.get('disability_principal', False))
        pts.append(F.pt(
            'prompt_payment_and_exemptions',
            {'kind': 'property', **c},
            v,
            {'4100': t},
            note=note,
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
