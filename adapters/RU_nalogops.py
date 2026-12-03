"""Russia: FNS Individual Entrepreneur (IP) Social Security Contributions Calculator (2026).
Kind: html-form.
URL: https://www.nalog.gov.ru/rn77/service/ops/
Computes annual fixed OPS+OMS contribution (57,390 RUB for 2026) plus 1% OPS contribution
on annual self-employment income exceeding 300,000 RUB (up to statutory cap 321,818 RUB).
Full calendar year 01.01.2026 - 31.12.2026, standard individual entrepreneur (c=false, lp=false, nt=false).
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'RU_nalogops'
URL = 'https://www.nalog.gov.ru/rn77/service/ops/'

META = {
    'id': ID,
    'country': 'RU',
    'tax': 'Individual entrepreneur (IP) social security contributions (OPS + OMS), FNS (2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'currency': 'RUB',
    'headings': {
        '2300': 'Итого (total annual fixed OPS/OMS + 1% OPS over 300,000 RUB)',
    },
    'families': [
        {'name': 'self_employed', 'income_key': 'selfEmployment', 'case': {'age': 40}},
    ],
    'range': [10000, 50000000],
    'step': 1,
    'edges': [0, 299999, 300000, 300001, 1000000, 32481800, 32481900, 40000000],
    'law_urls': [],
    'law_keywords': ['страховые взносы', 'ст. 430 НК РФ', 'фиксированный размер', '2026'],
}

INPUTS = {
    'y': '2026 (tax year)',
    'df': '01.01.2026 (period start)',
    'dt': '31.12.2026 (period end, full calendar year)',
    'v': 'annual self-employment income if > 300,000 RUB, else empty',
    'c': 'false (no 2020 COVID relief)',
    'lp': 'false (not a military pensioner)',
    'nt': 'false (not new territories special regime)',
}

_NUM_RE = re.compile(r'<b>\s*Итого\s*</b>\s*</td>\s*<td[^>]*>\s*<b>\s*([\d\s\xa0]+,\d{2})\s*</b>', re.S)


def _parse_rub(s):
    return float(s.replace('\xa0', '').replace(' ', '').replace(',', '.'))


def snap(x):
    return int(round(x))


def run(case):
    inc = snap(case.get('selfEmployment', 0))
    v = str(inc) if inc > 300000 else ''
    inp = {'y': 2026, 'v': v}

    def get():
        qurl = f'{URL}?y=2026&df=01.01.2026&dt=31.12.2026&v={v}&c=false&lp=false&nt=false'
        st, body = fetch(qurl)
        if st != 200:
            raise FetchError(f'{ID}: HTTP {st} from {qurl}')
        return body

    def parse(b):
        html = b.decode('utf-8', 'replace')
        m = _NUM_RE.search(html)
        if not m:
            raise FetchError(f'{ID}: No Итого result in FNS OPS response for v={v}')
        return {'2300': round(_parse_rub(m.group(1)), 2)}

    return cached(ID, inp, get, parse, ext='html')
