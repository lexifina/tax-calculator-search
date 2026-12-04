"""Slovakia: Socialna poistovna voluntary social insurance (DPO) calculator from 1.1.2026. Kind html-form (Drupal AJAX)."""
import json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "SK_socpoistkalkulacka8"
URL = ("https://socpoist.sk/nastroje-sluzby/kalkulacky/kalkulacky-pre-dobrovolne-poistenu-osobu-dpo/"
       "kalkulacka-na-3?ref=2444")
AJAX_URL = URL + "&ajax_form=1&_wrapper_format=drupal_ajax"
FORM_ID = "idsp_calc_voluntarily_insured_person_january_2026"

META = {
    "id": ID, "country": "SK", "tax": "social security contributions", "tax_year": "2026",
    "model_year": 2026, "url": URL, "kind": "html-form", "currency": "EUR",
    "headings": {"2100": "poistne-celkom (DPO voluntary social insurance type 1 from 1.1.2026, monthly EUR * 12)"},
    "families": [{"name": "dpo_type1", "income_key": "selfEmployment", "case": {"age": 40}}],
    "range": [6000, 250000], "step": 1, "edges": [10973, 201168],
    "law_urls": [], "law_keywords": ["461/2003", "dobrovolne poistenie", "vymeriavaci zaklad", "DPO"],
}
INPUTS = {
    "typ_dpo": "1 (full voluntary package: sickness 4.4% + old-age 18% + disability 6% + reserve 4.75% + unemployment 2% = 35.15%)",
    "zaklad_eur": "selfEmployment / 12 (monthly assessment base EUR; clamped to [914.40, 16764.00] in 2026)",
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
    st, body = fetch(URL)
    if st != 200:
        raise FetchError("HTTP %s fetching %s" % (st, URL))
    html = body.decode("utf-8", "replace")
    pat = r"<form\b(?:(?!</form>).)*?" + re.escape(FORM_ID) + r"(?:(?!</form>).)*?</form>"
    m_form = re.search(pat, html, re.S)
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
    annual = max(0.0, float(case.get("selfEmployment", 0.0)))
    monthly_vz = round(annual / 12.0, 2)
    z_str = "%.2f" % monthly_vz
    key = {"typ_dpo": "1", "zaklad_eur": z_str, "form_id": FORM_ID}

    def get():
        for attempt in range(2):
            bid = _get_build_id(refresh=(attempt > 0))
            payload = urllib.parse.urlencode({
                "form_id": FORM_ID,
                "form_build_id": bid,
                "typ_dpo": "1",
                "zaklad_eur": z_str,
                "op": "Vypočítať",
                "_triggering_element_name": "op",
                "_triggering_element_value": "Vypočítať",
            }).encode("utf-8")
            st, body = fetch(
                AJAX_URL,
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
