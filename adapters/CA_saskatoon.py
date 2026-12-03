"""Canada (Saskatchewan / City of Saskatoon): 2026 Property Tax Rates (City + Library + Education).

Official source: https://www.saskatoon.ca/services-residents/myproperty/property-tax/tax-rates-mill-rates
Held copy: raw/CA_saskatoon/source.txt.
Parses the 2026 POV percentages (Residential 80%, Commercial/Industrial 85%) and the 2026 Tax Rates
table (City, Library, Education) directly from the held official page.
Heading 4100 (recurrent taxes on immovable property; model gap).
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CA_saskatoon'
URL = 'https://www.saskatoon.ca/services-residents/myproperty/property-tax/tax-rates-mill-rates'
RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, 'source.txt')

ASSESSED_VALUES = [100000, 200000, 300000, 400000, 500000, 750000, 1000000, 1500000, 2000000]
CLASSES = [
    ('residential', 'Residential Class'),
    ('commercial', 'Commercial and Industrial Class'),
]

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Saskatoon 2026 Property Tax (City + Library + Education)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'household',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {
        '4100': 'Total Saskatoon 2026 municipal, library, and provincial education property tax (CAD)',
    },
    'families': [
        {
            'name': cls,
            'income_key': 'wages',
            'case': {'age': 40, 'region': 'SK-Saskatoon', 'provinceDec31': 'SK', 'propertyClass': cls},
        }
        for cls, _ in CLASSES
    ],
    'range': [100000, 2000000],
    'step': 100000,
    'edges': [],
    'law_urls': [URL],
}

INPUTS = {
    'assessed value': 'propertyAssessedValue / wages (CAD)',
    'property class': 'propertyClass (residential | commercial)',
    'municipality': 'region = SK-Saskatoon, provinceDec31 = SK',
}


def _parse_source():
    html = open(RAW, encoding='utf-8', errors='replace').read()
    m_res_pov = re.search(r'Residential taxable assessments is(?:&nbsp;|\s)*<strong>(\d+)%</strong>', html)
    m_com_pov = re.search(r'Commercial/Industrial taxable assessments are(?:&nbsp;|\s)*<strong>(\d+)%</strong>', html)
    if not (m_res_pov and m_com_pov):
        raise RuntimeError('Could not parse 2026 POV percentages from raw/CA_saskatoon/source.txt')
    povs = {
        'residential': int(m_res_pov.group(1)) / 100.0,
        'commercial': int(m_com_pov.group(1)) / 100.0,
    }
    rates = {}
    for cls, row_label in CLASSES:
        m = re.search(
            r'<td>' + re.escape(row_label) + r'</td><td>([0-9.]+)</td><td>([0-9.]+)</td><td>([0-9.]+)</td>',
            html,
        )
        if not m:
            raise RuntimeError(f'Could not parse 2026 tax rates for {row_label}')
        city, lib, edu = float(m.group(1)), float(m.group(2)), float(m.group(3))
        rates[cls] = (city, lib, edu, round(city + lib + edu, 7))
    return povs, rates


def points():
    povs, rates = _parse_source()
    pts = []
    for cls, _ in CLASSES:
        pov = povs[cls]
        city, lib, edu, total_rate = rates[cls]
        for val in ASSESSED_VALUES:
            taxable = val * pov
            tax = round(taxable * total_rate, 2)
            case = {
                'wages': val,
                'age': 40,
                'region': 'SK-Saskatoon',
                'provinceDec31': 'SK',
                'propertyAssessedValue': val,
                'propertyClass': cls,
            }
            pts.append(F.pt(
                cls, case, val, {'4100': tax},
                note=f'{cls}: POV {pov*100:.0f}% * {total_rate:.7f} (city {city} + lib {lib} + edu {edu})',
            ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')


def snap(x):
    return int(round(x))
