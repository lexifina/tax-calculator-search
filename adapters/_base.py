"""Adapter helpers. An adapter <id>.py defines:
  META   dict: id, country, tax, tax_year, url, kind, model_year, currency, headings {code: text},
         families [{name, income_key ('wages'|'pension'), case {extra model-contract keys}}], range [lo, hi] annual, step (annual snap unit),
         optional edges [annual amounts], law_urls [...], law_keywords [...]
  INPUTS dict: calculator field -> model input-contract key (documentation + used by pack.py)
  run(case) -> {"outputs": {heading_code: number}, "raw_file": path}   (cached by sha1 of the calculator-level inputs)
  snap(x)   -> nearest annual amount the calculator can take
"""
import os, sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW, sha1_of


def _nonet():
    import net
    return net.NONET


def cached(aid, key_inputs, fetch_fn, parse_fn, ext='json'):
    """fetch_fn() -> bytes (one network call, made only on a cache miss); parse_fn(bytes) -> outputs dict."""
    d = '%s/%s' % (RAW, aid); os.makedirs(d, exist_ok=True)
    p = '%s/%s.%s' % (d, sha1_of(key_inputs), ext)
    import time
    maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
    if os.path.exists(p) and not (time.time() - os.path.getmtime(p) > maxage and not _nonet()):
        b = open(p, 'rb').read()
    else:
        b = fetch_fn()
        tmp = p + '.tmp'; open(tmp, 'wb').write(b); os.replace(tmp, p)
    return {'outputs': parse_fn(b), 'raw_file': p}
