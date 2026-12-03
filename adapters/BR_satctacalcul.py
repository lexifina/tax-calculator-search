"""Brazil (Santa Catarina / SEF-SC): Calculo de Acrescimos Legais sobre ICMS (Multa e Juros de Mora).

Live ASP.NET WebForms calculator:
  https://sat.sef.sc.gov.br/tax.net/tax.net.ctacte/CTA_CalculoAcrescimosICMS.aspx
Statute:
  Santa Catarina Lei n. 5.983/1981, Art. 69 (juros de mora = monthly accumulated SELIC from 1st day
  of month following due date through last day of month prior to payment + 1% in payment month) and
  Art. 69-A (multa de mora = 0.3% per day of delay, capped at 20%).
  Monthly SELIC rates published by Banco Central do Brasil (SGS series 4390).
Heading 6000 (other taxes / statutory late-payment additions; model gap).
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'BR_satctacalcul'
URL = 'https://sat.sef.sc.gov.br/tax.net/tax.net.ctacte/CTA_CalculoAcrescimosICMS.aspx'
PRINCIPALS = [1_000, 5_000, 10_000, 50_000, 100_000]

META = {
    'id': ID,
    'country': 'BR',
    'tax': 'Santa Catarina SEF-SC ICMS late-payment additions (multa + juros de mora, Lei 5.983/1981 Arts. 69, 69-A)',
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
        {'name': 'sc_icms_late_30d'},
        {'name': 'sc_icms_late_90d'},
    ],
    'edges': [],
    'law_urls': [
        'https://legislacao.sef.sc.gov.br/html/leis/1981/lei_81_5983.htm',
        'https://api.bcb.gov.br/dados/serie/bcdata.sgs.4390/dados?formato=json&dataInicial=01/01/2026&dataFinal=31/12/2026',
    ],
    'law_keywords': ['Lei 5.983', 'Art. 69', 'Art. 69-A', 'SELIC', '0,3%'],
}

INPUTS = {
    'dtVencimento': 'ICMS due date (dd/mm/yyyy, 10/01/2026)',
    'dtPagto': 'payment date (dd/mm/yyyy, 09/02/2026 for 30d or 10/04/2026 for 90d)',
    'txtVlOrigICMS': 'original ICMS principal (BRL)',
}


def points():
    pts = []
    for fam, d0, d1 in (
        ('sc_icms_late_30d', '10/01/2026', '09/02/2026'),
        ('sc_icms_late_90d', '10/01/2026', '10/04/2026'),
    ):
        for amt in PRINCIPALS:
            case = {
                'wages': amt,
                'household': {'region': 'Santa Catarina'},
                'extra': {
                    'dtVencimento': d0,
                    'dtPagto': d1,
                    'txtVlOrigICMS': amt,
                },
            }
            pts.append({'family': fam, 'case': case, 'amount': amt, 'edges': []})
    return pts


def _parse_br_num(s):
    return float(s.replace('.', '').replace(',', '.'))


def _extract_input(body_txt, name):
    m = re.search(r'<input[^>]+name="' + re.escape(name) + r'"[^>]*value="([^"]*)"', body_txt)
    if not m:
        m = re.search(r'<input[^>]+value="([^"]*)"[^>]*name="' + re.escape(name) + r'"', body_txt)
    return html.unescape(m.group(1)) if m else None


def run(case):
    ex = case.get('extra') or {}
    amt = float(ex.get('txtVlOrigICMS', case.get('wages', 0)))
    d0 = ex.get('dtVencimento', '10/01/2026')
    d1 = ex.get('dtPagto', '09/02/2026')
    amt_str = ('%.2f' % amt).replace('.', ',')
    key = {'dtVencimento': d0, 'dtPagto': d1, 'txtVlOrigICMS': amt_str}

    def get():
        st0, b0 = fetch(URL, 'GET')
        if st0 != 200:
            raise FetchError('GET HTTP %s' % st0)
        t0 = b0.decode('utf-8', 'replace')
        form = {
            '__VIEWSTATE': _extract_input(t0, '__VIEWSTATE') or '',
            '__VIEWSTATEGENERATOR': _extract_input(t0, '__VIEWSTATEGENERATOR') or '',
            '__EVENTVALIDATION': _extract_input(t0, '__EVENTVALIDATION') or '',
            'ctl00$dtVencimento': d0,
            'ctl00$dtPagto': d1,
            'ctl00$txtVlOrigICMS': amt_str,
            'ctl00$btnCalcular': 'Calcular',
        }
        st1, b1 = fetch(URL, 'POST', form)
        if st1 != 200:
            raise FetchError('POST HTTP %s' % st1)
        return b1

    def parse(b):
        t = b.decode('utf-8', 'replace')
        multa = _extract_input(t, 'ctl00$txtVlMulta')
        juros = _extract_input(t, 'ctl00$txtVlJuros')
        if multa is None or juros is None:
            raise FetchError('missing Multa/Juros in response')
        total_add = round(_parse_br_num(multa) + _parse_br_num(juros), 2)
        return {'6000': total_add}

    return cached(ID, key, get, parse)
