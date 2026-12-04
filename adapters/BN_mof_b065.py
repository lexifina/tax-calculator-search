"""Brunei Darussalam (MOFE): Non-resident Withholding Tax — Public Ruling PR 004/2017 worked examples.

Official published document (text saved at raw/BN_mof_b065/source.txt):
  https://www.mof.gov.bn/wp-content/uploads/2025/10/PR_004-2017_Public_Ruling_on_Witholding_of_Tax.pdf
Statute:
  Income Tax Act (Chapter 35) ss. 9(4), 9(5)(a)-(d), 35(2), 35(2A), 35(3), 35(6), 37, 37A, 37B.
Heading 1200 (corporate / non-resident withholding tax; model gap).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BN_mof_b065'
URL = 'https://www.mof.gov.bn/wp-content/uploads/2025/10/PR_004-2017_Public_Ruling_on_Witholding_of_Tax.pdf'

META = {
    'id': ID,
    'country': 'BN',
    'tax': 'Brunei non-resident withholding tax (PR 004/2017 worked examples, Cap. 35)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'pdf-examples',
    'case_kind': 'company',
    'currency': 'BND',
    'points': True,
    'headings': {
        '1200': 'Non-resident withholding tax (Income Tax Act Cap. 35 ss. 9, 35, 37B), BND',
    },
    'families': [
        {'name': 'wht_interest'},
        {'name': 'wht_royalty'},
        {'name': 'wht_knowledge'},
        {'name': 'wht_technical_service'},
        {'name': 'wht_management'},
        {'name': 'wht_director_fee'},
        {'name': 'wht_exempt'},
    ],
    'edges': [],
    'law_urls': [URL],
    'law_keywords': ['Withholding of Tax', 'PR 004/2017', '2.5%', '10%', 'Section 35', 'Section 37B'],
}

INPUTS = {
    'nonResidentPaymentAmount': 'Gross specified payment to non-resident (BND)',
    'nonResidentPaymentType': 'Payment category (interest, royalty, knowledge, technical_service, management, movable_rent, director_fee, exempt)',
}

# 17 worked examples in BND verbatim from MOFE Public Ruling PR 004/2017 (republished Oct 2025).
_EXAMPLES = [
    # (family, ptype, gross_bnd, wht_bnd, example_ref)
    ('wht_technical_service', 'technical_service', 20000.0, 2000.0, 'Ex 1'),
    ('wht_management', 'management', 4000.0, 400.0, 'Ex 2'),
    ('wht_interest', 'interest', 500.0, 12.50, 'Ex 3'),
    ('wht_interest', 'interest', 15000.0, 375.0, 'Ex 4'),
    ('wht_royalty', 'royalty', 250000.0, 25000.0, 'Ex 5'),
    ('wht_knowledge', 'knowledge', 17000.0, 1700.0, 'Ex 6'),
    ('wht_technical_service', 'technical_service', 100000.0, 10000.0, 'Ex 7'),
    ('wht_royalty', 'royalty', 20000.0, 2000.0, 'Ex 9 (software portion of 100k)'),
    ('wht_management', 'management', 200000.0, 20000.0, 'Ex 17'),
    ('wht_director_fee', 'director_fee', 5100.0, 510.0, 'Ex 18'),
    ('wht_director_fee', 'director_fee', 4000.0, 400.0, 'Ex 19'),
    ('wht_interest', 'interest', 1500.0, 37.50, 'Ex 20'),
    ('wht_technical_service', 'technical_service', 40000.0, 4000.0, 'Ex 24 (non-refundable deposit)'),
    ('wht_exempt', 'exempt', 500.0, 0.0, 'Ex 26 (refundable deposit)'),
    ('wht_technical_service', 'technical_service', 4500.0, 450.0, 'Ex 27 (staff training portion)'),
    ('wht_exempt', 'exempt', 2000.0, 0.0, 'Ex 28 (employee salary)'),
    ('wht_management', 'management', 5000.0, 500.0, 'Ex 30'),
]


_KIND_MAP = {
    'interest': 'interest',
    'royalty': 'royalty',
    'knowledge': 'services',
    'technical_service': 'services',
    'management': 'services',
}


def points():
    pts = []
    for fam, ptype, gross, wht, ref in _EXAMPLES:
        k = _KIND_MAP.get(ptype)
        payments = [{'kind': k, 'amount': gross}] if k else []
        case = {
            'kind': 'company',
            'profit': 0,
            'turnover': 0,
            'company': {'paymentsAbroad': payments},
            'extra': {
                'nonResidentPaymentAmount': gross,
                'nonResidentPaymentType': ptype,
                'exampleRef': ref,
            },
        }
        pts.append(F.pt(fam, case, gross, {'1200': wht}))
    return F.number(pts)


run = F.runner(ID, points, 'source.txt')
