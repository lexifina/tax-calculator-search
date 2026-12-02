"""Official calculator adapter: Germany Bavaria Progressionsvorbehalt-Rechner (DE_lfstprogressio)."""
import os, sys, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = "DE_lfstprogressio"
URL = "https://www.lfst.bayern.de/steuerinfos/steuerberechnung/progressionsvorbehalt-rechner?tx_berechnungen_progression%5Baction%5D=index&tx_berechnungen_progression%5Bcontroller%5D=Progression&cHash=4077393c486d70735b9b5659c3e46686"

META = {
    "id": ID,
    "country": "DE",
    "tax": "Einkommensteuer",
    "tax_year": "2026",
    "model_year": 2026,
    "url": "https://www.lfst.bayern.de/steuerinfos/steuerberechnung/progressionsvorbehalt-rechner",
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
    "law_urls": ["https://www.gesetze-im-internet.de/estg/__32a.html", "https://www.gesetze-im-internet.de/estg/__32b.html"],
    "law_keywords": ["Einkommensteuer", "Tarif", "Grundfreibetrag", "Splittingtarif", "Progressionsvorbehalt"],
}

INPUTS = {
    "tx_berechnungen_progression[ZVE]": "selfEmployment (or wages: Zu versteuerndes Einkommen)",
    "tx_berechnungen_progression[TARIF]": "married (1=Grundtarif, 2=Splittingtarif)",
    "tx_berechnungen_progression[JAHR]": "tax_year (2026)",
    "tx_berechnungen_progression[PE]": "0 (standard taxable income progression)",
}


def snap(x):
    return max(0, int(round(x)))


def _parse_html(raw: bytes):
    txt = raw.decode("utf-8", "replace")
    m = re.search(r'Einkommensteuer:\s*([0-9.,]+)\s*€', txt)
    if not m:
        m = re.search(r'>\s*Einkommensteuer\s*<.*?([0-9.]+(?:,[0-9]+)?)\s*€', txt, re.DOTALL)
    if not m:
        raise FetchError(f"{ID}: failed to parse Einkommensteuer amount from response")
    num_str = m.group(1).replace(".", "").replace(",", ".")
    return {"1100:incomeTax": float(num_str)}


def run(case):
    amt = snap(case.get("selfEmployment", case.get("wages", 0)))
    married = bool(case.get("married", False))
    # Subtract s. 10c EStG Sonderausgaben-Pauschbetrag (36 EUR single, 72 EUR married)
    zve = max(0, amt - (72 if married else 36))
    tarif = "2" if married else "1"
    key = {"year": 2026, "amt": zve, "tarif": tarif}

    if zve <= 0:
        return {"outputs": {"1100:incomeTax": 0.0}, "raw_file": None}

    def get_raw():
        data = {
            "tx_berechnungen_progression[__referrer][@extension]": "Berechnungen",
            "tx_berechnungen_progression[__referrer][@controller]": "Progression",
            "tx_berechnungen_progression[__referrer][@action]": "index",
            "tx_berechnungen_progression[__referrer][arguments]": "YTowOnt9d02e78ecabedeb925e108e8db6fb222595132ca6",
            "tx_berechnungen_progression[__referrer][@request]": '{"@extension":"Berechnungen","@controller":"Progression","@action":"index"}3f942d97ae5698fc8d16315982af347a4c4bf427',
            "tx_berechnungen_progression[__trustedProperties]": '{"JAHR":1,"TARIF":1,"ZVE":1,"PE":1,"berechnen":1,"searchActionSub":1}d0a452ed402b96e8ab1cce1820c57842d3a07fed',
            "tx_berechnungen_progression[JAHR]": "2026",
            "tx_berechnungen_progression[TARIF]": tarif,
            "tx_berechnungen_progression[ZVE]": str(zve),
            "tx_berechnungen_progression[PE]": "0",
            "tx_berechnungen_progression[berechnen]": "1",
            "tx_berechnungen_progression[searchActionSub]": "Berechnen",
        }
        st, b = fetch(URL, method="POST", data=data)
        if st != 200:
            raise FetchError(f"{ID}: POST returned HTTP {st}")
        return b

    return cached(ID, key, get_raw, _parse_html, ext="html")
