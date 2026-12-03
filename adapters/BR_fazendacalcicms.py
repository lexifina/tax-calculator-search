"""Brazil (Minas Gerais / SEF-MG): Calculo de ICMS em Atraso (Live Official Calculator).

Live form:
  https://www2.fazenda.mg.gov.br/sol/ctrl/SOL/DEMONSTR/CALC_ICMS_VENC_01
Statute:
  - Lei Estadual MG n. 6.763/1975, Art. 56 I (multa de mora: 0.15%/day days 1-30, 9% days 31-60, 12% >60d)
  - Resolucao SEF/MG n. 2.880/1997, Arts. 1o and 2o (SELIC juros de mora on tributo + multa; 1% in payment month)
  - Comunicado SAIF n. 036 de 1o de dezembro de 2026 (MG de 02/12/2026)
Heading 6000 (other taxes / statutory late-payment additions; model gap).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'BR_fazendacalcicms'
URL = 'https://www2.fazenda.mg.gov.br/sol/ctrl/SOL/DEMONSTR/CALC_ICMS_VENC_01'

META = {
    'id': ID,
    'country': 'BR',
    'tax': 'Minas Gerais SEF-MG ICMS late-payment calculator (multa + juros de mora)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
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
        'https://www.fazenda.mg.gov.br/empresas/legislacao_tributaria/comunicados/tabela_atraso.html',
        'https://www.fazenda.mg.gov.br/empresas/legislacao_tributaria/resolucoes/1997/rr2880_1997.html',
    ],
    'law_keywords': ['Comunicado SAIF', '2.880/97', '0,15%', '9%', '12%', 'SELIC'],
}

INPUTS = {
    'dueDate': 'ICMS due date (YYYY-MM-DD, 2026)',
    'paymentDate': 'Payment date in December 2026 (YYYY-MM-DD)',
    'taxDue': 'Original ICMS principal (BRL)',
}


def points():
    specs = [
        ('mg_icms_same_month', '2026-12-04', '2026-12-18', [1000, 10000]),
        ('mg_icms_late_1_30d', '2026-11-19', '2026-12-04', [1000, 10000, 50000]),
        ('mg_icms_late_1_30d', '2026-11-10', '2026-12-10', [10000]),
        ('mg_icms_late_31_60d', '2026-10-20', '2026-12-04', [1000, 10000, 50000]),
        ('mg_icms_late_over_60d', '2026-06-15', '2026-12-10', [10000]),
        ('mg_icms_late_over_60d', '2026-01-20', '2026-12-10', [1000, 10000, 50000]),
    ]
    pts = []
    for fam, d0, d1, amts in specs:
        for amt in amts:
            case = {
                'wages': amt,
                'household': {'region': 'Minas Gerais'},
                'extra': {'dueDate': d0, 'paymentDate': d1, 'taxDue': amt},
            }
            pts.append({'family': fam, 'case': case, 'amount': amt, 'edges': []})
    return pts


def _iso_to_br(s):
    y, m, d = s.split('-')
    return f'{d}/{m}/{y}'


def _parse_br_num(s):
    return float(s.replace('.', '').replace(',', '.'))


def run(case):
    ex = case.get('extra') or {}
    amt = float(ex.get('taxDue', case.get('wages', 0)))
    d0 = _iso_to_br(ex['dueDate'])
    d1 = _iso_to_br(ex['paymentDate'])
    amt_str = ('%.2f' % amt).replace('.', ',')
    key = {'dtmDataVencimento': d0, 'novaDataPagamento': d1, 'txtValorICMS': amt_str}

    def fetch_fn():
        form = {
            'ACAO': 'CALCULAR',
            'dtmDataVencimento': d0,
            'novaDataPagamento': d1,
            'txtValorICMS': amt_str,
        }
        st, body = fetch(URL, 'POST', form)
        if st != 200:
            raise FetchError(f'POST returned HTTP {st}')
        return body

    def parse_fn(body):
        txt = body.decode('latin-1', errors='replace')
        m_multa = re.search(
            r'class="ctnbdy"[^>]*>\s*<span[^>]+id="lblMultaMora"[^>]*>\s*([0-9.,]+)\s*</span>', txt
        )
        m_juros = re.search(
            r'class="ctnbdy"[^>]*>\s*<span[^>]+id="lblJurosMora"[^>]*>\s*([0-9.,]+)\s*</span>', txt
        )
        if not (m_multa and m_juros):
            raise ValueError('Could not parse lblMultaMora / lblJurosMora from SEF-MG response')
        multa = _parse_br_num(m_multa.group(1))
        juros = _parse_br_num(m_juros.group(1))
        return {'6000': round(multa + juros, 2)}

    return cached(ID, key, fetch_fn, parse_fn, ext='html')
