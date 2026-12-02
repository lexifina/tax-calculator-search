"""Paraguay: DNIT / Servicio Nacional de Catastro 2026 Impuesto Inmobiliario y sus adicionales.

Kind: spreadsheet (fixed points extracted from official DNIT 2026 liquidation workbook
raw/PY_inmobiliario/encarnacion.xlsx, Departamento Capital / Distrito La Encarnacion).
Governing 2026 valuation notice: Ley N° 7424/2025 & Decreto N° 5181/2025 (DNIT portal) /
Decreto N° 3165/2025 (Catastro portal); statutory rates under Ley N° 125/91 (1% general
real estate tax, 0.2%–0.5% additional tax on urban vacant lots / baldios, Art. 60 & Art. 68).

case_kind: household (OECD 4100).
"""
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fixed import pt, number, runner, raw_dir

ID = 'PY_inmobiliario'
RAW_NAME = 'encarnacion.xlsx'
URL = 'https://www.dnit.gov.py/web/portal-institucional/liquidaci%C3%B3n-de-impuestos-inmobiliarios'

META = {
    'id': ID,
    'country': 'PY',
    'tax': 'Impuesto Inmobiliario y sus adicionales (DNIT / Catastro, Asuncion La Encarnacion 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'spreadsheet',
    'points': True,
    'case_kind': 'household',
    'currency': 'PYG',
    'headings': {
        '4100': 'Impuesto inmobiliario y adicional baldio (IMPUESTO_TOTAL), PYG',
    },
    'families': [
        {'name': 'built'},
        {'name': 'baldio_0_2'},
        {'name': 'baldio_0_3'},
        {'name': 'baldio_0_4'},
        {'name': 'baldio_0_5'},
    ],
    'law_urls': [
        'https://www.dnit.gov.py/web/portal-institucional/liquidaci%C3%B3n-de-impuestos-inmobiliarios',
        'https://www.catastro.gov.py/liquidacion_impuestos',
    ],
    'law_keywords': [
        'Impuesto Inmobiliario',
        'Ley 7424/2025',
        'Decreto 5181/2025',
        'Ley 125/91',
        'baldio',
    ],
}

# Representative rows from raw/PY_inmobiliario/encarnacion.xlsx (low, median, high VALOR_OFICIAL per category):
# (row_num, family, ctacte, baldio_rate)
SAMPLE_ROWS = {
    18575: ('built', '100519-02/00-008', 0.0),
    21888: ('built', '100653-02/00-000', 0.0),
    4303:  ('built', '100223-01/00-000', 0.0),
    3:     ('baldio_0_2', '100001-01/00-000', 0.002),
    20575: ('baldio_0_2', '100581-34/00-000', 0.002),
    21526: ('baldio_0_2', '100633-38/00-000', 0.002),
    17629: ('baldio_0_3', '100508-06/02-005', 0.003),
    22652: ('baldio_0_3', '102411-15/00-000', 0.003),
    22640: ('baldio_0_3', '100713-01/00-000', 0.003),
    14293: ('baldio_0_4', '100451-13/20-002', 0.004),
    21782: ('baldio_0_4', '100647-12/00-000', 0.004),
    7542:  ('baldio_0_4', '100372-01/00-000', 0.004),
    53:    ('baldio_0_5', '100010-25/00-000', 0.005),
    14136: ('baldio_0_5', '100449-30/20-001', 0.005),
    7579:  ('baldio_0_5', '100379-01/00-000', 0.005),
}


def _load_rows():
    xlsx_path = os.path.join(raw_dir(ID), RAW_NAME)
    with zipfile.ZipFile(xlsx_path) as z:
        ss = []
        for name in z.namelist():
            if 'sharedStrings' in name:
                root = ET.fromstring(z.read(name))
                for si in root:
                    ss.append(''.join(t.text or '' for t in si.iter() if t.tag.endswith('}t')))
        root = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        out = {}
        for row in root.iter():
            if not row.tag.endswith('}row'):
                continue
            rnum = int(row.attrib.get('r', 0))
            if rnum not in SAMPLE_ROWS:
                continue
            vals = {}
            for c in row:
                if not c.tag.endswith('}c'):
                    continue
                col = re.sub(r'\d+', '', c.attrib['r'])
                t = c.attrib.get('t')
                v_el = next((ch for ch in c if ch.tag.endswith('}v')), None)
                val = v_el.text if v_el is not None else ''
                if t == 's' and val != '':
                    val = ss[int(val)]
                elif t == 'inlineStr':
                    val = ''.join(ch.text or '' for ch in c.iter() if ch.tag.endswith('}t'))
                vals[col] = val
            out[rnum] = vals
    return out


def points():
    rows = _load_rows()
    pts = []
    for rnum, (fam, ctacte, b_rate) in SAMPLE_ROWS.items():
        vals = rows[rnum]
        vo = round(float(vals['S']), 2)
        vt = round(float(vals['N']), 2)
        ve = round(float(vals.get('R') or 0), 2)
        tot = round(float(vals['V']), 2)
        case = {
            'wages': 0,
            'age': 45,
            'married': False,
            'children': [],
            'region': 'Asuncion',
            'ext': {
                'property': {
                    'cadastralValue': vo,
                    'use': 'vacant' if ve == 0 else 'residential',
                    'zone': 'urban',
                },
            },
        }
        pts.append(pt(
            fam, case, vo, {'4100': tot},
            note=f'row={rnum} ctacte={ctacte} vo={vo:.0f} imp_tot={tot:.0f}',
        ))
    return number(pts)


run = runner(ID, points, raw_name=RAW_NAME)
