"""Turkey (GİB / Dijital Vergi Dairesi): Yİ-ÜFE Gecikme Zammı ve Faizi Hesaplama (2026).

Live JSON API adapter (via net.fetch):
  POST https://dijital.gib.gov.tr/apigateway/verification/gecikmeZammiFaiziHesaplama/gecikme-zammi-faizi-hesapla
Statutory basis:
  - 6183 sayılı AATUHK Art. 48/A (Yİ-ÜFE monthly change rate calculation).
  - gecikmeTipi='6' (Gecikme Zammı Yİ-ÜFE), gecikmeTipi='7' (Gecikme Faizi Yİ-ÜFE).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'TR_dijitalgecikmezam'
API_URL = 'https://dijital.gib.gov.tr/apigateway/verification/gecikmeZammiFaiziHesaplama/gecikme-zammi-faizi-hesapla'

META = {
    'id': ID,
    'country': 'TR',
    'tax': 'Yİ-ÜFE Gecikme Zammı ve Faizi (AATUHK Art. 48/A)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'json-api',
    'case_kind': 'household',
    'points': True,
    'currency': 'TRY',
    'url': 'https://dijital.gib.gov.tr/hesaplamalar/GecikmeZamVeFaizYiufeHesaplama',
    'headings': {'6000': 'Yİ-ÜFE gecikme zammı / faizi (TRY)'},
    'families': [{'name': 'yiufe_gecikme_zammi'}, {'name': 'yiufe_gecikme_faizi'}],
    'edges': [],
    'law_urls': [
        'https://www.mevzuat.gov.tr/mevzuatmetin/1.3.6183.pdf',
    ],
    'law_keywords': ['6183', '48/A', 'Yİ-ÜFE'],
}

INPUTS = {
    'gecikmeTipi': '"6" (Gecikme Zammı Yİ-ÜFE) or "7" (Gecikme Faizi Yİ-ÜFE)',
    'vadeTarihi': 'due date YYYYMMDD',
    'odemeTarihi': 'payment date YYYYMMDD',
    'odenecekMiktar': 'overdue tax principal (TRY)',
}


def points():
    cases = [
        ('ygz_1m_10k', 'yiufe_gecikme_zammi', '6', '20260131', '20260228', 10000),
        ('ygz_2m_10k', 'yiufe_gecikme_zammi', '6', '20260131', '20260331', 10000),
        ('ygz_3m_10k', 'yiufe_gecikme_zammi', '6', '20260131', '20260430', 10000),
        ('ygz_6m_25k', 'yiufe_gecikme_zammi', '6', '20260131', '20260731', 25000),
        ('ygz_4m_100k', 'yiufe_gecikme_zammi', '6', '20260228', '20260630', 100000),
        ('ygf_1m_10k', 'yiufe_gecikme_faizi', '7', '20260131', '20260228', 10000),
        ('ygf_2m_10k', 'yiufe_gecikme_faizi', '7', '20260131', '20260331', 10000),
        ('ygf_3m_10k', 'yiufe_gecikme_faizi', '7', '20260131', '20260430', 10000),
        ('ygf_6m_25k', 'yiufe_gecikme_faizi', '7', '20260131', '20260731', 25000),
        ('ygf_4m_100k', 'yiufe_gecikme_faizi', '7', '20260228', '20260630', 100000),
    ]
    pts = []
    for cid, fam, tipi, vade, odeme, amt in cases:
        pts.append({
            'family': fam,
            'label': cid,
            'amount': amt,
            'edges': [],
            'case': {
                'wages': amt,
                'household': {},
                'extra': {
                    'gecikmeTipi': tipi,
                    'vadeTarihi': vade,
                    'odemeTarihi': odeme,
                    'odenecekMiktar': str(amt),
                },
            },
        })
    return pts


def run(case):
    ex = case.get('extra') or {}
    tipi = str(ex.get('gecikmeTipi', '6'))
    vade = ex.get('vadeTarihi', '20260131')
    odeme = ex.get('odemeTarihi', '20260228')
    amt = str(ex.get('odenecekMiktar', case.get('wages', 10000)))
    key = {'gecikmeTipi': tipi, 'vadeTarihi': vade, 'odemeTarihi': odeme, 'odenecekMiktar': amt}

    def _fetch():
        payload = json.dumps({
            'data': {
                'data': [{
                    'gecikmeTipi': tipi,
                    'vadeTarihi': vade,
                    'odemeTarihi': odeme,
                    'odenecekMiktar': amt,
                }]
            }
        }).encode('utf-8')
        hdrs = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Origin': 'https://dijital.gib.gov.tr',
            'Referer': 'https://dijital.gib.gov.tr/hesaplamalar/GecikmeZamVeFaizYiufeHesaplama',
        }
        st, body = fetch(API_URL, method='POST', data=payload, headers=hdrs)
        if st != 200:
            raise FetchError(f'HTTP {st} from {API_URL}: {body[:200]}')
        return body

    def _parse(body):
        obj = json.loads(body.decode('utf-8'))
        rows = obj.get('hesaplamaList') or []
        val = None
        if rows and isinstance(rows, list) and isinstance(rows[0], dict):
            val = rows[0].get('hesaplananFaizTutari')
        if val is None and isinstance(obj.get('toplam'), dict):
            val = obj['toplam'].get('toplamZam')
        if val is None:
            raise RuntimeError(f'Missing hesaplananFaizTutari in GİB response: {str(obj)[:200]}')
        val_f = float(str(val).replace(',', '.').strip())
        return {'6000': val_f}

    return cached(ID, key, _fetch, _parse)
