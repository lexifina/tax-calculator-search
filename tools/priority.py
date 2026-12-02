#!/usr/bin/env python3
"""Pareto order for the calculator search (owner, 29 Nov 2026: "pareto coverage, speed, and minimal cost").

value = economy (GDP, USD bn, approximate 2025) x reach of the tax (income tax / pay / social contributions 3,
        VAT / property / vehicle / stamp 1.5, other 1) x ease (json-api 1, html-form 0.9, js-app 0.75; pdf and
        spreadsheet examples 0, they need no adapter)
Writes PRIORITY.tsv (todo calculators, best first, with the cumulative share of all value; last column case_kind = household | company | transfer | supply | vehicle, calc4) and
COVERAGE.json (share of total value already covered by ready adapters). Run after build_registry.py.
"""
import csv, json, os, re, sys

C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root
GDP = {'US': 29000, 'CN': 18700, 'DE': 4700, 'JP': 4100, 'IN': 4100, 'GB': 3600, 'UK': 3600, 'FR': 3200, 'IT': 2400,
       'CA': 2200, 'BR': 2200, 'RU': 2100, 'KR': 1800, 'AU': 1800, 'MX': 1800, 'ES': 1800, 'ID': 1400, 'TR': 1300,
       'NL': 1200, 'SA': 1100, 'CH': 950, 'PL': 900, 'TW': 800, 'BE': 680, 'SE': 610, 'AR': 600, 'IE': 560, 'TH': 550,
       'SG': 550, 'IL': 540, 'AE': 540, 'AT': 530, 'NO': 500, 'VN': 480, 'PH': 470, 'BD': 450, 'MY': 440, 'CO': 420,
       'DK': 410, 'HK': 410, 'ZA': 410, 'IR': 400, 'EG': 380, 'PK': 380, 'RO': 380, 'CZ': 350, 'CL': 340, 'PT': 300,
       'FI': 300, 'PE': 290, 'KZ': 290, 'IQ': 270, 'NZ': 260, 'DZ': 260, 'GR': 250, 'NG': 250, 'QA': 230, 'HU': 230,
       'UA': 190, 'KW': 160, 'MA': 150, 'ET': 150, 'SK': 140, 'EC': 125, 'DO': 125, 'PR': 120, 'KE': 120, 'UZ': 115,
       'OM': 110, 'GT': 110, 'AO': 110, 'BG': 110, 'VE': 100, 'LU': 95, 'CR': 95, 'HR': 95, 'LK': 95, 'RS': 90,
       'PA': 90, 'CI': 90, 'LT': 85, 'TZ': 80, 'UY': 80, 'GH': 80, 'AZ': 75, 'BY': 75, 'SI': 70, 'CD': 70, 'MM': 65,
       'JO': 55, 'TN': 55, 'UG': 55, 'CM': 50, 'BO': 50, 'KH': 47, 'BH': 47, 'LV': 45, 'EE': 45, 'NP': 45, 'PY': 45,
       'ZW': 35, 'CY': 35, 'IS': 33, 'SV': 35, 'HN': 35, 'TT': 28, 'GE': 33, 'BA': 28, 'SN': 32, 'ZM': 28, 'AM': 25,
       'MO': 50, 'MT': 25, 'BW': 21, 'MU': 15, 'NA': 13, 'AL': 25, 'MK': 16, 'MN': 21, 'JM': 20, 'MZ': 22, 'MG': 17,
       'BN': 16, 'RW': 15, 'MD': 18, 'XK': 11, 'ME': 8, 'GM': 2.5, 'DM': 0.7}
REACH = [(r'corporat|enterprise income|company tax|companies|business income|business tax|profits? tax|cit|small.{0,12}profit', 1.0),   # 30 Nov 21:40: company taxes first (their labels contain 'income'; a small-enterprise relief table had all of China's income-tax value)
         (r'income|pit|paye|payroll|salary|wage|net.?pay|brutto|social|contribution|pension|insurance|ssc|nis', 3.0),
         (r'vat|gst|sales|property|vehicle|stamp|duty|land|transfer', 1.5)]
