"""Spain -- AEAT Servicio Web de Calculo de Retenciones IRPF 2026 (PRET-R200/mc). Kind html-form."""
import os, sys, urllib.parse, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from adapters._base import cached

ID = 'ES_aeat'
URL = 'https://www2.agenciatributaria.gob.es/wlpl/PRET-R200/mc'

META = {
    'id': ID,
    'country': 'ES',
    'tax': 'IRPF withholding on employment and pension income (AEAT Retenciones 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'currency': 'EUR',
    'headings': {'1100': 'ImpAnualRetencionesIngresosCuenta'},
    'families': [
        {'name': 'employee', 'income_key': 'wages', 'case': {'age': 40, 'household': {'withholdingPeriod': 'year'}}},
        {'name': 'pension', 'income_key': 'pension', 'case': {'age': 67, 'household': {'withholdingPeriod': 'year'}}},
    ],
    'range': [5000, 300000],
    'step': 10,
    'edges': [],
    'law_urls': [
        'https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764',
        'https://www.boe.es/buscar/act.php?id=BOE-A-2007-6820',
    ],
    'law_keywords': ['retenciones', 'rendimientos del trabajo', 'minimo personal y familiar', 'escala'],
}

INPUTS = {
    'RetribAnuales': 'wages (family employee) | pension (family pension), annual gross EUR',
    'Nacimiento': '2026 - age',
    'SituacionLaboral': 'TrabajadorActivo Contrato=1 (employee) | Pensionista (pension)',
    'SituacionFamiliar': 'Situacion1 (unmarried with minor child) | Situacion2 (married) | Situacion3 (other)',
    'Descendiente': 'children under 25 (Nacimiento = 2026 - child_age; ComputadoEntero when unmarried)',
    'Cotizaciones': 'round(min(wages, 61214.40) * 0.0650, 2) for employee (2026 max base 5,101.20/mo * 12, rate 6.50%); 0 for pension',
    'MovilidadGeografica, Discapacidad': 'not mapped (omitted / zero)',
}


def snap(x):
    return max(10, int(round(x / 10.0)) * 10)


def _build_xml(gross, birth_year, sit_key, lab_key, children, married, cotizaciones=0.0):
    if sit_key == '1':
        sit_xml = '<Situacion1/>'
    elif sit_key == '2':
        sit_xml = '<Situacion2><NifConyuge>12345679S</NifConyuge></Situacion2>'
    else:
        sit_xml = '<Situacion3/>'

    if lab_key == 'pension':
        lab_xml = '<Pensionista/>'
    else:
        lab_xml = '<TrabajadorActivo><Contrato>1</Contrato></TrabajadorActivo>'

    desc_parts = []
    for ch_age in children:
        ch_birth = max(1906, min(2026, 2026 - ch_age))
        entero = '<ComputadoEntero/>' if not married else ''
        desc_parts.append(f'<Descendiente><Nacimiento>{ch_birth}</Nacimiento>{entero}</Descendiente>')
    desc_xml = ''.join(desc_parts)

    cot_xml = f'<Cotizaciones>{cotizaciones:.2f}</Cotizaciones>' if cotizaciones > 0 else ''
    return (
        '<?xml version="1.0" encoding="ISO-8859-1"?>'
        '<AEATRetencionesEntrada2026 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<IdDoc><CodModelo>RET</CodModelo><Ejercicio>2026</Ejercicio></IdDoc>'
        '<Retenedor><Nif>A28015865</Nif><ApellidosNombre>EMPRESA</ApellidosNombre>'
        '<Retenido><Nif>12345678Z</Nif><ApellidosNombre>PERCEPTOR</ApellidosNombre>'
        f'<Nacimiento>{birth_year}</Nacimiento>'
        f'<SituacionFamiliar>{sit_xml}</SituacionFamiliar>'
        f'<SituacionLaboral>{lab_xml}</SituacionLaboral>'
        f'{desc_xml}'
        f'<RetribAnuales>{gross:.2f}</RetribAnuales>'
        f'{cot_xml}'
        '</Retenido></Retenedor></AEATRetencionesEntrada2026>'
    )


def run(case):
    is_pension = bool(case.get('pension')) and not case.get('wages')
    gross = round(float(case.get('pension', 0) if is_pension else case.get('wages', 0)), 2)
    if gross <= 0:
        return {'outputs': {'1100': 0.0}, 'raw_file': None}

    age = int(case.get('age') or (67 if is_pension else 40))
    birth_year = max(1906, min(2026, 2026 - age))
    married = bool(case.get('married', False))
    children = [int(a) for a in (case.get('children') or []) if int(a) < 25][:16]

    if not married and any(a < 18 for a in children):
        sit_key = '1'
    elif married:
        sit_key = '2'
    else:
        sit_key = '3'

    lab_key = 'pension' if is_pension else 'active_1'
    cotizaciones = 0.0 if is_pension else round(min(gross, 61214.40) * 0.0650, 2)
    key = {
        'year': 2026,
        'per': 1,
        'gross': gross,
        'birth': birth_year,
        'sit': sit_key,
        'lab': lab_key,
        'children': children,
        'married': married,
    }
    if cotizaciones > 0:
        key['cotizaciones'] = cotizaciones

    def get():
        xml_in = _build_xml(gross, birth_year, sit_key, lab_key, children, married, cotizaciones)
        body = 'EJER=2026&PER=1&F01=' + urllib.parse.quote(xml_in, safe='')
        st, raw = net.fetch(
            URL,
            method='POST',
            data=body.encode('ascii'),
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
        )
        if st != 200 or b'AEATRetencionesError' in raw or b'ImpAnualRetencionesIngresosCuenta' not in raw:
            raise RuntimeError(f'AEAT HTTP {st}: {raw[:300]!r}')
        return raw

    def parse(b):
        root = ET.fromstring(b.decode('iso-8859-1'))
        el = root.find('.//ImpAnualRetencionesIngresosCuenta')
        if el is None or el.text is None:
            raise RuntimeError('Missing ImpAnualRetencionesIngresosCuenta in AEAT response')
        return {'1100': float(el.text.strip())}

    return cached(ID, key, get, parse)
