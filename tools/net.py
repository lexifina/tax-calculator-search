#!/usr/bin/env python3
"""net.py -- the only way adapters touch the network.

  net.fetch(url, method='GET', data=None, headers=None) -> (status, body_bytes)
  Rules: at most one request every 2 s per host (shared across processes, file lock under cache/);
  45 s hard limit per request (socket timeout 35); hosts on the optional skip list (BLOCK below) are never asked;
  an answer of 401, 403 or 429, or a page that asks the visitor to prove they are human, stops the adapter, is logged
  under out/ and the host is not asked again in the same run;
  redirects are not followed (a 3xx is returned as the status); no login, no cookies kept.
  data: bytes/str body, or a dict (sent as form-urlencoded unless headers say json).
CLI:  python3 net.py --help | python3 net.py check <url>
        python3 net.py get <url>   (one polite GET, prints status and first 300 bytes)"""
import os, sys, re, json, time, fcntl, socket, urllib.request, urllib.parse, urllib.error
sys.dont_write_bytecode = True
HOME = os.path.expanduser('~')
CALC = os.environ.get('CALC_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = CALC + '/registry/blocked_hosts.tsv'   # optional list of hosts never to fetch
MIN_GAP = 2.0
LOCKDIR = CALC + '/cache'
_dead = set()
NONET = False   # sweep.py --no-net sets this: cached responses only


class Refused(Exception): pass
class FetchError(Exception): pass


def host_of(url):
    return re.sub(r'^https?://', '', url.strip().lower()).split('/')[0].split(':')[0]


def blocked(url, block_file=None):
    """-> '' if allowed, else the reason."""
    h, nu = host_of(url), re.sub(r'^https?://', '', url.strip().lower()).rstrip('/')
    if h in _dead: return 'host refused earlier in this run'
    p = block_file or BLOCK
    if os.path.exists(p):
        for l in open(p, errors='replace'):
            for u in re.findall(r'https?://[^\s\t"\'<>)]+', l):
                n = re.sub(r'^https?://', '', u.lower()).rstrip('/.,;')
                if n == nu: return 'not machine-readable'
                if n.split('/')[0].split(':')[0] == h: return 'not machine-readable'
    return ''


def _log_refusal(url, why):
    os.makedirs(CALC, exist_ok=True)
    os.makedirs(CALC + '/out', exist_ok=True)
    with open(CALC + '/out/refused.tsv', 'a') as f:
        f.write('%s\t%s\t%s\n' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), url[:200], why))


def _wait_turn(host):
    os.makedirs(LOCKDIR, exist_ok=True)
    fn = '%s/host_%s.ts' % (LOCKDIR, re.sub(r'[^a-z0-9.-]', '_', host))
    fd = os.open(fn, os.O_RDWR | os.O_CREAT)
    fcntl.flock(fd, fcntl.LOCK_EX)         # held until the request is sent: serialises processes per host
    try:
        last = float(os.read(fd, 40) or b'0')
    except ValueError:
        last = 0.0
    gap = MIN_GAP - (time.time() - last)
    if gap > 0: time.sleep(gap)
    os.lseek(fd, 0, 0); os.ftruncate(fd, 0); os.write(fd, str(time.time()).encode())
    return fd


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None


def fetch(url, method='GET', data=None, headers=None):
    if NONET: raise FetchError('no-net: cached responses only')
    why = blocked(url)
    if why: raise Refused('%s: %s' % (host_of(url), why))
    h = host_of(url)
    hdr = {'User-Agent': 'Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)'}
    hdr.update(headers or {})
    body = None
    if data is not None:
        if isinstance(data, dict):
            if 'json' in (hdr.get('Content-Type', '')).lower(): body = json.dumps(data).encode()
            else:
                hdr.setdefault('Content-Type', 'application/x-www-form-urlencoded')
                body = urllib.parse.urlencode(data).encode()
        else:
            body = data.encode() if isinstance(data, str) else data
    fd = _wait_turn(h)
    try:
        req = urllib.request.Request(url, data=body, headers=hdr, method=method)
        op = urllib.request.build_opener(_NoRedirect)
        try:
            with op.open(req, timeout=35) as r: st, b = r.status, r.read(5_000_000)
        except urllib.error.HTTPError as e:
            st, b = e.code, e.read(200_000)
        except (urllib.error.URLError, socket.timeout, OSError) as e:
            raise FetchError('%s: %s' % (h, e))
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)
    low = b[:4000].lower()
    if st in (401, 403, 429) or b'cf-challenge' in low:
        _dead.add(h); _log_refusal(url, 'HTTP %s / challenge page' % st)
        raise Refused('%s answered %s (refusal logged, not retried)' % (h, st))
    return st, b


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'check' and len(a) > 1:
        w = blocked(a[1]); print('REFUSED: ' + w if w else 'allowed'); return 3 if w else 0
    if a[0] == 'get' and len(a) > 1:
        st, b = fetch(a[1]); print(st, b[:300]); return 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
