"""Germany: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api.
R4 (30 Nov 2026), like-for-like 1100 heading: use CGITLETC (central government income tax less tax credits) instead of CGITFP so child/family credits (Kindergeld/Kinderfreibetrag where booked by OECD) match DeGlobal 1100.
Backup of the plain version: DE_oecd.py.bak_rp1."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _oecd
from net import FetchError
ID = 'DE_oecd'
CC, ISO3, CUR, YEAR = 'DE', 'DEU', 'EUR', 2025
META, INPUTS, points, _run_all, snap = _oecd.make(CC, ISO3, CUR, YEAR)
PICK = {'1100': ('CGITLETC',), '2100': ('EECSSC',)}
META['headings'] = {
    '1100': 'CGITLETC (central income tax less tax credits) vs model 1100',
    '2100': 'EECSSC (employee SSC) vs model 2100',
}
META['note'] = 'R4 30 Nov: 1100 uses CGITLETC instead of CGITFP for like-for-like comparison with DeGlobal net 1100.'
INPUTS = dict(INPUTS, **{' + '.join(v) + ' (R4)': k for k, v in PICK.items()})


def _measures(case):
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
