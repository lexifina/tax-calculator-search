"""Netherlands: OECD Taxing Wages (tax year 2025), the government's own figures at the OECD standard household points, via _oecd.py. Kind json-api.
R1 30 Nov: the OECD's NL figures assume each earner pays an occupational pension contribution of 6.19 % of (wage - 17,794 EUR),
deducted from taxable wages under the omkeerregeling (Wet LB 1964 art. 11(1)(c), (j)); the points now give the model the same
deduction as household pensionContributions (sum over the earners), so both 1100 and 2100 are compared like for like."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _oecd
ID = 'NL_oecd'
META, INPUTS, _points, run, snap = _oecd.make('NL', 'NLD', 'EUR', 2025)
PC_RATE, PC_FRANCHISE = 0.0619, 17794.0   # OECD Taxing Wages NL country note assumption (NTCP pension contribution)
INPUTS = dict(INPUTS, **{'OECD NTCP occupational pension (6.19 % x (wage - 17,794))': 'household.pensionContributions (sum over earners)'})


def _pc(w):
    w = float(w or 0)
    return max(0.0, PC_RATE * (w - PC_FRANCHISE)) if w > 0 else 0.0


def points():
    out = []
    for p in _points():
        c = dict(p['case']); hh = dict(c.get('household') or {})
        hh['pensionContributions'] = round(_pc(c.get('wages', 0)) + _pc((c.get('spouse') or {}).get('wages', 0)), 2)
        c['household'] = hh
        out.append(dict(p, case=c))
    return out
