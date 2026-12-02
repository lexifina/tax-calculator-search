"""Canada (Saskatchewan / City of Regina): 2026 Property Tax Estimator.
URL: https://propertysearch.regina.ca/Home/TaxEstimator
API: POST https://propertysearch.regina.ca/Home/CalculateAssessment
Heading 4100 (recurrent taxes on immovable property: municipal + library + education).
"""
import json, math, os, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net

ID = 'CA_regina'
URL = 'https://propertysearch.regina.ca/Home/TaxEstimator'
API_URL = 'https://propertysearch.regina.ca/Home/CalculateAssessment'

CLASSES = [
    ('RESI', 'RESIDENTIAL', 'residential'),
    ('COND', 'CONDOMINIUM', 'condominium'),
    ('MRES', 'MULTI-RESIDENTIAL', 'multi_residential'),
    ('COMM', 'COMMERCIAL', 'commercial'),
    ('OAGR', 'OTHER AGRICULTURAL', 'other_agricultural'),
]


def snap(x):
    return max(0, int(round(float(x))))


META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Regina 2026 Property Tax (Municipal + Library + Education)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'household',
    'url': URL,
    'currency': 'CAD',
    'headings': {
        '4100': 'Total municipal, library, and education property tax (CAD)',
    },
    'range': (100000, 2000000),
    'step': 100000,
    'snap': snap,
    'families': [
        {
            'name': fam,
            'income_key': 'wages',
            'case': {
                'age': 40,
                'married': False,
                'children': [],
                'household': {'region': 'SK'},
                'extra': {'mcl_code': code, 'mcl_desc': desc},
            },
        }
        for code, desc, fam in CLASSES
    ],
}

INPUTS = {
    'assessed value (CAD)': 'wages / extra.assessed_value',
    'property class': 'extra.mcl_code',
    'province': 'household.region (SK)',
}


def _round_to_hundred(val):
    return (int(val // 100) * 100) if val > 100 else val


def run(case):
    val = snap(case.get('extra', {}).get('assessed_value', case.get('wages', 0)))
    extra = case.get('extra') or {}
    mcl_code = extra.get('mcl_code', 'RESI')
    mcl_desc = extra.get('mcl_desc', 'RESIDENTIAL')
    key = {'mcl_code': mcl_code, 'mcl_desc': mcl_desc, 'amount': val}

    def get():
        body = urllib.parse.urlencode({
            'mcl_code': mcl_code,
            'mcl_desc': mcl_desc,
            'amount': str(val),
        }).encode('utf-8')
        _, raw = net.fetch(
            API_URL,
            method='POST',
            data=body,
            headers={
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'X-Requested-With': 'XMLHttpRequest',
                'Referer': URL,
            },
        )
        return raw

    def parse(b):
        data = json.loads(b.decode('utf-8'))
        pct = float(data['percentOf']['percent_of'])
        # Match JS: (assessment * (percent_of / 100)).toFixed(0)
        taxable = _round_to_hundred(int(round(val * (pct / 100.0))))
        vals = data['taxRate']['Value']
        school_rate = float(vals[0]['tax_rate'])
        muni_rate = float(vals[1]['tax_rate'])
        lib_rate = float(vals[2]['tax_rate'])
        muni = math.floor(muni_rate * taxable * 100.0) / 100.0
        library = math.floor(lib_rate * taxable * 100.0) / 100.0
        if data.get('notAvailable'):
            total = math.floor((muni + library) * 100.0) / 100.0
        else:
            education = math.floor(school_rate * taxable * 100.0) / 100.0
            total = math.floor((muni + library + education) * 100.0) / 100.0
        return {'4100': round(total, 2)}

    return cached(ID, key, get, parse)
