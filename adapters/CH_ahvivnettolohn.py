"""Switzerland: AHV/IV/EO + ALV employee & employer social security contributions (2026).
Original URL:
  https://www.ahv-iv.ch/de/Sozialversicherungen/Alters-und-Hinterlassenenversicherung-AHV/Online-Rechner/Nettolohn-Bruttolohn-Rechner
Official alternative URLs:
  https://ahv-iv.ch/p/2.01.d (AHV/IV Merkblatt 2.01, Stand 1. Januar 2026: 5.3% employee + 5.3% employer AHV/IV/EO)
  https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/1982/2184_2184_2184/20260101/de/pdf-a/fedlex-data-admin-ch-eli-cc-1982-2184_2184_2184-20260101-de-pdf-a.pdf (AVIG SR 837.0, Art. 3, Stand 1.1.2026: 2.2% ALV shared 1.1% employee + 1.1% employer)
  https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/1983/38_38_38/20260101/de/pdf-a/fedlex-data-admin-ch-eli-cc-1983-38_38_38-20260101-de-pdf-a.pdf (UVV SR 832.202, Art. 22, Stand 1.1.2026: CHF 148,200 ceiling)
Fixed-point adapter (b01, 2026-11-30). Sources saved in raw/CH_ahvivnettolohn_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_ahvivnettolohn'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'AHV/IV/EO + ALV Social Security (Employee & Employer, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'formula',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://ahv-iv.ch/p/2.01.d',
    'headings': {
        '2100': 'AHV/IV/EO + ALV Employee Contributions',
        '2200': 'AHV/IV/EO + ALV Employer Contributions',
    },
    'families': [
        {
            'name': 'employee_and_employer_ssc',
            'income_key': 'wages',
            'case': {'age': 45, 'married': False, 'children': []},
        },
    ],
    'law_urls': [
        'https://ahv-iv.ch/p/2.01.d',
        'https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/1982/2184_2184_2184/20260101/de/pdf-a/fedlex-data-admin-ch-eli-cc-1982-2184_2184_2184-20260101-de-pdf-a.pdf',
        'https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/1983/38_38_38/20260101/de/pdf-a/fedlex-data-admin-ch-eli-cc-1983-38_38_38-20260101-de-pdf-a.pdf',
    ],
}
INPUTS = {'gross annual wages (CHF)': 'wages'}

ALV_CAP_2026 = 148_200.0


def ssc_2026(wages):
    w = float(wages)
    ahv = 0.053 * w
    alv = 0.011 * min(w, ALV_CAP_2026)
    tot = ahv + alv
    return {'2100': round(tot, 2), '2200': round(tot, 2)}


WAGES = [
    10_000, 20_000, 30_000, 40_000, 50_000, 60_000, 75_000,
    100_000, 120_000, 140_000, 148_200, 150_000, 175_000,
    200_000, 250_000, 300_000, 500_000,
]


def points():
    out = []
    for w in WAGES:
        out.append(F.pt(
            'employee_and_employer_ssc',
            {'age': 45, 'married': False, 'children': [], 'wages': w},
            w,
            ssc_2026(w),
            [148_200],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
