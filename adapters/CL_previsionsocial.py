"""Chile: Subsecretaria de Prevision Social honorarios social contribution simulator (2025). Kind html-form."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CL_previsionsocial'
ACTION_URL = 'https://www.previsionsocial.gob.cl/simulador/func/func.php'

META = {
    'id': ID,
    'country': 'CL',
    'tax': 'social_contributions_self_employed_honorarios',
    'tax_year': '2025',
    'model_year': 2025,
    'url': 'https://www.previsionsocial.gob.cl/simulador/',
    'kind': 'html-form',
    'currency': 'CLP',
    'headings': {'2300': 'Total Descuentos Previsionales'},
    'families': [{'name': 'honorarios', 'income_key': 'selfEmployment', 'case': {'age': 40}}],
    'range': [1000000, 60000000],
    'step': 1,
    'edges': [2645000],
}

INPUTS = {
    'bruto': 'selfEmployment (annual gross boletas de honorarios in CLP)',
}

def snap(x):
    return max(1, int(round(x)))

def run(case):
    amt = max(1, int(round(float(case.get('selfEmployment', 0.0)))))
    form = {'bruto': str(amt)}

    def get():
        st, b = fetch(ACTION_URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        s = re.sub(r'<!--.*?-->', '', b.decode('utf-8', 'ignore'), flags=re.S)
        if 'no supera 5 ingresos minimos' in s or 'no te obliga a cotizar' in s:
            return {'2300': 0.0}
        hit = re.search(
            r'<h5>\s*Total Descuentos Previsionales\s*</h5>.*?<p\s+class="pesos-cobertura">\s*<b>\s*\$\s*([0-9.]+)\s*</b>',
            s, re.S
        )
        if not hit:
            raise FetchError('missing Total Descuentos Previsionales in response')
        val = float(hit.group(1).replace('.', ''))
        return {'2300': val}

    return cached(ID, {'form': form}, get, parse, ext='html')
