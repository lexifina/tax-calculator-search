"""Germany: BMF Lohnsteuerrechner 2003 (§ 38a, § 39b EStG).
Form endpoint: https://www.bmf-steuerrechner.de/archiv/bl/bl2003/eingabeformbl2003.xhtml.
Kind html-form (JSF session cookie + ViewState)."""
import fcntl, http.cookiejar, os, re, socket, sys, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError, Refused

ID = "DE_bmfsteuereingabefor16"
FORM_URL = "https://www.bmf-steuerrechner.de/archiv/bl/bl2003/eingabeformbl2003.xhtml"
HOST = net.host_of(FORM_URL)

META = {
    "id": ID,
    "country": "DE",
    "tax": "pit",
    "tax_year": "2003",
    "model_year": 2003,
    "url": FORM_URL,
    "kind": "html-form",
    "currency": "EUR",
    "headings": {
        "1100": "Lohnsteuer + Solidaritätszuschlag (BMF Lohnsteuerrechner 2003, EUR)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 35}},
        {"name": "single_1c", "income_key": "wages", "case": {"age": 35, "children": [8]}},
        {"name": "married_0c", "income_key": "wages", "case": {"age": 35, "married": True}},
        {"name": "married_2c", "income_key": "wages", "case": {"age": 35, "married": True, "children": [8, 12]}},
    ],
    "range": [10000, 200000],
    "step": 100,
    "edges": [7235, 9251, 52152],
    "law_urls": [
        "https://www.gesetze-im-internet.de/estg/__38a.html",
        "https://www.gesetze-im-internet.de/estg/__39b.html",
    ],
    "law_keywords": ["Lohnsteuer", "Solidaritätszuschlag", "Tarif 2003", "Steuerklasse"],
}

INPUTS = {
    "bl_form:in_bruttolohn": "wages",
    "bl_form:in_geburtsjahr": "age (2003 - age)",
    "bl_form:in_steuerklasse": "married, children (3 married single earner, 2 single parent, 1 single)",
    "bl_form:in_kinderfrei": "children (count as 1.0 per child)",
    "bl_form:in_kirchensteuer": "constant WAHL (keine Kirchensteuer)",
    "bl_form:in_lohnart": "constant 1 (Jahr)",
    "bl_form:in_sozialversicherungspflichtig": "constant true (gesetzlich versichert)",
}


def snap(x):
    return int(round(float(x) / 100.0) * 100)


def _polite(op, url, data=None):
    if net.NONET:
        raise FetchError("no-net: cached responses only")
    why = net.blocked(url)
    if why:
        raise Refused("%s: %s" % (HOST, why))
    hdr = {"User-Agent": "Mozilla/5.0 (compatible; LexifinaCalcCheck/1.0; read-only)"}
    body = None
    if data is not None:
        hdr["Content-Type"] = "application/x-www-form-urlencoded"
        body = urllib.parse.urlencode(data).encode("utf-8")
    fd = net._wait_turn(HOST)
    try:
        req = urllib.request.Request(url, data=body, headers=hdr)
        try:
            with op.open(req, timeout=35) as r:
                st, b = r.status, r.read(5_000_000)
        except urllib.error.HTTPError as e:
            st, b = e.code, e.read(200_000)
        except (urllib.error.URLError, socket.timeout, OSError) as e:
            raise FetchError("%s: %s" % (HOST, e))
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    low = b[:4000].lower()
    if st in (401, 403, 429) or b"cf-challenge" in low:
        net._dead.add(HOST)
        net._log_refusal(url, "HTTP %s / challenge page" % st)
        raise Refused("%s answered %s (refusal logged, not retried)" % (HOST, st))
    return st, b


def _extract_vs(html):
    m = re.search(r'id="bl_form".*?name="javax\.faces\.ViewState"[^>]*value="([^"]+)"', html, re.S)
    if not m:
        m = re.search(r'name="javax\.faces\.ViewState"[^>]*value="([^"]+)"', html)
    return m.group(1) if m else None


def _parse_de_num(s):
    s = re.sub(r"[^0-9,.-]", "", s).replace(".", "").replace(",", ".")
    return round(float(s), 2)


def _parse_html(b):
    h = b.decode("utf-8", "replace")
    m_lst = re.search(r'id="out_result_ls"[^>]*>([0-9.,]+)\s*Euro', h)
    m_soli = re.search(r'id="out_result_solzu"[^>]*>([0-9.,]+)\s*Euro', h)
    if not m_lst or not m_soli:
        raise FetchError("out_result_ls or out_result_solzu missing in response")
    lst = _parse_de_num(m_lst.group(1))
    soli = _parse_de_num(m_soli.group(1))
    return {"1100": round(lst + soli, 2)}


def run(case):
    wages = float(case.get("wages", 0) or 0)
    age = int(case.get("age", 35) or 35)
    married = bool(case.get("married", False))
    ch = case.get("children") or []
    n_ch = len(ch) if isinstance(ch, (list, tuple)) else int(ch or 0)

    if married:
        stkl = "3"
    elif n_ch > 0:
        stkl = "2"
    else:
        stkl = "1"

    kfb = min(float(n_ch), 6.0)
    w_snap = snap(wages)
    birth_year = max(1900, 2003 - age)

    key = {
        "tax_year": "2003",
        "wages": w_snap,
        "stkl": stkl,
        "kfb": kfb,
        "birth_year": birth_year,
    }

    def get():
        cj = http.cookiejar.CookieJar()
        op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        st, b = _polite(op, FORM_URL)
        if st != 200:
            raise FetchError("GET form HTTP %s" % st)
        vs = _extract_vs(b.decode("utf-8", "replace"))
        if not vs:
            raise FetchError("Could not extract javax.faces.ViewState")

        data = {
            "bl_form": "bl_form",
            "bl_form:in_geburtsjahr": str(birth_year),
            "bl_form:in_steuerklasse": str(stkl),
            "bl_form:in_kinderfrei": f"{kfb:.1f}",
            "bl_form:in_kirchensteuer_radio": "false",
            "bl_form:in_kirchensteuer": "WAHL",
            "bl_form:in_lohnart": "1",
            "bl_form:in_bruttolohn": f"{w_snap:.2f}".replace(".", ","),
            "bl_form:in_verbezug": "0",
            "bl_form:in_sozialversicherungspflichtig": "true",
            "bl_form:in_betragLohnAb": "",
            "bl_form:in_betragLohnZu": "",
            "bl_form:income_bl": "Berechnen",
            "javax.faces.ViewState": vs,
        }
        st, b = _polite(op, FORM_URL, data)
        if st != 200:
            raise FetchError("POST form HTTP %s" % st)
        h = b.decode("utf-8", "replace")
        if "out_result_ls" not in h:
            raise FetchError("Calculator response did not include out_result_ls")
        return b

    return cached(ID, key, get, _parse_html, ext="html")
