"""Spain: Import@ss domestic worker social security contributions calculator (Seguridad Social). Kind json-api."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'ES_portal04sj9cpyk'
META = {
    'id': ID,
    'country': 'ES',
    'tax': 'Cotizaciones a la Seguridad Social en el Empleo de Hogar',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://portal.seg-social.gob.es/wps/portal/importass/importass/tramites/calculadorahogar/inicio/!ut/p/z0/04_Sj9CPykssy0xPLMnMz0vMAfIjo8zivQx8jTwcTYwC3L1cTQ0CXRydXQLMQtxDjc30C7IdFQF9Azzr/',
    'kind': 'json-api',
    'currency': 'EUR',
    'headings': {
        '2100': 'totalTrabajador (cuota obrera de la Seguridad Social)',
        '2200': 'empleadorCuotaTotal (cuota patronal total de la Seguridad Social)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35, 'adult': {'esEmpleadoHogar': True}}},
    ],
    'range': [12000, 72000],
    'step': 600,
    'edges': [],
}

INPUTS = {
    'txtSalario': 'wages',
}

def snap(x):
    return int(round(x / 120.0)) * 120

def run(case):
    wages = snap(case.get('wages', 0))
    monthly_wage = round(wages / 12.0, 2)
    key = {'year': 2026, 'wages': wages}

    base_url = META['url']
    endpoint = urllib.parse.urljoin(
        base_url,
        'p0/IZ7_2G1CH001OGTHD0QD98A2JG3081=CZ6_J0M2HA42PGJE50QDACDP6TGU36=NEaccionCalcular!CALCULAR==/'
    )
    params = {
        'tipoContrato': 'I',
        'optSujetoAlta': '2',
        'optTipoJornada': '2',
        'txtSalario': str(int(monthly_wage) if monthly_wage == int(monthly_wage) else monthly_wage),
        'optPagasExtra': 'N',
        'optCuidadoFam': '2',
    }
    url = endpoint + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(url, headers={'User-Agent': 'Mozilla/5.0'})
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:200] if b else ''))
        return b

    def parse(b):
        d = json.loads(b)
        worker_str = d.get('totalTrabajador', '0').replace('.', '').replace(',', '.')
        employer_str = d.get('empleadorCuotaTotal', '0').replace('.', '').replace(',', '.')
        worker_monthly = float(worker_str)
        employer_monthly = float(employer_str)
        return {
            '2100': round(worker_monthly * 12.0, 2),
            '2200': round(employer_monthly * 12.0, 2),
        }

    return cached(ID, key, get, parse)
