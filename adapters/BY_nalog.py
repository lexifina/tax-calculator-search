"""Belarus: MNS Personal Income Tax Calculator for Individual Entrepreneurs (Подоходный налог с ИП).
Portal: https://lkfl.portal.nalog.gov.by/ru/nalog-calc (Liferay portlet, button value=podohod). Kind js-app.
The calculator form carries no tax year (undated)."""
import atexit
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
import net
from net import FetchError

ID = 'BY_nalog'
URL = 'https://lkfl.portal.nalog.gov.by/ru/nalog-calc'

META = {
    'id': ID,
    'country': 'BY',
    'tax': 'Personal income tax for individual entrepreneurs (Подоходный налог с ИП)',
    'tax_year': 'undated',
    'url': URL,
    'kind': 'js-app',
    'model_year': 2025,
    'currency': 'BYN',
    'headings': {'1100': 'itogo (НАЛОГ К УПЛАТЕ)'},
    'families': [
        {'name': 'ie_single', 'income_key': 'selfEmployment', 'case': {'married': False, 'children': []}},
        {'name': 'ie_married_2ch', 'income_key': 'selfEmployment', 'case': {'married': True, 'children': [5, 8]}},
        {'name': 'ie_single_parent_1ch', 'income_key': 'selfEmployment', 'case': {'married': False, 'children': [7]}},
    ],
    'range': [3000, 650000],
    'step': 1,
    'edges': [12668, 500000],
}

INPUTS = {
    'period (#year = год)': 'annual (fixed 12 months)',
    'realgoods (выручка от реализации без НДС)': 'selfEmployment',
    'radioWork (#yesWork / #noWork)': 'wages > 0 (has main workplace)',
    'radioFamily (#yesFamily / #noFamily)': 'not married and len(children) > 0 (single parent)',
    'numberChildren (количество детей до 18 лет)': 'count of children < 18',
}


def snap(x):
    return int(round(float(x)))


_WORKER_CODE = r"""
import json, os, sys
sys.path.insert(0, sys.argv[1])
import net
from playwright.sync_api import sync_playwright

URL = 'https://lkfl.portal.nalog.gov.by/ru/nalog-calc'
ALLOWED_JS = (
    'everything.jsp',
    'valid.js',
    'calculPodohod.js',
    'jquery.inputmask.js',
    'jquery.validate.js',
    'new_script.js',
)
ASSET_CACHE = {}

def check_resp(url, st, body):
    if st in (401, 403, 429):
        net._log_refusal(url, f'HTTP {st}')
        raise RuntimeError(f'Refused: HTTP {st}')
    low = body[:8192].decode('utf-8', 'ignore').lower()
    if 'cf-turnstile' in low or 'verify you are human' in low:
        net._log_refusal(url, 'challenge page')
        raise RuntimeError('Refused: challenge page')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context()
    page = ctx.new_page()

    def handle_route(route):
        u = route.request.url
        if not u.startswith('https://lkfl.portal.nalog.gov.by/'):
            return route.abort()
        why = net.blocked(u)
        if why:
            return route.abort()
        rtype = route.request.resource_type
        if rtype in ('document', 'xhr', 'fetch'):
            import fcntl
            fd = net._wait_turn(net.host_of(u))
            try:
                resp = route.fetch()
                body = resp.body()
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
                os.close(fd)
            check_resp(u, resp.status, body)
            return route.fulfill(response=resp, body=body)
        if rtype == 'script' and any(k in u for k in ALLOWED_JS):
            if u not in ASSET_CACHE:
                st, body = net.fetch(u)
                check_resp(u, st, body)
                ASSET_CACHE[u] = (st, body)
            st, body = ASSET_CACHE[u]
            return route.fulfill(status=st, body=body, headers={'Content-Type': 'application/javascript; charset=utf-8'})
        if rtype == 'script':
            return route.fulfill(status=200, body=b'', headers={'Content-Type': 'application/javascript'})
        return route.fulfill(status=200, body=b'', headers={'Content-Type': 'text/plain'})

    page.route('**/*', handle_route)
    bootstrapped = False

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            form = json.loads(line)
            why = net.blocked(URL)
            if why:
                raise RuntimeError(f'Refused: {why}')
            if not bootstrapped:
                page.goto(URL, wait_until='domcontentloaded', timeout=30000)
                page.locator('button[value="podohod"]').click()
                page.locator('#realgoods').wait_for(state='attached', timeout=25000)
                page.wait_for_timeout(200)
                bootstrapped = True

            html_out = page.evaluate('''(f) => {
                $('#year').prop('selected', true);
                $('#period').trigger('change');
                if (f.has_main_work) {
                    $('#yesWork').prop('checked', true);
                    $('#noWork').prop('checked', false);
                } else {
                    $('#noWork').prop('checked', true);
                    $('#yesWork').prop('checked', false);
                }
                $('#noPrivel').prop('checked', true);
                $('#yesPrivel').prop('checked', false);
                if (f.single_parent) {
                    $('#yesFamily').prop('checked', true);
                    $('#noFamily').prop('checked', false);
                } else {
                    $('#noFamily').prop('checked', true);
                    $('#yesFamily').prop('checked', false);
                }
                $('#realgoods').val(String(f.realgoods));
                $('#realgoodsNoNDS').val('0');
                $('#numberChildren').val(f.children > 0 ? String(f.children) : '');
                $('#numberInvalid').val('0');
                $('#numberDepended').val('0');
                $('#insurance').val('0');
                $('#education').val('0');
                $('#building').val('0');
                $('#business').val('0');
                $('#realgoods').trigger('input').trigger('change');
                $(window).trigger('change');
                var unmasked = $('#itogo').inputmask ? $('#itogo').inputmask('unmaskedvalue') : $('#itogo').val();
                var rawVal = $('#itogo').val();
                document.querySelectorAll('#portlet_tax_calculator_TaxCalculatorPortlet_INSTANCE_r4xls33X3MR0 input').forEach(el => {
                    el.setAttribute('value', el.value || '');
                });
                var it = document.getElementById('itogo');
                if (it) {
                    it.setAttribute('data-unmasked', String(unmasked ?? rawVal ?? ''));
                }
                var sec = document.getElementById('portlet_tax_calculator_TaxCalculatorPortlet_INSTANCE_r4xls33X3MR0');
                return sec ? sec.outerHTML : document.body.innerHTML;
            }''', form)
            sys.stdout.write(json.dumps({'ok': True, 'html': html_out}) + '\n')
            sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(json.dumps({'ok': False, 'err': str(e)}) + '\n')
            sys.stdout.flush()
    browser.close()
"""

