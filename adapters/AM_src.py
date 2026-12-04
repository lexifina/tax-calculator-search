"""Armenia: State Revenue Committee (SRC) — Vehicle Import Customs & VAT Calculator (2026).

Official source: https://www.src.am/am/showVehiclesSearchPage
Live GET JSON API: https://www.src.am/am/showVehiclesSearchResult
  Query params:
    productionDate: DD-MM-YYYY (e.g. 01-01-2026)
    value: vehicle customs value in EUR
    selectedEngineType: 5 (Electric; volume omitted)
    isLegal: 0 (physical person) or 1 (legal entity)
    offRoad: 0
    ICEpower: 0
  Response JSON (values in EUR, converted to AMD via official EUR rate embedded in page.html):
    type: 1 = customs duty (globTax) + import VAT (nds) + environmental tax (envTaxPay);
          else = uniform customs rate (globTax) + envTaxPay
    globTax: customs duty / uniform tax (EUR)
    nds: import VAT (EUR, when type == 1)
    envTaxPay: environmental tax (EUR)
    sumPay: total payable (EUR)
"""
import os, sys, re, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AM_src'
PAGE_URL = 'https://www.src.am/am/showVehiclesSearchPage'
API_URL = 'https://www.src.am/am/showVehiclesSearchResult'


def _load_eur_rate():
    raw_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, 'page.html')
    try:
        s = open(raw_path, encoding='utf-8', errors='replace').read()
        m = re.search(r'currency\s*=\s*(\[.*?\]);', s)
        if m:
            for item in json.loads(m.group(1)):
                if item.get('code_en') == 'EUR' and item.get('rate'):
                    return float(item['rate'])
    except Exception:
        pass
    return 390.71


EUR_RATE = _load_eur_rate()
MIN_AMD = int(round(5000 * EUR_RATE))
MAX_AMD = int(round(80000 * EUR_RATE))
STEP_AMD = int(round(5000 * EUR_RATE))


def _fam(name, prod_year, is_legal):
    return {
        'name': name,
        'income_key': 'value',
        'case': {
            'kind': 'vehicle',
            'vehicleKind': 'car',
            'fuel': 'electric',
            'firstRegYear': prod_year,
            'engineCcm': 0,
            'engineKw': 150,
            'co2GKm': 0,
            'registeredThisYear': (prod_year == 2026),
            'isLegal': is_legal,
        },
    }


META = {
    'id': ID,
    'country': 'AM',
    'tax': 'import_vat_electric_vehicle',
    'tax_year': '2026',
    'model_year': 2026,
    'url': PAGE_URL,
    'kind': 'json-api',
    'case_kind': 'vehicle',
    'currency': 'AMD',
    'headings': {
        '5111': 'Import VAT on electric vehicle (nds), AMD',
        '5120': 'Import customs duty / uniform tax (globTax), AMD',
    },
    'range': [MIN_AMD, MAX_AMD],
    'step': STEP_AMD,
    'families': [
        _fam('ev_phys_2026', 2026, 0),
        _fam('ev_phys_2025', 2025, 0),
        _fam('ev_phys_2022', 2022, 0),
        _fam('ev_legal_2026', 2026, 1),
    ],
    'notes': f'Live SRC vehicle import calculator API (selectedEngineType=5 electric, EUR->AMD rate {EUR_RATE} from SRC page).',
}

INPUTS = {
    'productionDate': '01-01-<firstRegYear>',
    'value': 'round(value / EUR_RATE) in EUR',
    'selectedEngineType': '5 (Electric)',
    'isLegal': '0 (physical person) or 1 (legal entity)',
    'offRoad': '0',
    'ICEpower': '0',
}


def snap(x):
    return int(round(x))


def _fetch_api(prod_year, eur_val, is_legal):
    params = {
        'productionDate': f'01-01-{int(prod_year)}',
        'value': str(int(eur_val)),
        'selectedEngineType': '5',
        'isLegal': str(int(is_legal)),
        'offRoad': '0',
        'ICEpower': '0',
    }
    url = API_URL + '?' + urllib.parse.urlencode(params)
    status, body = fetch(url, headers={
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Referer': PAGE_URL,
    })
    if status != 200:
        raise FetchError(f'HTTP {status} from {url}')
    return body


def _parse_api(body):
    d = json.loads(body.decode('utf-8'))
    nds_eur = float(d.get('nds') or 0) if str(d.get('type')) == '1' else 0.0
    glob_eur = float(d.get('globTax') or 0)
    return {
        '5111': int(round(nds_eur * EUR_RATE)),
        '5120': int(round(glob_eur * EUR_RATE)),
    }


def run(case):
    amd_val = float(case.get('value', case.get('listPrice', 0)))
    eur_val = max(1, int(round(amd_val / EUR_RATE)))
    prod_year = int(case.get('firstRegYear', 2026))
    is_legal = int(case.get('isLegal', 0))

    key = {
        'prod_year': prod_year,
        'eur_val': eur_val,
        'is_legal': is_legal,
        'eur_rate': EUR_RATE,
    }
    return cached(
        ID,
        key,
        lambda: _fetch_api(prod_year, eur_val, is_legal),
        _parse_api,
        ext='json',
    )