EASE = {'json-api': 1.0, 'html-form': 0.9, 'js-app': 0.75, 'table': 0.7, 'pdf-example': 0.6, 'spreadsheet': 0.6, 'form': 0.9, 'json': 1.0, 'js': 0.75, 'pdf': 0.6}  # 29 Nov 21:10: the crawl's short kind names  # 29 Nov 18:30: examples and tables become fixed-point adapters


def country(cc):
    cc = (cc or '').upper()
    return cc.split('-')[1] if '-' in cc and cc.split('-')[1] in GDP else cc[:2]


LEVEL = [(r'city|county|municipal|municipality|town|borough|local', 0.02), (r'(^|[^a-z])state([^a-z]|$)|province|provincial|canton|land |region', 0.1),
         (r'publication|instructions|form ?\d|worked example|guide', 0.2)]
SEEN = {}


def base(r):
    g = GDP.get(country(r['country']), 10)
    t = ((r.get('tax') or '') + ' ' + r.get('id', '')).lower()
    reach = next((w for p, w in REACH if re.search(p, t)), 1.0)
    level = next((w for p, w in LEVEL if re.search(p, t)), 1.0)
    if country(r['country']) == 'US' and level == 1.0 and not re.search(r'irs|federal|ssa|social security', t):
        level = 0.1  # a US calculator that is not federal is a state's
    return g * reach * level, next((p for p, w in REACH if re.search(p, t)), 'other')


def value(r):
    b, cls = base(r)
    ease = EASE.get(r.get('kind', ''), 0.0)
    k = SEEN.get(id(r), 1)  # 1 for the first calculator of its country and tax class, 2 for the second, ...
    return b / k, b / k * ease


def rank_within(rows):
    groups = {}
    for r in sorted(rows, key=lambda r: (r.get('adapter_status') != 'ready', -base(r)[0])):
        key = (country(r['country']), base(r)[1]); groups[key] = groups.get(key, 0) + 1; SEEN[id(r)] = groups[key]


