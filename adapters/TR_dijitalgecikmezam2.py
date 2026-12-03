"""Turkey (GİB / Dijital Vergi Dairesi): Gecikme Zammı ve Faizi Hesaplama (2026).

Live JSON API adapter (via net.fetch):
  POST https://dijital.gib.gov.tr/apigateway/verification/gecikmeZammiFaiziHesaplama/gecikme-zammi-faizi-hesapla
Statutory basis:
  - 6183 sayılı AATUHK Art. 51 (Gecikme Zammı; daily pro-rata for fractional months)
  - 213 sayılı VUK Art. 112 (Gecikme Faizi; full months only, fractional months excluded)
  - Cumhurbaşkanı Kararı No. 10556 (Resmî Gazete 13 Nov 2025): 3.7% per month from 13 Nov 2025 onward.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'TR_dijitalgecikmezam2'
API_URL = 'https://dijital.gib.gov.tr/apigateway/verification/gecikmeZammiFaiziHesaplama/gecikme-zammi-faizi-hesapla'

META = {
    'id': ID,
    'country': 'TR',
    'tax': 'Gecikme Zammı ve Faizi (AATUHK Art. 51 / VUK Art. 112)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'json-api',
    'case_kind': 'household',
    'points': True,
    'currency': 'TRY',
    'url': 'https://dijital.gib.gov.tr/hesaplamalar/GecikmeZamVeFaizHesaplama',
    'headings': {'6000': 'Gecikme zammı / gecikme faizi (TRY)'},
    'families': [{'name': 'gecikme_zammi'}, {'name': 'gecikme_faizi'}],
    'edges': [],
    'law_urls': [
        'https://www.mevzuat.gov.tr/mevzuatmetin/1.3.6183.pdf',
        'https://www.mevzuat.gov.tr/mevzuatmetin/1.4.213.pdf',
        'https://www.resmigazete.gov.tr/eskiler/2025/11/20251113.htm',
    ],
    'law_keywords': ['6183', 'Madde 51', 'VUK', 'Madde 112', '10556', '3,7'],
}

INPUTS = {
    'gecikmeTipi': '1 (Gecikme Zammı) or 2 (Gecikme Faizi)',
    'vadeTarihi': 'due date YYYYMMDD',
    'odemeTarihi': 'payment date YYYYMMDD',
    'odenecekMiktar': 'overdue tax principal (TRY)',
}


def points():
    cases = [
        ('gz_1m_10k', 'gecikme_zammi', 1, '20260131', '20260228', 10000),
        ('gz_2m_10k', 'gecikme_zammi', 1, '20260131', '20260331', 10000),
        ('gz_3m_10k', 'gecikme_zammi', 1, '20260131', '20260430', 10000),
        ('gz_6m_25k', 'gecikme_zammi', 1, '20260131', '20260731', 25000),
        ('gz_15d_50k', 'gecikme_zammi', 1, '20260131', '20260215', 50000),
        ('gz_4m_100k', 'gecikme_zammi', 1, '20260228', '20260630', 100000),
        ('gf_1m_10k', 'gecikme_faizi', 2, '20260131', '20260228', 10000),
        ('gf_2m_10k', 'gecikme_faizi', 2, '20260131', '20260331', 10000),
        ('gf_3m_10k', 'gecikme_faizi', 2, '20260131', '20260430', 10000),
        ('gf_6m_25k', 'gecikme_faizi', 2, '20260131', '20260731', 25000),
        ('gf_15d_50k', 'gecikme_faizi', 2, '20260131', '20260215', 50000),
        ('gf_4m_100k', 'gecikme_faizi', 2, '20260228', '20260630', 100000),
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
    tipi = ex.get('gecikmeTipi', 1)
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
            'Referer': 'https://dijital.gib.gov.tr/hesaplamalar/GecikmeZamVeFaizHesaplama',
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
