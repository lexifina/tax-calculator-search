"""Turkey (SGK): Prim Borçları Gecikme Cezası ve Gecikme Zammı Hesaplama (2026).

Live HTML POST form adapter (via net.fetch):
  POST https://uyg.sgk.gov.tr/geczam/amp/ (aid=HESAPACT, rokod=1 Resmi / 2 Özel).
Statutory basis:
  - 5510 sayılı Sosyal Sigortalar ve Genel Sağlık Sigortası Kanunu Art. 89:
    3% monthly gecikme cezası for first 3 months (CBK 8256, RG 12 Mar 2024) + monthly compound DİBS
    average interest rate (daily pro-rata in payment month).
"""
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'TR_sgkgecikmeza'
POST_URL = 'https://uyg.sgk.gov.tr/geczam/amp/'

META = {
    'id': ID,
    'country': 'TR',
    'tax': 'SGK Prim Gecikme Cezası ve Gecikme Zammı (5510 Art. 89)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'html-form',
    'case_kind': 'household',
    'points': True,
    'currency': 'TRY',
    'url': 'https://uyg.sgk.gov.tr/geczam/',
    'headings': {'6000': 'SGK gecikme cezası ve gecikme zammı (TRY)'},
    'families': [{'name': 'sgk_resmi'}, {'name': 'sgk_ozel'}],
    'edges': [],
    'law_urls': [
        'https://www.mevzuat.gov.tr/mevzuatmetin/1.5.5510.pdf',
    ],
    'law_keywords': ['5510', 'Madde 89', 'gecikme cezası', 'DİBS'],
}

INPUTS = {
    'rokod': '"1" (Resmi) or "2" (Özel)',
    'ay1': 'contribution month MM',
    'yil1': 'contribution year YYYY',
    'tx_sorgulamaTar': 'payment date DD.MM.YYYY',
    'tutar1': 'overdue premium principal (TRY)',
}


def points():
    cases = [
        ('resmi_202601_apr_10k', 'sgk_resmi', '1', '01', '2026', '01.04.2026', 10000),
        ('resmi_202601_may_10k', 'sgk_resmi', '1', '01', '2026', '01.05.2026', 10000),
        ('resmi_202601_jul_10k', 'sgk_resmi', '1', '01', '2026', '01.07.2026', 10000),
        ('resmi_202603_jul_25k', 'sgk_resmi', '1', '03', '2026', '01.07.2026', 25000),
        ('resmi_202602_sep_50k', 'sgk_resmi', '1', '02', '2026', '01.09.2026', 50000),
        ('ozel_202601_apr_10k', 'sgk_ozel', '2', '01', '2026', '01.04.2026', 10000),
        ('ozel_202601_may_10k', 'sgk_ozel', '2', '01', '2026', '01.05.2026', 10000),
        ('ozel_202601_jul_10k', 'sgk_ozel', '2', '01', '2026', '01.07.2026', 10000),
        ('ozel_202603_jul_25k', 'sgk_ozel', '2', '03', '2026', '01.07.2026', 25000),
        ('ozel_202602_sep_50k', 'sgk_ozel', '2', '02', '2026', '01.09.2026', 50000),
    ]
    pts = []
    for cid, fam, rokod, ay, yil, tar, tutar in cases:
        pts.append({
            'family': fam,
            'label': cid,
            'amount': tutar,
            'edges': [],
            'case': {
                'wages': tutar,
                'household': {},
                'extra': {
                    'rokod': rokod,
                    'ay1': ay,
                    'yil1': yil,
                    'tx_sorgulamaTar': tar,
                    'tutar1': str(tutar),
                },
            },
        })
    return pts


def run(case):
    ex = case.get('extra') or {}
    rokod = ex.get('rokod', '2')
    ay = ex.get('ay1', '01')
    yil = ex.get('yil1', '2026')
    tar = ex.get('tx_sorgulamaTar', '01.04.2026')
    tutar = str(ex.get('tutar1', case.get('wages', 10000)))
    key = {'rokod': rokod, 'ay1': ay, 'yil1': yil, 'tx_sorgulamaTar': tar, 'tutar1': tutar}

    def _fetch():
        data = urllib.parse.urlencode({
            'aid': 'HESAPACT',
            'tx_sorgulamaTar': tar,
            'ay1': ay,
            'yil1': yil,
            'tutar1': tutar,
            'geczam1': '',
            'rokod': rokod,
        }).encode('utf-8')
        hdrs = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Referer': 'https://uyg.sgk.gov.tr/geczam/',
        }
        st, body = fetch(POST_URL, method='POST', data=data, headers=hdrs)
        if st != 200:
            raise FetchError(f'HTTP {st} from {POST_URL}: {body[:200]}')
        return body

    def _parse(body):
        txt = body.decode('iso-8859-9', errors='replace')
        m = re.search(r'name="geczam1"[^>]*value="([^"]*)"', txt)
        if not m:
            m = re.search(r'value="([^"]*)"[^>]*name="geczam1"', txt)
        if not m or not m.group(1).strip():
            raise RuntimeError('Could not parse geczam1 from SGK response')
        raw_val = m.group(1).strip().replace('.', '').replace(',', '.')
        interest = round(float(raw_val), 2)
        return {'6000': interest, 'total': interest}

    return cached(ID, key, _fetch, _parse)
