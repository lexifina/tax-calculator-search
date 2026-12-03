"""Brazil (Minas Gerais / SEF-MG): Tabela para Calculo do ICMS em Atraso (Comunicado SAIF n. 036/2026).

Official published table (HTML saved at raw/BR_fazendatabelaatr/source.html):
  https://www.fazenda.mg.gov.br/empresas/legislacao_tributaria/comunicados/tabela_atraso.html
Statute:
  - Lei Estadual MG n. 6.763/1975, Art. 56 I (multa de mora: 0.15%/day days 1-30, 9% days 31-60, 12% >60d)
  - Resolucao SEF/MG n. 2.880/1997, Arts. 1o and 2o (SELIC juros de mora on tributo + multa; 1% in payment month)
  - Comunicado SAIF n. 036 de 1o de dezembro de 2026 (MG de 02/12/2026): cumulative SELIC rates for Dec 2026 payment.
Heading 6000 (other taxes / statutory late-payment additions; model gap).
"""
from datetime import date
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'BR_fazendatabelaatr'
URL = 'https://www.fazenda.mg.gov.br/empresas/legislacao_tributaria/comunicados/tabela_atraso.html'

META = {
    'id': ID,
    'country': 'BR',
    'tax': 'Minas Gerais SEF-MG ICMS late-payment table (Comunicado SAIF n. 036/2026, Res. 2.880/1997)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'static-table',
    'case_kind': 'household',
    'currency': 'BRL',
    'points': True,
    'headings': {
        '6000': 'Total statutory late-payment additions (Multa de Mora + Juros de Mora, BRL)',
    },
    'families': [
        {'name': 'mg_icms_same_month'},
        {'name': 'mg_icms_late_1_30d'},
        {'name': 'mg_icms_late_31_60d'},
        {'name': 'mg_icms_late_over_60d'},
    ],
    'edges': [],
    'law_urls': [
        URL,
        'https://www.fazenda.mg.gov.br/empresas/legislacao_tributaria/resolucoes/1997/rr2880_1997.html',
    ],
    'law_keywords': ['Comunicado SAIF', '2.880/97', '0,15%', '9%', '12%', 'SELIC'],
}

INPUTS = {
    'dueDate': 'ICMS due date (YYYY-MM-DD, 2026)',
    'paymentDate': 'Payment date in December 2026 (YYYY-MM-DD)',
    'taxDue': 'Original ICMS principal (BRL)',
}


def _parse_selic_2026():
    src = os.path.join(F.raw_dir(ID), 'source.html')
    txt = open(src, encoding='latin-1', errors='replace').read()
    # Table pairs 2026 (left column) with 2023 (right column), starting at Jan/2026 = 11,923467
    pos = txt.find('11,923467')
    if pos < 0:
        raise ValueError('2026 SELIC block not found in raw/BR_fazendatabelaatr/source.html')
    nums = re.findall(r'\b\d{1,2},\d{6}\b', txt[pos:])
    evens = nums[0::2][:11]
    if len(evens) != 11 or evens[0] != '11,923467' or evens[10] != '1,000000':
        raise ValueError(f'Unexpected 2026 SELIC rates extracted: {evens}')
    rates = {i + 1: float(evens[i].replace(',', '.')) for i in range(11)}
    rates[12] = 0.0
    return rates


def _calc_from_table(selic_by_month, principal, due_iso, pay_iso):
    due = date.fromisoformat(due_iso)
    pay = date.fromisoformat(pay_iso)
    days = (pay - due).days
    if days <= 0:
        return 0.0
    if days <= 30:
        multa_rate = 0.0015 * days
    elif days <= 60:
        multa_rate = 0.09
    else:
        multa_rate = 0.12
    multa = round(principal * multa_rate, 2)
    selic_pct = selic_by_month[due.month]
    # Comunicado SAIF n. 036/2026 cites Art. 2o of Resolucao 2.880/1997 (juros on principal + multa)
    juros = round((principal + multa) * selic_pct / 100.0, 2)
    return round(multa + juros, 2)


def points():
    selic = _parse_selic_2026()
    specs = [
        ('mg_icms_same_month', '2026-12-04', '2026-12-18', [1000, 10000, 50000]),
        ('mg_icms_late_1_30d', '2026-11-19', '2026-12-04', [1000, 10000, 50000]),
        ('mg_icms_late_1_30d', '2026-11-10', '2026-12-10', [10000]),
        ('mg_icms_late_31_60d', '2026-10-20', '2026-12-04', [1000, 10000, 50000]),
        ('mg_icms_late_over_60d', '2026-09-15', '2026-12-10', [10000]),
        ('mg_icms_late_over_60d', '2026-06-15', '2026-12-10', [10000]),
        ('mg_icms_late_over_60d', '2026-04-20', '2026-12-10', [10000]),
        ('mg_icms_late_over_60d', '2026-01-20', '2026-12-10', [1000, 10000, 50000]),
    ]
    pts = []
    for fam, d0, d1, amts in specs:
        for amt in amts:
            total = _calc_from_table(selic, amt, d0, d1)
            case = {
                'wages': amt,
                'household': {'region': 'Minas Gerais'},
                'extra': {'dueDate': d0, 'paymentDate': d1, 'taxDue': amt},
            }
            pts.append(F.pt(fam, case, amt, {'6000': total}))
    return F.number(pts)


run = F.runner(ID, points, 'source.html')
