"""Official calculator adapter: Germany Bavaria Einkommensteuer-Vergleichsrechner (DE_lfsteinkommens)."""
import os, sys, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = "DE_lfsteinkommens"
URL = "https://www.lfst.bayern.de/steuerinfos/steuerberechnung/einkommensteuer-vergleichsrechner?tx_berechnungen_einkommenssteuer%5Baction%5D=index&tx_berechnungen_einkommenssteuer%5Bcontroller%5D=Einkommenssteuer&cHash=c19ba74e220b69b71c886b260a0b5b0c"

META = {
    "id": ID,
    "country": "DE",
    "tax": "Einkommensteuer",
    "tax_year": "2026",
    "model_year": 2026,
    "url": "https://www.lfst.bayern.de/steuerinfos/steuerberechnung/einkommensteuer-vergleichsrechner",
    "kind": "html-form",
    "currency": "EUR",
    "headings": {
        "1100:incomeTax": "Einkommensteuer nach Grundtarif / Splittingtarif (EUR)",
    },
    "families": [
        {"name": "single", "income_key": "selfEmployment", "case": {"age": 40, "married": False}},
        {"name": "married", "income_key": "selfEmployment", "case": {"age": 40, "married": True, "spouse": {"age": 40, "wages": 0}}},
    ],
    "range": [10000, 200000],
    "step": 100,
    "edges": [12348, 17799, 69878, 277825],
    "law_urls": ["https://www.gesetze-im-internet.de/estg/__32a.html"],
    "law_keywords": ["Einkommensteuer", "Tarif", "Grundfreibetrag", "Splittingtarif"],
}

INPUTS = {
    "tx_berechnungen_einkommenssteuer[einkommen]": "selfEmployment (or wages: Zu versteuerndes Einkommen)",
    "tx_berechnungen_einkommenssteuer[tarif]": "married (single=Grundtarif, split=Splittingtarif)",
}


def snap(x):
    return max(0, int(round(x)))


def _parse_html(raw: bytes):
    txt = raw.decode("utf-8", "replace")
    m = re.search(r'<td\s+class="text-center">\s*2026\s*</td>\s*<td\s+class="text-right">\s*([0-9.,]+)\s*€\s*</td>', txt)
    if not m:
        m = re.search(r'>\s*2026\s*<.*?([0-9.]+(?:,[0-9]+)?)\s*€', txt, re.DOTALL)
    if not m:
        raise FetchError(f"{ID}: failed to parse 2026 tax amount from response")
    num_str = m.group(1).replace(".", "").replace(",", ".")
    return {"1100:incomeTax": float(num_str)}


def run(case):
    married = bool(case.get("married", False))
    sap = 72 if married else 36
    amt = max(0, snap(case.get("selfEmployment", case.get("wages", 0))) - sap)
    tarif = "split" if married else "single"
    key = {"year": 2026, "amt": amt, "tarif": tarif}

    def get_raw():
        data = {
            "tx_berechnungen_einkommenssteuer[__referrer][@extension]": "Berechnungen",
            "tx_berechnungen_einkommenssteuer[__referrer][@controller]": "Einkommenssteuer",
            "tx_berechnungen_einkommenssteuer[__referrer][@action]": "index",
            "tx_berechnungen_einkommenssteuer[__referrer][arguments]": "YTowOnt9d02e78ecabedeb925e108e8db6fb222595132ca6",
            "tx_berechnungen_einkommenssteuer[__referrer][@request]": '{"@extension":"Berechnungen","@controller":"Einkommenssteuer","@action":"index"}29fbdc5a2de415af1138c9dfc2a031e28e136ec8',
            "tx_berechnungen_einkommenssteuer[__trustedProperties]": '{"einkommen":1,"tarif":1,"searchActionSub":1}0029a312ac49da99c3dfca315ec2f9395c93182f',
            "tx_berechnungen_einkommenssteuer[einkommen]": str(amt),
            "tx_berechnungen_einkommenssteuer[tarif]": tarif,
            "tx_berechnungen_einkommenssteuer[searchActionSub]": "Berechnen",
        }
        st, b = fetch(URL, method="POST", data=data)
        if st != 200:
            raise FetchError(f"{ID}: POST returned HTTP {st}")
        return b

    return cached(ID, key, get_raw, _parse_html, ext="html")