_PROC = None


def _close_worker():
    global _PROC
    if _PROC is not None:
        try:
            _PROC.stdin.close()
            _PROC.wait(timeout=5)
        except Exception:
            try:
                _PROC.terminate()
            except Exception:
                pass
        _PROC = None


atexit.register(_close_worker)


def _eval_in_worker(form):
    global _PROC
    if net.NONET:
        raise FetchError('no-net: cached responses only')
    calc_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _PROC is None or _PROC.poll() is not None:
        env = dict(os.environ)
        home = os.path.expanduser('~')
        env['LD_LIBRARY_PATH'] = f'{home}/pw/libs/usr/lib/x86_64-linux-gnu:{home}/pw/libs/lib/x86_64-linux-gnu'
        env['PLAYWRIGHT_BROWSERS_PATH'] = f'{home}/.cache/ms-playwright'
        _PROC = subprocess.Popen(
            [f'{home}/pw/venv/bin/python', '-c', _WORKER_CODE, calc_dir],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
    _PROC.stdin.write(json.dumps(form) + '\n')
    _PROC.stdin.flush()
    resp_line = _PROC.stdout.readline()
    if not resp_line:
        _close_worker()
        raise FetchError('Playwright worker exited unexpectedly')
    resp = json.loads(resp_line)
    if not resp.get('ok'):
        err = resp.get('err', 'Playwright error')
        if 'Refused' in err and hasattr(net, 'Refused'):
            raise net.Refused(err)
        raise FetchError(err)
    return resp['html'].encode('utf-8')


def run(case):
    revenue = max(0, snap(case.get('selfEmployment', 0)))
    has_main_work = float(case.get('wages', 0) or 0) > 0
    children_ages = case.get('children') or []
    minor_children = sum(1 for c in children_ages if int(c) < 18)
    married = bool(case.get('married', False))
    single_parent = (not married) and (minor_children > 0)
    form = {
        'period': 'year',
        'realgoods': revenue,
        'has_main_work': has_main_work,
        'single_parent': single_parent,
        'children': minor_children,
    }

    def get():
        return _eval_in_worker(form)

    def parse(raw):
        s = raw.decode('utf-8', 'ignore')
        m = re.search(r'id="itogo"[^>]*data-unmasked="([^"]*)"', s)
        val_s = m.group(1).strip() if m else ''
        if not val_s:
            m2 = re.search(r'id="itogo"[^>]*value="([^"]*)"', s)
            val_s = m2.group(1).strip() if m2 else ''
        cleaned = val_s.replace(' ', '').replace('\xa0', '').replace(',', '.')
        if not cleaned:
            raise FetchError(f'missing or empty #itogo in BY_nalog output: {val_s!r}')
        return {'1100': round(float(cleaned), 2)}

    return cached(ID, form, get, parse, ext='html')
