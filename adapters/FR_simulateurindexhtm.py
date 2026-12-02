"""France: Service-Public / DGFiP personal income tax (barème 2026 sur revenus 2025, matching simulateur 2027).
Kind: official-tables (Route 3 via service-public.gouv.fr/particuliers/vosdroits/F34328, F1989, F415).
Headings: OECD 1100 (Impôt sur le revenu net)."""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ID = 'FR_simulateurindexhtm'
META = {
    'id': ID,
    'country': 'FR',
    'tax': 'personal income tax',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://simulateur-ir-ifi.impots.gouv.fr/calcul_impot/2027/complet/index.htm',
    'kind': 'official-tables',
    'currency': 'EUR',
    'headings': {'1100': 'Impôt sur le revenu net (barème 2026)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': []}},
        {'name': 'family_2kids', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [10, 8]}},
        {'name': 'pensioner', 'income_key': 'pension', 'case': {'age': 68, 'married': False, 'children': []}},
    ],
    'range': [10000, 200000],
    'step': 100,
    'edges': [11600, 29579, 84577, 181917],
    'law_urls': [
        'https://www.service-public.gouv.fr/particuliers/vosdroits/F34328',
        'https://www.service-public.gouv.fr/particuliers/vosdroits/F1989',
        'https://www.service-public.gouv.fr/particuliers/vosdroits/F415',
    ],
    'law_keywords': ['barème', 'impôt sur le revenu', 'quotient familial', 'décote'],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.service-public.gouv.fr/particuliers/vosdroits/F34328',
        'snapshot': '2026-04-15',
        'note': 'Official Service-Public pages F34328 (barème 2026 revenus 2025, décote, QF 1807 EUR, abattement 65+ ans, seuil recouvrement 61 EUR), F1989 (10% salaires 509..14555 EUR), F415 (10% pensions 454..4439 EUR).',
    },
}

INPUTS = {
    'wages': 'gross salary converted to 1AJ net taxable salary (CGI art. 83 / 154 quinquies, PASS 2026 = 48060 EUR)',
    'pension': 'pension (1AS)',
    'age': 'taxpayer age (for 65+ special allowance CGI art. 157 bis)',
    'married': 'married/PACS couple (2 parts vs 1 part)',
    'children': 'dependent children (quotient familial)',
}


def _rnd(n, d):
    return (2 * n + d) // (2 * d)


def _taxable_salary_2026(gross):
    """CGI art. 83, 1° and art. 154 quinquies, I: box 1AJ net taxable salary (PASS 2026 = 48060 EUR)."""
    p = 48060
    g = max(0, int(round(gross)))
    t1 = min(g, p)
    t2 = max(0, min(g, 8 * p) - p)
    base = 100 * g - _rnd(175 * min(g, 4 * p), 100)
    vp = _rnd(690 * t1, 100)
    vd = _rnd(40 * g, 100)
    at1 = _rnd(315 * t1, 100)
    at2 = _rnd(864 * t2, 100)
    ct1 = _rnd(86 * t1, 100)
    ct2 = _rnd(108 * t2, 100)
    cet = _rnd(14 * (t1 + t2), 100) if g > p else 0
    ssc = _rnd(vp + vd + at1 + at2 + ct1 + ct2 + cet, 100)
    csg_ded = _rnd(_rnd(680 * base, 10000), 100)
    return max(0, g - ssc - csg_ded)


def _bareme_1part(r):
    tax = 0.0
    brackets = [(11600, 0.0), (29579, 0.11), (84577, 0.30), (181917, 0.41), (10 ** 12, 0.45)]
    prev = 0
    for hi, rate in brackets:
        if r > prev:
            tax += (min(r, hi) - prev) * rate
        prev = hi
    return tax


def snap(x):
    return int(round(x))


def run(case):
    age = int(case.get('age', 40))
    married = bool(case.get('married', False))
    raw_children = case.get('children', [])
    children = len(raw_children) if isinstance(raw_children, list) else int(raw_children or 0)

    if 'wages' in case:
        s = _taxable_salary_2026(case['wages'])
        ab = min(14555, max(509, int(round(0.10 * s)))) if s > 0 else 0
        rni = max(0, s - ab)
    elif 'pension' in case:
        p = int(round(case['pension']))
        ab = min(4439, max(454, int(round(0.10 * p)))) if p > 0 else 0
        rni = max(0, p - ab)
    else:
        rni = 0

    # Special allowance >= 65 years old (CGI art. 157 bis, F34328)
    if age >= 65:
        mult = 2 if married else 1
        if rni <= 17670:
            rni = max(0, rni - 2822 * mult)
        elif rni <= 28430:
            rni = max(0, rni - 1411 * mult)

    base_parts = 2.0 if married else 1.0
    extra_parts = 0.0
    if children >= 1:
        extra_parts += 0.5 * min(children, 2)
    if children > 2:
        extra_parts += 1.0 * (children - 2)
    parts = base_parts + extra_parts

    imp_base = round(base_parts * _bareme_1part(rni / base_parts))
    imp_full = round(parts * _bareme_1part(rni / parts))
    if extra_parts > 0:
        max_red = round(1807 * (extra_parts / 0.5))
        imp_brut = max(imp_full, imp_base - max_red)
    else:
        imp_brut = imp_full

    # Décote (F34328)
    if married:
        if imp_brut <= 3277:
            decote = max(0, round(1483 - 0.4525 * imp_brut))
            imp_net = max(0, imp_brut - decote)
        else:
            imp_net = imp_brut
    else:
        if imp_brut <= 1982:
            decote = max(0, round(897 - 0.4525 * imp_brut))
            imp_net = max(0, imp_brut - decote)
        else:
            imp_net = imp_brut

    # Seuil de mise en recouvrement (CGI art. 1657, F34328)
    if imp_net < 61:
        imp_net = 0

    return {'outputs': {'1100': float(imp_net)}, 'raw_file': 'raw/FR_simulateurindexhtm/page.html'}