def main():
    rows = list(csv.DictReader(open(os.path.join(C, 'registry.tsv'), encoding='utf-8', errors='replace'), delimiter='\t'))
    # 29 Nov 20:50: count each calculator once. Rows with no URL are duplicates of a listed calculator and can never be
    # adapted; several rows with the same URL are one calculator (keep the one furthest along: ready > todo > the rest).
    order = {'ready': 0, 'todo': 1}
    best = {}
    for r in rows:
        u = re.sub(r'^https?://(www\.)?', '', (r.get('url') or '').strip().lower()).rstrip('/')
        if not u:
            continue
        if u not in best or order.get(r.get('adapter_status'), 2) < order.get(best[u].get('adapter_status'), 2):
            best[u] = r
    rows = list(best.values())
    # 29 Nov: rows triaged as not a calculator (convert/NOT_CALCULATORS.tsv: landing pages, FAQs, dead links,
    # duplicates of ready rows, non-tax tools) are left out of the value total; convert/triage.py writes the list.
    nc_path = os.path.join(C, 'registry', 'status_reasons.tsv')   # column triage_category marks the rows triaged as not a calculator
    NOTCALC = {l.split('	')[0] for l in open(nc_path, encoding='utf-8', errors='replace') if len(l.rstrip('\n').split('	')) > 4 and l.rstrip('\n').split('	')[4]} - {'id'} if os.path.exists(nc_path) else set()
    # 29 Nov 23:05: a row found to be the same tool as another (alt/ALT.tsv route duplicate-of-<id>) is one
    # calculator, even when both are ready; count it once.
    alt_path = os.path.join(C, 'registry', 'secondary_sources.tsv')
    if os.path.exists(alt_path):
        NOTCALC |= {l.split('	')[0] for l in open(alt_path, encoding='utf-8', errors='replace') if len(l.split('	')) > 1 and l.split('	')[1].startswith('duplicate-of-')}
    DUP_ALT = {l.split('	')[0] for l in open(alt_path, encoding='utf-8', errors='replace') if len(l.split('	')) > 1 and l.split('	')[1].startswith('duplicate-of-')} if os.path.exists(alt_path) else set()
    excluded = [r for r in rows if r['id'] in NOTCALC and r.get('adapter_status') != 'ready']
    rows = [r for r in rows if not (r['id'] in NOTCALC and (r.get('adapter_status') != 'ready' or r['id'] in DUP_ALT))]
    rank_within(rows)
    global NOTED
    NOTED = {l.split('	')[0] for l in open(os.path.join(C, 'registry', 'status_reasons.tsv'), encoding='utf-8', errors='replace')} if os.path.exists(os.path.join(C, 'registry', 'status_reasons.tsv')) else set()
    total = sum(value(r)[0] for r in rows if r.get('kind') in EASE) or 1
    ready = sum(value(r)[0] for r in rows if r.get('adapter_status') == 'ready')
    todo = [r for r in rows if r.get('kind') in EASE and (r.get('adapter_status') == 'todo' or (r.get('adapter_status') == 'manual' and r.get('kind') in ('pdf-example', 'spreadsheet', 'table', 'pdf') and r['id'] not in NOTED))]
    sys.path.insert(0, C); from common import model_kind
    todo.sort(key=lambda r: -value(r)[1])
    cum = ready
    with open(os.path.join(C, 'PRIORITY.tsv.tmp'), 'w', encoding='utf-8') as f:
        f.write('rank\tid\tcountry\ttax\tkind\tvalue\tcum_share_if_done\tcase_kind\n')
        for i, r in enumerate(todo, 1):
            cum += value(r)[0]
            f.write('%d\t%s\t%s\t%s\t%s\t%.0f\t%.3f\t%s\n' % (i, r['id'], r['country'], (r['tax'] or '')[:40], r['kind'], value(r)[1], cum / total, model_kind(r['tax'], r['id'])))
    os.replace(os.path.join(C, 'PRIORITY.tsv.tmp'), os.path.join(C, 'PRIORITY.tsv'))
    # how many of the top todo rows reach 80 % of all value
    need80 = None; cum = ready
    for i, r in enumerate(todo, 1):
        cum += value(r)[0]
        if need80 is None and cum / total >= 0.8:
            need80 = i
    from collections import Counter
    sys.path.insert(0, C); from common import model_kind
    bykind = Counter(model_kind(r['tax'], r['id']) for r in todo)
    cov = {'covered_share': round(ready / total, 3), 'ready': sum(1 for r in rows if r.get('adapter_status') == 'ready'),
           'todo_adaptable': len(todo), 'todo_by_case_kind': dict(bykind), 'ready_by_case_kind': dict(Counter(model_kind(r['tax'], r['id']) for r in rows if r.get('adapter_status') == 'ready')), 'adapters_to_80pct': need80, 'not_calculators_excluded': len(excluded), 'method': 'value = GDP x reach of the tax x level (state 0.1, city 0.02) x ease, halved for each further calculator of the same country and tax; share of all adaptable calculators value; rows in convert/NOT_CALCULATORS.tsv are not calculators and are left out (29 Nov)'}
    json.dump(cov, open(os.path.join(C, 'COVERAGE.json'), 'w'), indent=1)
    print(json.dumps(cov))
    # 30 Nov 10:35: every ranking run also measures coverage by WORKING adapters (working_share.py adds it to COVERAGE.json)
    import subprocess; subprocess.run([sys.executable, os.path.join(C, 'working_share.py')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    if '--top' in sys.argv:
        for r in todo[:int(sys.argv[sys.argv.index('--top') + 1])]:
            print(r['id'], r['country'], (r['tax'] or '')[:30], r['kind'], '%.0f' % value(r)[1])


if __name__ == '__main__':
    main()
