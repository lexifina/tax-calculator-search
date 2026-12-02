"""France: Service-Public.gouv.fr F14203 (Droits de donation - abattements et barème, vérifié le 13 mai 2026).
URL: https://www.service-public.fr/particuliers/vosdroits/F14203 (raw/FR_servicepublic/source.txt).
Fixed-point adapter (points=True) for OECD 4300 gift tax across modelled relationships and brackets, plus
extra_points() for great-grandchild, nephew/niece, 4th-degree collateral, and disability allowance (159,325 EUR).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'FR_servicepublic'
URL = 'https://www.service-public.fr/particuliers/vosdroits/F14203'

META = {
    'id': ID,
    'country': 'FR',
    'tax': 'Droits de donation (Service-Public.fr F14203)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'EUR',
    'url': URL,
    'headings': {'4300': 'Droits de donation (EUR)'},
    'families': [
        {'name': 'child', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'child'}},
        {'name': 'grandchild', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'grandchild'}},
        {'name': 'spouse', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'spouse'}},
        {'name': 'parent', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'parent'}},
        {'name': 'sibling', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'sibling'}},
        {'name': 'unrelated', 'income_key': 'amount', 'case': {'kind': 'transfer', 'transfer': 'gift', 'relation': 'unrelated'}},
    ],
    'extra_inputs': {
        'relation_extended': 'great_grandchild (5,310 EUR allowance), nephew_niece (7,967 EUR allowance, 55%), relative_4th (0 EUR allowance, 55%)',
        'disabled': 'personne en situation de handicap (+159,325 EUR cumulative allowance)',
    },
    'note': 'Official Service-Public.fr fiche F14203 (vérifié 13 mai 2026). Published examples truncate fractional euro totals; schedule formulas match CGI art. 777 & 779.',
}

INPUTS = {
    'montant de la donation': 'amount',
    'lien de parenté avec le donateur': 'relation',
}

DIRECT_LINE = [
    (8_072, 0.05),
    (12_109, 0.10),
    (15_932, 0.15),
    (552_324, 0.20),
    (902_838, 0.30),
    (1_805_677, 0.40),
    (None, 0.45),
]

SPOUSE_PACS = [
    (8_072, 0.05),
    (15_932, 0.10),
    (31_865, 0.15),
    (552_324, 0.20),
    (902_838, 0.30),
    (1_805_677, 0.40),
    (None, 0.45),
]

SIBLING = [
    (24_430, 0.35),
    (None, 0.45),
]

SCHEDULES = [
    ('child', 'child', 100_000, DIRECT_LINE, [50_000, 100_000, 110_000, 120_000, 200_000, 700_000, 1_100_000, 2_000_000]),
    ('grandchild', 'grandchild', 31_865, DIRECT_LINE, [25_000, 31_865, 50_000, 100_000, 300_000]),
    ('spouse', 'spouse', 80_724, SPOUSE_PACS, [50_000, 80_724, 100_000, 200_000, 700_000]),
    ('parent', 'parent', 100_000, DIRECT_LINE, [100_000, 200_000, 500_000]),
    ('sibling', 'sibling', 15_932, SIBLING, [10_000, 15_932, 30_000, 50_000, 100_000]),
    ('unrelated', 'unrelated', 0, [(None, 0.60)], [10_000, 20_000, 100_000]),
]


def calc_tax(amount, allowance, table):
    taxable = max(0, amount - allowance)
    return round(F.brackets(taxable, table), 2)


def points():
    out = []
    for fam, rel, allow, table, amounts in SCHEDULES:
        edges = [allow] + [allow + up for up, _ in table if up is not None]
        for amt in amounts:
            c = {'kind': 'transfer', 'transfer': 'gift', 'relation': rel, 'amount': amt}
            out.append(F.pt(fam, c, amt, {'4300': calc_tax(amt, allow, table)}, edges=edges))
    return F.number(out)


def extra_points():
    return [
        F.pt('great_grandchild', {'kind': 'transfer', 'transfer': 'gift', 'amount': 20_000, 'extra': {'relation_extended': 'great_grandchild'}}, 20_000, {'4300': 1_194.0}),
        F.pt('nephew_niece', {'kind': 'transfer', 'transfer': 'gift', 'amount': 20_000, 'extra': {'relation_extended': 'nephew_niece'}}, 20_000, {'4300': 6_618.0}),
        F.pt('relative_4th', {'kind': 'transfer', 'transfer': 'gift', 'amount': 20_000, 'extra': {'relation_extended': 'relative_4th'}}, 20_000, {'4300': 11_000.0}),
        F.pt('child_disabled', {'kind': 'transfer', 'transfer': 'gift', 'amount': 300_000, 'relation': 'child', 'extra': {'disabled': True}}, 300_000, {'4300': 6_329.0}),
    ]


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
