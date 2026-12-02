"""Slovakia: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _oecd
ID = 'SK_oecd'
META, INPUTS, _points, run, snap = _oecd.make('SK', 'SVK', 'EUR', 2025)


def points():
    pts = _points()
    for p in pts:
        c = p['case']
        # OECD SVK C_C2 sets INCOME_SPOUSE=NOEARN_UNEMP (registered jobseeker qualifying for § 11(3)-(4) spouse NCZD)
        if c.get('married') and (c.get('spouse') or {}).get('wages', 0) == 0:
            c['household'] = {'skSpouseEligible': True}
    return pts
