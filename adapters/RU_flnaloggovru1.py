"""Russia: Federal Tax Service (FNS / ФНС России) Transport Tax Calculator (Транспортный налог).
case_kind vehicle (OECD 5200).
Calculates vehicle transport tax for passenger cars in Moscow (region 77) under Russian Tax Code Ch. 28 and Moscow Law No. 33.
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
from net import fetch, FetchError

ID = 'RU_flnaloggovru1'
URL = 'https://www.nalog.gov.ru/rn77/service/calc_transport/'

META = {
    'id': ID,
    'country': 'RU',
    'tax': 'Russia Federal Tax Service (FNS) Transport Tax Calculator (Moscow)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'html-form',
    'case_kind': 'vehicle',
    'url': URL,
    'currency': 'RUB',
    'headings': {
        '5200': 'Транспортный налог (Москва)',
    },
    'families': [
        {
            'name': 'passenger_car_moscow',
            'income_key': 'engineKw',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'petrol',
                'value': 500000,
                'region': '77',
                'household': {'region': '77'},
            },
        },
    ],
    'range': [50, 220],
    'step': 1,
    'edges': [73, 91, 110, 128, 147, 165, 183],
    'law_urls': ['https://www.nalog.gov.ru/rn77/service/calc_transport/'],
    'law_keywords': ['Транспортный налог', 'Статья 361', 'Москва', 'Закон города Москвы от 09.07.2008 N 33'],
}

INPUTS = {
    'ctl00$ctl00$ctl00$ddlRegion': 'region ("77" -> 3288)',
    'ctl00$ctl00$ctl00$ddlYear': 'year (2025 -> 62568)',
    'ctl00$ctl00$ctl00$ddlTaxMonth': 'months held (12)',
    'ctl00$ctl00$ctl00$ddlTaxCategory': 'vehicleKind ("car" -> 52)',
    'ctl00$ctl00$ctl00$tbValue': 'horsepower (engineKw * 1.35962 or fiscalHp)',
}

_vs = None
_vsg = None


def _get_viewstate():
    global _vs, _vsg
    if _vs and _vsg:
        return _vs, _vsg
    p = os.path.join(RAW, ID, 'page.html')
    if os.path.exists(p):
        html = open(p, 'r', encoding='utf-8').read()
    else:
        st, b = fetch(URL)
        if st != 200:
            raise FetchError(f'initial GET HTTP {st}')
        html = b.decode('utf-8')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(html)
    m_vs = re.search(r'id="__VIEWSTATE"\s+value="([^"]+)"', html)
    m_vsg = re.search(r'id="__VIEWSTATEGENERATOR"\s+value="([^"]+)"', html)
    if not (m_vs and m_vsg):
        raise FetchError('ViewState fields not found')
    _vs = m_vs.group(1)
    _vsg = m_vsg.group(1)
    return _vs, _vsg


def snap(x):
    return int(round(x))


def run(case):
    kw = float(case.get('engineKw', 0))
    hp = float(case.get('fiscalHp', kw * 1.35962))
    if hp <= 0:
        return {'outputs': {'5200': 0.0}}
    hp_str = f'{round(hp, 2):g}'.replace('.', ',')

    vs, vsg = _get_viewstate()
    data = {
        '__VIEWSTATE': vs,
        '__VIEWSTATEGENERATOR': vsg,
        '__EVENTTARGET': '',
        '__EVENTARGUMENT': '',
        '__LASTFOCUS': '',
        'ctl00$ctl00$ctl00$ddlRegion': '3288',
        'ctl00$ctl00$ctl00$ddlYear': '62568',
        'ctl00$ctl00$ctl00$ddlTaxMonth': '12',
        'ctl00$ctl00$ctl00$ddlTaxCategory': '52',
        'ctl00$ctl00$ctl00$tbValue': hp_str,
        'ctl00$ctl00$ctl00$b_Go': 'Рассчитать',
    }

    def _call():
        st, b = fetch(URL, method='POST', data=data)
        if st != 200:
            raise FetchError(f'HTTP {st}')
        return b

    def _parse(body):
        html = body.decode('utf-8')
        m = re.search(r'Сумма налога составит.*?<strong[^>]*>([^<]+)</strong>', html, re.DOTALL)
        if not m:
            raise FetchError(f'tax amount not found in response for hp={hp_str}')
        raw_val = m.group(1).replace('&nbsp;', '').replace('\xa0', '').replace(' ', '').replace(',', '.').replace('₽', '').replace('&#8381;', '').strip()
        val = float(raw_val)
        return {'5200': val}

    return cached(ID, {'hp': hp_str, 'year': 2025, 'region': 77}, _call, _parse, ext='html')
