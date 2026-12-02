"""Helper for FIXED-POINT adapters (29 Nov 2026).

A fixed-point adapter turns an official static source (rate table, schedule, withholding table, worked example) into
the published figures at chosen points. No network at sweep time: the source was downloaded once to raw/<id>/.
  points()        -> the comparable points: [{family, case, amount, edges, outputs{oecd code: figure}}]; each case carries
                     'pt' (its index), which model.py ignores and run() uses to return that point's published figures.
  extra_points()  -> points that need inputs model.py cannot express yet (META['extra_inputs']); the case holds the
                     inputs under 'extra'. Not swept: kept so the figures are ready when the model gains the input.
"""
import os


def raw_dir(aid):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', aid)


def pt(family, case, amount, outputs, edges=(), note=''):
    p = {'family': family, 'case': dict(case), 'amount': amount, 'edges': sorted(edges), 'outputs': {k: round(v, 2) for k, v in outputs.items()}}
    if note: p['note'] = note
    return p


def number(pts):
    for i, p in enumerate(pts): p['case']['pt'] = i
    return pts


def runner(aid, points_fn, raw_name='source.txt'):
    cache = {}

    def run(case):
        if 'pts' not in cache: cache['pts'] = points_fn()
        i = case.get('pt')
        if not isinstance(i, int) or not 0 <= i < len(cache['pts']):
            raise KeyError('case is not one of the published points (no pt index)')
        return {'outputs': dict(cache['pts'][i]['outputs']), 'raw_file': os.path.join(raw_dir(aid), raw_name)}
    return run


def brackets(x, table):
    """table: [(upper, rate)], last upper None; returns the tax on x"""
    tax, lo = 0.0, 0.0
    for up, rate in table:
        top = x if up is None else min(x, up)
        if top > lo: tax += (top - lo) * rate
        if up is None or x <= up: break
        lo = up
    return tax
