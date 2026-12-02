"""Canada: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api.
R3 (30 Nov 2026), like-for-like headings: Ontario Health Premium left out: the OECD books it in EECSSC (2100), the model as the 1100 head OntarioHealthPremium (the 2100 and 1100 gaps are the same 600-750 at every point), so 2100 and the OHP head are not compared (judge, withdrawn verdict).
Backup of the plain version: CA_oecd.py.bak_R3."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _oecd
from net import FetchError
ID = 'CA_oecd'
CC, ISO3, CUR, YEAR = 'CA', 'CAN', 'CAD', 2025
META, INPUTS, points, _run_all, snap = _oecd.make(CC, ISO3, CUR, YEAR)
PICK = {'1100:incomeTax': ('CGITFP',), '1100:localIncomeTax': ('SLT',)}   # compared heading -> OECD measures summed (national currency)
META['headings'] = {'1100:incomeTax': 'CGITFP (federal income tax net of credits) vs the model federal incomeTax head', '1100:localIncomeTax': 'SLT (Ontario income tax net of credits) vs the model localIncomeTax head'}
META['note'] = 'R3 30 Nov: Ontario Health Premium left out: the OECD books it in EECSSC (2100), the model as the 1100 head OntarioHealthPremium (the 2100 and 1100 gaps are the same 600-750 at every point), so 2100 and the OHP head are not compared (judge, withdrawn verdict).'
INPUTS = dict(INPUTS, **{' + '.join(v) + ' (R3)': k for k, v in PICK.items()})


def _measures(case):
    """the OECD measures of the standard household that is this case (same matching and gross check as _oecd.households)"""
    t = _oecd.table(_oecd.rows(CC, ISO3), YEAR)
    aw = t[('S_C0', 'AW100', '_Z', '_Z')]['GEBT']
    for (hh, ip, isp, civ), m in sorted(t.items()):
        if ip not in _oecd.SHARE or isp not in _oecd.SHARE or m.get('GEBT') is None: continue
        w1, w2 = round(aw * _oecd.SHARE[ip]), (round(aw * _oecd.SHARE[isp]) if hh.startswith('C') else 0)
        if abs(w1 + w2 - m['GEBT']) > 2: continue
        c = {'wages': w1, 'children': [] if hh.endswith('C0') else _oecd.KIDS}
        if hh.startswith('C'): c['married'] = True; c['spouse'] = {'wages': w2}
        if _oecd._k(c) == _oecd._k(case): return m
    raise FetchError('no OECD point for %s' % (_oecd._k(case),))


def run(case):
    r = _run_all(case)
    m = _measures(case)
    out = {k: round(sum(m[x] for x in ms), 2) for k, ms in PICK.items() if all(m.get(x) is not None for x in ms)}
    return {'outputs': out, 'raw_file': r['raw_file']}
