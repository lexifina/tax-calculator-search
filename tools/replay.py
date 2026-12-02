#!/usr/bin/env python3
"""replay.py <adapter-id> [...] | --all [--kept]   -- re-run recorded test cases through an adapter with NO network.

For every case in data/diffs/<id>.jsonl (or data/diffs_kept with --kept) the adapter is run on the cached calculator response
under raw/<id>/ (unpack raw_cache/*.tar.gz into the repository root first) and its figures are compared with the calculator
figures recorded in the sweep. Nothing is fetched: a case whose response is not cached is counted as 'not cached'.
This reproduces the calculator side of a sweep; the model side needs the Lean model builds (see REPRODUCE.md).
Linux or macOS (the network module uses file locks). Adapters of kind js-app also need playwright."""
import json, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import CALC, load_adapter
import net


def same(a, b):
    if set(a) != set(b): return False
    for k in a:
        x, y = a[k], b[k]
        if isinstance(x, (int, float)) and isinstance(y, (int, float)):
            if abs(x - y) > 0.005: return False
        elif x != y: return False
    return True


def replay(aid, folder):
    p = '%s/data/%s/%s.jsonl' % (CALC, folder, aid)
    rows = [json.loads(l) for l in open(p, encoding='utf-8', errors='replace')][1:]
    try: ad = load_adapter(aid)
    except BaseException as e: return {'adapter': aid, 'error': 'adapter did not load: %s' % str(e)[:120]}
    n = {'adapter': aid, 'cases': 0, 'same': 0, 'different': 0, 'not_cached': 0, 'error': 0}
    net.NONET = True
    for r in rows:
        if r.get('calc') is None or r.get('raw_file') == 'extra_points': continue
        n['cases'] += 1
        try:
            out = ad.run(r['case'])['outputs']
            n['same' if same(out, r['calc']) else 'different'] += 1
        except net.FetchError as e:
            n['not_cached' if 'no-net' in str(e) else 'error'] += 1
        except Exception:
            n['error'] += 1
    return n


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    folder = 'diffs_kept' if '--kept' in a else 'diffs'
    ids = [x for x in a if not x.startswith('--')]
    if '--all' in a: ids = sorted(f[:-6] for f in os.listdir('%s/data/%s' % (CALC, folder)) if f.endswith('.jsonl'))
    bad = 0
    for i in ids:
        r = replay(i, folder); print(json.dumps(r)); bad += 1 if (r.get('different') or r.get('error')) else 0
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
