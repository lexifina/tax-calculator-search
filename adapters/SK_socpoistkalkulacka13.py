"""Slovakia: Socialna poistovna SZCO social insurance calculator (from 1.1.2026). Kind html-form (Drupal AJAX)."""
import json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "SK_socpoistkalkulacka13"
URL = ("https://socpoist.sk/nastroje-sluzby/kalkulacky/kalkulacky-pre-szco/"
       "kalkulacka-na-informativny-vypocet-poistneho-pre-4?ref=2443")
CALC_URL = ("https://socpoist.sk/kalkulacka/"
            "kalkulacka-na-informativny-vypocet-poistneho-pre-povinne-nemocensky-poistenu-"
            "a-povinne-dochodkovo-poistenu-szco-za-obdobie-od-1-januara-2026-vypocet")
FORM_ID = "idsp_calc_self_employed_insurance_january_2026_calculator_form"

META = {
    "id": ID, "country": "SK", "tax": "social security contributions", "tax_year": "2026",
    "model_year": 2026, "url": URL, "kind": "html-form", "currency": "EUR",
    "headings": {"2100": "poistne-celkom (SZCO social insurance from 1.1.2026, monthly EUR * 12)"},
    "families": [{"name": "self_employed", "income_key": "selfEmployment", "case": {"age": 40}}],
    "range": [5000, 350000], "step": 1, "edges": [16306, 298935],
    "law_urls": [], "law_keywords": ["461/2003", "socialne poistenie", "vymeriavaci zaklad", "SZCO"],
}
INPUTS = {
    "ciastkovyZakladEur": "selfEmployment (annual SZCO partial tax base under s. 6, EUR)",
    "povinneVerejneZdravotne": "0 (prior mandatory public health insurance paid added back)",
    "zaklad_eur": "0 (prior mandatory social insurance paid added back)",
}

_AJAX_HEADERS = {
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json, text/javascript, */*; q=0.01",
}
_form_build_id = None


def _get_build_id(refresh=False):
    global _form_build_id
    if _form_build_id and not refresh:
        return _form_build_id
    st, body = fetch(CALC_URL)
    if st != 200:
        raise FetchError("HTTP %s fetching %s" % (st, CALC_URL))
    html = body.decode("utf-8", "replace")
    m_form = re.search(r"<form\b[^>]*>.*?" + re.escape(FORM_ID) + r".*?</form>", html, re.S)
    if not m_form:
        raise FetchError("calculator form %s not found" % FORM_ID)
    m_bid = re.search(r'name="form_build_id"\s+value="([^"]+)"', m_form.group(0))
    if not m_bid:
        raise FetchError("form_build_id not found for %s" % FORM_ID)
    _form_build_id = m_bid.group(1)
    return _form_build_id


def _parse_total_monthly(raw_bytes):
    cmds = json.loads(raw_bytes.decode("utf-8", "replace"))
    for c in cmds:
        if c.get("selector") == ".poistne-celkom":
            txt = re.sub(r"<[^>]+>", " ", str(c.get("data", "")))
            m = re.search(r"Poistn[^\d]*([\d\s\u00a0]+[.,]\d+)\s*eur", txt, re.I)
            if m:
                num = re.sub(r"[\s\u00a0]+", "", m.group(1)).replace(",", ".")
                return float(num)
    return None


def snap(x):
    return int(round(x))


def run(case):
    z = round(float(case.get("selfEmployment", 0.0)), 2)
    z_str = "%.2f" % z
    key = {"ciastkovyZakladEur": z_str, "povinneVerejneZdravotne": "0", "zaklad_eur": "0", "form_id": FORM_ID}

    def get():
        for attempt in range(2):
            bid = _get_build_id(refresh=(attempt > 0))
            payload = urllib.parse.urlencode({
                "form_id": FORM_ID,
                "form_build_id": bid,
                "ciastkovyZakladEur": z_str,
                "povinneVerejneZdravotne": "0",
                "zaklad_eur": "0",
                "op": "Vypočítať",
                "_triggering_element_name": "op",
                "_triggering_element_value": "Vypočítať",
            }).encode("utf-8")
            st, body = fetch(
                CALC_URL + "?ajax_form=1&_wrapper_format=drupal_ajax",
                method="POST",
                data=payload,
                headers=_AJAX_HEADERS,
            )
            if st != 200:
                raise FetchError("HTTP %s from %s" % (st, FORM_ID))
            if _parse_total_monthly(body) is not None:
                return body
        raise FetchError("missing .poistne-celkom in response for %s" % FORM_ID)

    def parse(b):
        monthly = _parse_total_monthly(b)
        if monthly is None:
            raise FetchError("failed to parse .poistne-celkom from cached response")
        return {"2100": round(monthly * 12.0, 2)}

    return cached(ID, key, get, parse, ext="json")
