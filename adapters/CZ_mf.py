"""Czechia: Ministry of Finance (MF ČR) OSVČ Income Tax & Flat-Rate Regime Calculator 2025. Kind js-app.

Official calculator embedded on MF ČR 2025 flat-rate tax press page ("Jak se vám vyplatí paušální daň v roce 2025?"):
computes ordinary-regime OSVČ personal income tax (incl. taxpayer, spouse and child credits/bonus) and mandatory
self-employed health + social insurance contributions (2300), and compares total liability against the 2025 flat-rate regime.
"""
import atexit, json, os, re, sys

HOME = os.path.expanduser('~')
os.environ['LD_LIBRARY_PATH'] = (f'{HOME}/pw/libs/usr/lib/x86_64-linux-gnu:{HOME}/pw/libs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', f'{HOME}/.cache/ms-playwright')
PW_SITE = f'{HOME}/pw/venv/lib/python3.12/site-packages'
if PW_SITE not in sys.path:
    sys.path.insert(0, PW_SITE)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError, Refused

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CZ_mf'
URL = 'https://mf.gov.cz/cs/ministerstvo/media/tiskove-zpravy/2024/k-pausalni-dani-se-pro-rok-2025-muzete-prihlasit-i-58220'

META = {
    'id': ID,
    'country': 'CZ',
    'tax': 'Personal income tax & OSVČ social contributions (paušální daň comparison)',
    'name': 'Ministry of Finance (MF ČR) OSVČ Income Tax & Social Contributions Calculator 2025',
    'tax_year': 2025,
    'model_year': 2025,
    'url': URL,
    'kind': 'js-app',
    'currency': 'CZK',
    'headings': {
        '1100': 'dan_2_2023 (celkoveNaklady - zdravotniPojisteni - socialniPojisteni)',
        '2300': 'js-zdravotniPojisteni2023 + js-socialniPojisteni2023 (OSVČ health & social insurance)',
    },
    'families': [
        {'name': 'self_employed_single', 'income_key': 'selfEmployment', 'case': {'age': 40}},
        {'name': 'self_employed_married_1ch', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': True, 'children': [8]}},
    ],
    'range': [100000, 2000000],
    'step': 100000,
}

INPUTS = {
    'js-rocniPrijem2023': 'selfEmployment',
    'js-vydajovyPausalBtn2023': "'ne' (0 CZK extra expenses; model selfEmployment is net OSVČ profit)",
    'js-skutecneNaklady2023': "'0'",
    'pausalOdhad2023': "'60' (band reference)",
    'js-slevaNaPoplatnika2023': 'True (basic taxpayer credit)',
    'js-slevaNaManzelku2023': 'married and any(a < 3 for a in children) (ZDP § 35ba(1)(b))',
    'js-slevaNaDeti2023': 'len(children)',
}

_PW = _BROWSER = _PAGE = None


def _close_pw():
    global _PW, _BROWSER, _PAGE
    try:
        if _BROWSER:
            _BROWSER.close()
    except Exception:
        pass
    try:
        if _PW:
            _PW.stop()
    except Exception:
        pass
    _PW = _BROWSER = _PAGE = None


atexit.register(_close_pw)


def _get_page():
    global _PW, _BROWSER, _PAGE
    if _PAGE is None:
        from playwright.sync_api import sync_playwright
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.launch(headless=True)
        _PAGE = _BROWSER.new_page()
        _PAGE.route('**/*', lambda route: route.abort())
        _PAGE.on('dialog', lambda d: d.accept())
    return _PAGE


def snap(x):
    return float(max(0, min(2000000, int(round(float(x))))))


def run(case):
    inc = int(snap(case.get('selfEmployment', 0.0)))
    married = bool(case.get('married', False))
    children = case.get('children') or []
    n_children = min(9, len(children))
    spouse_care = married and any(a < 3 for a in children)
    req = {
        'rocniPrijem': str(inc),
        'vydajovyPausal': 'ne',
        'skutecneNaklady': '0',
        'pausalOdhad': '60',
        'slevaPoplatnik': True,
        'slevaManzelka': spouse_care,
        'pocetDeti': str(n_children),
        'sluzbyUcetniho': '0',
    }

    def get():
        st, raw = fetch(URL)
        if st != 200:
            raise FetchError('HTTP %s from %s' % (st, URL))
        html = raw.decode('utf-8', errors='replace')
        page = _get_page()
        page.set_content(html, wait_until='domcontentloaded')
        page.evaluate(
            """(r) => {
                const fire = (el) => el.dispatchEvent(new Event('change', {bubbles: true}));
                const vp = document.getElementById('js-vydajovyPausalBtn2023');
                vp.value = r.vydajovyPausal;
                fire(vp);
                const po = document.querySelector('input[name="pausalOdhad2023"][value="' + r.pausalOdhad + '"]');
                if (po) { po.checked = true; fire(po); }
                const sn = document.getElementById('js-skutecneNaklady2023');
                sn.value = r.skutecneNaklady;
                fire(sn);
                const rp = document.getElementById('js-rocniPrijem2023');
                rp.value = r.rocniPrijem;
                fire(rp);
                const zp = document.getElementById('js-zdravotniPojisteni2023');
                zp.value = '0';
                fire(zp);
                const sp = document.getElementById('js-socialniPojisteni2023');
                sp.value = '0';
                fire(sp);
                document.getElementById('js-slevaNaPoplatnika2023').checked = !!r.slevaPoplatnik;
                document.getElementById('js-slevaNaManzelku2023').checked = !!r.slevaManzelka;
                const dt = document.getElementById('js-slevaNaDeti2023');
                dt.value = r.pocetDeti;
                fire(dt);
                const su = document.getElementById('js-sluzbyUcetniho2023');
                su.value = r.sluzbyUcetniho;
                fire(su);
                document.getElementById('caclPDbutton').click();
            }""",
            req,
        )
        zdr_s = page.input_value('#js-zdravotniPojisteni2023').strip()
        soc_s = page.input_value('#js-socialniPojisteni2023').strip()
        final_text = page.inner_text('#js-final-text-span').strip()
        up_down_1 = page.inner_text('#js-final-upDown1-2023').strip()
        err_hidden = page.evaluate("() => document.getElementById('js-error-mess2023')?.classList.contains('u-js-hide')")
        m_price = re.search(r've výši\s+([\d\s\xa0.,]+)\s*Kč', final_text)
        m_diff = re.search(r'o\s+([\d\s\xa0.,]+)\s*Kč', up_down_1)
        if not m_price or not m_diff or err_hidden is False:
            raise FetchError('Unexpected CZ_mf calculator output: %r / %r (err_hidden=%r)' % (final_text, up_down_1, err_hidden))
        pausalni_dan = int(re.sub(r'\D', '', m_price.group(1))) * 12
        diff = int(re.sub(r'\D', '', m_diff.group(1)))
        celkove = (pausalni_dan + diff) if ('méně' in up_down_1) else (pausalni_dan - diff)
        zdr = int(zdr_s)
        soc = int(soc_s)
        odvody = zdr + soc
        dan = celkove - odvody
        out = {
            'url': URL,
            'inputs': req,
            'zdravotni_pojisteni': zdr,
            'socialni_pojisteni': soc,
            'final_text': final_text,
            'up_down_1': up_down_1,
            'pausalni_dan': pausalni_dan,
            'celkove_naklady': celkove,
            'dan_z_prijmu': dan,
            'odvody_osvc': odvody,
        }
        return json.dumps(out, ensure_ascii=False).encode('utf-8')

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        return {
            '1100': float(d['dan_z_prijmu']),
            '2300': float(d['odvody_osvc']),
        }

    return cached(ID, req, get, parse)
