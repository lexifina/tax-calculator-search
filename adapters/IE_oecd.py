"""Ireland: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api.
R2 repair (30 Nov 2026): like-for-like scope. Only 1100 is compared. 2100 is left out: for 2025 the OECD applies a flat 4.1 % PRSI, while the model applies SW(MP)A 2024 s. 3 (4.1 % to 30 Sep, 4.2 % from 1 Oct 2025) by statute; the flat reading exists only as the model command-line flag --prsi41 / --oecd (judge, lead pattern: intended convention)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _oecd
from net import FetchError
ID = 'IE_oecd'
CC, ISO3, CUR, YEAR = 'IE', 'IRL', 'EUR', 2025
META, INPUTS, _points, _run, snap = _oecd.make(CC, ISO3, CUR, YEAR)
HH = {}   # household inputs that put the model on the OECD's stated convention (empty: none needed)
OUT = {'1100': ['CGITFP', 'SLT']}   # heading key -> OECD measures summed (CGITFP central income tax after credits, SLT state/local, EECSSC employee SSC)
META['headings'] = {'1100': 'CGITFP + SLT (income tax + USC after credits)'}
META['notes'] = '2100 not compared: OECD flat 4.1 % PRSI convention vs the statutory 1 Oct 2025 increase in the model.'
INPUTS.update({})


def _m(case):
    """the OECD measures of the standard household that matches the case (same key as _oecd.run)"""
    t = _oecd.table(_oecd.rows(CC, ISO3), YEAR); aw = t[('S_C0', 'AW100', '_Z', '_Z')]['GEBT']
    for (hh, ip, isp, civ), m in sorted(t.items()):
        if ip not in _oecd.SHARE or isp not in _oecd.SHARE or m.get('GEBT') is None: continue
        c = {'wages': round(aw * _oecd.SHARE[ip]), 'married': hh.startswith('C'),
             'spouse': {'wages': round(aw * _oecd.SHARE[isp]) if hh.startswith('C') else 0},
             'children': [] if hh.endswith('C0') else _oecd.KIDS}
        if _oecd._k(c) == _oecd._k(case): return m
    raise FetchError('no OECD point for %s' % (_oecd._k(case),))


def points():
    return [dict(p, case=dict(p['case'], household=dict(HH))) if HH else p for p in _points()]


def run(case):
    m = _m(case); o = {}
    for k, ms in OUT.items():
        v = [m.get(x) for x in ms]
        if any(x is None for x in v): raise FetchError('OECD measure missing: %s' % ms)
        o[k] = round(sum(v), 2)
    return {'outputs': o, 'raw_file': _oecd._path(CC, ISO3)}
