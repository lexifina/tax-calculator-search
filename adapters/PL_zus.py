"""Poland: ZUS entrepreneur health insurance contribution calculator (kalkulator składki zdrowotnej). Kind html-form."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'PL_zus'
PORTLET = 'zushealthcontributionportlet_WAR_zuspolishdealcalculatorportlet_INSTANCE_tSTTibsbcBtK'
ACTION_URL = ('https://www.zus.pl/firmy/przedsiebiorco-przeczytaj-wazne/kalkulator-skladki-zdrowotnej'
              '?p_p_id=%s&p_p_lifecycle=0&p_p_state=exclusive&p_p_mode=view&_%s_action=save' % (PORTLET, PORTLET))
META = {
    'id': ID, 'country': 'PL', 'tax': 'health_insurance_contribution_self_employed', 'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://www.zus.pl/firmy/przedsiebiorco-przeczytaj-wazne/kalkulator-skladki-zdrowotnej',
    'kind': 'html-form', 'currency': 'PLN',
    'headings': {'2100': 'Składka na ubezpieczenie zdrowotne - suma (monthly * 12)'},
    'families': [{'name': 'self_employed_scale', 'income_key': 'selfEmployment', 'case': {'age': 40, 'adult': {'plZus': 'none'}}}],
    'range': [12000, 600000], 'step': 12, 'edges': [57672],
    'law_urls': [], 'law_keywords': ['składka zdrowotna', 'zasady ogólne', 'skala podatkowa'],
}
INPUTS = {
    'formScaleIncome': 'selfEmployment / 12 (monthly income, PLN)',
    'periodYear': '2026 (fixed)', 'periodMonth': '3 (April, within 2026 contribution year)',
    'formScale': 'true (tax scale / zasady ogólne)',
}


def snap(x):
    return int(round(x / 12.0)) * 12


def run(case):
    m = round(float(case.get('selfEmployment', 0.0)) / 12.0, 2)
    form = {
        'periodMonth': '3', 'periodYear': META['tax_year'], 'startMonth': '0', 'startYear': '2022',
        'formScale': 'true', '_formScale': 'on', '_formScaleFirstMonth': 'on',
        'formScaleIncome': ('%.2f' % m).replace('.', ','),
    }
    def get():
        st, b = fetch(ACTION_URL, 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b
    def parse(b):
        s = b.decode('utf-8', 'ignore')
        hit = re.search(r'Składka na ubezpieczenie zdrowotne - suma</td>\s*<td[^>]*>(?:<b>)?\s*([0-9][0-9\s\xa0]*,[0-9]{2})\s*zł', s)
        if not hit:
            raise FetchError('missing result sum in ZUS portlet response')
        val = float(re.sub(r'[\s\xa0]+', '', hit.group(1)).replace(',', '.'))
        return {'2100': round(val * 12.0, 2)}
    return cached(ID, {'form': form}, get, parse, ext='html')
