"""Israel: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _oecd
ID = 'IL_oecd'
META, INPUTS, _points, run, snap = _oecd.make('IL', 'ISR', 'ILS', 2025)


def points():
    pts = _points()
    for p in pts:
        # OECD Taxing Wages assumes 2 children aged 6-11 (ITO s.40(b)(1a) grants extra credit points for age 4)
        if 'children' in p['case']:
            p['case']['children'] = [7, 9]
    return pts
