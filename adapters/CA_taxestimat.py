"""Canada (Alberta / City of Edmonton): 2026 Property Tax Estimator.
URL: https://taxestimator.edmonton.ca/
Live ASP.NET WebForms POST through net.py.
Heading 4100 (recurrent taxes on immovable property: municipal + provincial education).
Model gap: CA model does not currently compute municipal/provincial property tax.
"""
import html as _html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net

ID = 'CA_taxestimat'
URL = 'https://taxestimator.edmonton.ca/'

# Verified tab -> ASP.NET UserControl prefix mapping on taxestimator.edmonton.ca:
#   tabContentRes    -> Estimator  (hdnPropertyType='res')
#   tabContentMulti  -> Estimator2 (hdnPropertyType='multi')
#   tabContentNonRes -> Estimator1 (hdnPropertyType='nonres')
#   tabContentFarm   -> Estimator3 (hdnPropertyType='farm')
#   tabContentDer    -> Estimator4 (hdnPropertyType='der')
CLASSES = [
    ('res',    'Estimator',  'residential'),
    ('multi',  'Estimator2', 'other_residential'),
    ('nonres', 'Estimator1', 'non_residential'),
    ('farm',   'Estimator3', 'farmland'),
    ('der',    'Estimator4', 'derelict'),
]

_FORM_DEFAULTS = None


def snap(x):
    # Snap to multiples of $250,000 so live sweeps cover [250k, 2M] cleanly without excessive requests.
    v = int(round(float(x) / 250000.0)) * 250000
    return max(250000, v)


META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Edmonton 2026 Property Tax (Municipal + Provincial Education)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'household',
    'url': URL,
    'currency': 'CAD',
    'headings': {
        '4100': 'Total municipal and provincial education property tax (CAD)',
    },
    'range': (250000, 2000000),
    'step': 250000,
    'snap': snap,
    'families': [
        {
            'name': fam,
            'income_key': 'wages',
            'case': {
                'age': 40,
                'married': False,
                'children': [],
                'household': {'region': 'AB'},
                'extra': {'property_type': tab, 'prefix': prefix},
            },
        }
        for tab, prefix, fam in CLASSES
    ],
    'law_urls': [URL],
}

INPUTS = {
    'assessed value (CAD)': 'wages / extra.assessed_value',
    'property class': 'extra.property_type (res, multi, nonres, farm, der)',
    'province': 'household.region (AB)',
}


def _parse_form_inputs(page_html):
    fields = {}
    for m in re.finditer(r'<input\b[^>]*>', page_html, re.I):
        tag = m.group(0)
        tm = re.search(r'\btype="([^"]+)"', tag, re.I)
        typ = tm.group(1).lower() if tm else 'text'
        if typ == 'submit':
            continue
        nm = re.search(r'\bname="([^"]+)"', tag, re.I)
        if not nm:
            continue
        vm = re.search(r'\bvalue="([^"]*)"', tag, re.I)
        val = _html.unescape(vm.group(1)) if vm else ''
        fields[nm.group(1)] = val
    return fields


def _get_form_defaults():
    global _FORM_DEFAULTS
    if _FORM_DEFAULTS is None:
        code, raw = net.fetch(URL)
        if code != 200:
            raise RuntimeError(f'GET {URL} returned HTTP {code}')
        _FORM_DEFAULTS = _parse_form_inputs(raw.decode('utf-8', errors='replace'))
    return dict(_FORM_DEFAULTS)


def _extract_span(html_text, span_id):
    m = re.search(
        r'<span\b[^>]*\bid="' + re.escape(span_id) + r'"[^>]*>(.*?)</span>',
        html_text,
        re.I | re.S,
    )
    if not m:
        return None
    return _html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()


def _parse_money(text):
    if text is None:
        return None
    cleaned = text.replace('$', '').replace(',', '').strip()
    if not cleaned:
        return None
    return round(float(cleaned), 2)


def run(case):
    extra = case.get('extra') or {}
    val = snap(extra.get('assessed_value', case.get('wages', 0)))
    tab = extra.get('property_type', 'res')
    prefix = extra.get('prefix', 'Estimator')
    key = {'property_type': tab, 'prefix': prefix, 'assessed_value': val}

    def get():
        fields = _get_form_defaults()
        fields['hdnPropertyType'] = tab
        fields[f'{prefix}$hdnAppMode'] = 'c'
        fields[f'{prefix}$txtPropertyValue'] = str(val)
        fields[f'{prefix}$txtMunicipalTaxRate'] = '0.0'
        fields[f'{prefix}$txtProvincialTaxRate'] = '0.0'
        fields[f'{prefix}$btnEstimateTax'] = 'Estimate Tax'

        # taxestimator.edmonton.ca sits behind a 2-node IIS load balancer without a shared
        # ViewState machineKey; stateless POSTs that hit the other node return HTTP 302 to
        # default_error.aspx, while the next round-robin attempt hits the originating node (200).
        code, raw = None, b''
        for _ in range(4):
            code, raw = net.fetch(URL, method='POST', data=fields)
            if code == 200:
                break
            if code != 302:
                raise RuntimeError(f'POST {URL} returned unexpected HTTP {code}')
        if code != 200:
            raise RuntimeError(f'POST {URL} returned HTTP {code} after 4 attempts')

        html_text = raw.decode('utf-8', errors='replace')
        err = _extract_span(html_text, f'{prefix}_lblErr_ProperyValue')
        if err:
            raise ValueError(f'Edmonton estimator error ({tab}, {val}): {err}')
        yr = _extract_span(html_text, f'{prefix}_lblTaxTotalYear')
        muni = _extract_span(html_text, f'{prefix}_lblMunicipalTaxTotal')
        prov = _extract_span(html_text, f'{prefix}_lblProvincialTaxTotal')
        tot = _extract_span(html_text, f'{prefix}_lblTaxTotal')
        monthly = _extract_span(html_text, f'{prefix}_lblTaxMonthlyTotal')
        if not yr or '2026' not in yr:
            raise ValueError(f'Expected 2026 tax year, got {yr!r}')
        if _parse_money(tot) is None:
            raise ValueError(f'Missing {prefix}_lblTaxTotal in response (got {tot!r})')

        payload = {
            'property_type': tab,
            'prefix': prefix,
            'assessed_value': val,
            'tax_year_label': yr,
            'municipal_tax': muni,
            'provincial_tax': prov,
            'total_tax': tot,
            'monthly_tax': monthly,
        }
        return json.dumps(payload, sort_keys=True).encode('utf-8')

    def parse(b):
        data = json.loads(b.decode('utf-8'))
        yr = data.get('tax_year_label') or ''
        if '2026' not in yr:
            raise ValueError(f'Expected 2026 tax year, got {yr!r}')
        total = _parse_money(data.get('total_tax'))
        if total is None:
            raise ValueError('Missing total_tax in cached response')
        return {'4100': total}

    return cached(ID, key, get, parse)
