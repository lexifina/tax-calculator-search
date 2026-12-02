"""Germany: Alterseinkünfte-Rechner 2023 für Verheiratete (Bayerisches Landesamt für Steuern).
Kind: html-form."""
import os, sys, re

for _p in (os.path.dirname(__file__), os.path.dirname(os.path.dirname(__file__))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from _base import cached
import net
from net import FetchError

ID = "DE_steuerbereaekrformu8"
URL = "https://www.steuerberechnung.bayern.de/Alterseinkuenfte-Rechner/2023/aekr_formular.asp?VLG=2"
ACTION_URL = "https://www.steuerberechnung.bayern.de/Alterseinkuenfte-Rechner/2023/aekr_ergebnis2.asp"

META = {
    "id": ID,
    "country": "DE",
    "tax": "personal income tax",
    "tax_year": "2023",
    "model_year": 2023,
    "url": URL,
    "kind": "html-form",
    "currency": "EUR",
    "headings": {
        "1100": "Einkommensteuer (Alterseinkünfte-Rechner 2023 für Verheiratete, EUR)",
    },
    "families": [
        {"name": "married_single_earner", "income_key": "wages", "case": {"age": 45, "married": True}},
        {"name": "married_dual_earner", "income_key": "wages", "case": {"age": 45, "married": True, "spouse": {"wages": 25000, "age": 42}}},
        {"name": "married_pension", "income_key": "pension", "case": {"age": 67, "married": True}},
    ],
    "range": [10000, 200000],
    "step": 100,
    "edges": [21816, 31998, 125620],
    "law_urls": [
        "https://www.gesetze-im-internet.de/estg/__32a.html",
        "https://www.gesetze-im-internet.de/estg/__22.html",
    ],
    "law_keywords": [
        "Einkommensteuer",
        "Splittingverfahren",
        "Alterseinkünfte",
        "Rentenfreibetrag",
    ],
}

INPUTS = {
    "txtNA1": "wages (partner 1)",
    "txtNA2": "spouse.wages (partner 2)",
    "txtRENTE1": "pension (partner 1 gesetzliche Rente)",
    "selRENTENBEGINN1": "constant 2023 (partner 1 Rentenbeginn)",
    "txtRENTE2": "spouse.pension (partner 2 gesetzliche Rente)",
    "selRENTENBEGINN2": "constant 2023 (partner 2 Rentenbeginn)",
    "hidJAHR": "constant 2023",
    "hidVLG": "constant 2 (Verheiratete / Zusammenveranlagung)",
}


def snap(x):
    return int(round(float(x) / 100.0) * 100)


def _parse_html(b):
    h = b.decode("latin-1", "replace")
    m = re.search(r"<h3>Einkommensteuer:\s*([0-9., ]+)\s*Euro</h3>", h)
    if not m:
        m = re.search(r"Einkommensteuer:\s*([0-9., ]+)\s*Euro", h)
    if not m:
        if "Es fällt daher keine Einkommensteuer an" in h or "keine Einkommensteuer an" in h:
            return {"1100": 0.0}
        raise FetchError("Einkommensteuer result missing from Bavarian Alterseinkünfte response")
    s = m.group(1).strip().replace(" ", "").replace(".", "").replace(",", ".")
    return {"1100": round(float(s), 2)}


def run(case):
    wages = float(case.get("wages", 0) or 0)
    pension = float(case.get("pension", 0) or 0)

    spouse = case.get("spouse") or {}
    spouse_wages = float(spouse.get("wages", 0) or 0)
    spouse_pension = float(spouse.get("pension", 0) or 0)

    post_data = {
        "hidJAHR": "2023",
        "hidVLG": "2",
        "cmdBERECHNEN": "Berechnen",
    }
    if wages > 0:
        post_data["txtNA1"] = str(int(round(wages)))
    elif pension == 0 and spouse_wages == 0 and spouse_pension == 0:
        post_data["txtNA1"] = "0"

    if pension > 0:
        post_data["txtRENTE1"] = str(int(round(pension)))
        post_data["selRENTENBEGINN1"] = "2023"

    if spouse_wages > 0:
        post_data["txtNA2"] = str(int(round(spouse_wages)))

    if spouse_pension > 0:
        post_data["txtRENTE2"] = str(int(round(spouse_pension)))
        post_data["selRENTENBEGINN2"] = "2023"

    key = {
        "id": ID,
        "tax_year": "2023",
        "data": sorted(post_data.items()),
    }

    def fetch_fn():
        st, body = net.fetch(ACTION_URL, method="POST", data=post_data)
        if st != 200:
            raise FetchError(f"HTTP {st} from {ACTION_URL}")
        return body

    return cached(ID, key, fetch_fn, _parse_html, ext="html")
