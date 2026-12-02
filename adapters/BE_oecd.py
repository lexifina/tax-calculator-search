"""Belgium: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api.
R2 repair (30 Nov 2026): like-for-like scope. 1100 compares the federal income tax only (CGITFP vs model head incomeTax). The regional and communal surcharges (SLT) are left out: the OECD uses its average communal rate, the model the City of Brussels rate (CIR 92 arts. 465-466; judge, lead pattern); the model takes the OECD rate only as a command-line flag (--oecd / --commune-bp), which the global line does not carry. 2100 matched already."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _oecd
from net import FetchError
ID = 'BE_oecd'
CC, ISO3, CUR, YEAR = 'BE', 'BEL', 'EUR', 2025
META, INPUTS, _points, _run, snap = _oecd.make(CC, ISO3, CUR, YEAR)
HH = {}   # household inputs that put the model on the OECD's stated convention (empty: none needed)
OUT = {'1100:incomeTax': ['CGITFP'], '2100': ['EECSSC']}   # heading key -> OECD measures summed (CGITFP central income tax after credits, SLT state/local, EECSSC employee SSC)
META['headings'] = {'1100:incomeTax': 'CGITFP (federal income tax after credits) = model head incomeTax', '2100': 'EECSSC (employee compulsory social security contributions)'}
META['notes'] = 'SLT (regional + communal surcharges) not compared: OECD average communal rate vs the model City of Brussels rate.'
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
