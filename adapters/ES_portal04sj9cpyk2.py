"""Spain: Seguridad Social Importass official Simulador de cuota de autónomo (RETA 2026).
URL: https://portal.seg-social.gob.es/wps/portal/importass/importass/tramites/simuladorRETAPublico/inicio/!ut/p/z0/04_Sj9CPykssy0xPLMnMz0vMAfIjo8zivQx8jTwcTYwC_L0MLQwCw0INDDyN3I18vQ31C7IdFQGK-Lid/
Computes monthly self-employed contribution (cuota mínima del tramo, multiplied by 12 for annual,
classified under OECD 2300)."""
import atexit, json, os, re, sys

HOME = os.path.expanduser("~")
os.environ["LD_LIBRARY_PATH"] = (
    f"{HOME}/pw/libs/usr/lib/x86_64-linux-gnu:{HOME}/pw/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", f"{HOME}/.cache/ms-playwright")
PW_SITE = f"{HOME}/pw/venv/lib/python3.12/site-packages"
if PW_SITE not in sys.path:
    sys.path.insert(0, PW_SITE)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net
from net import FetchError

ID = "ES_portal04sj9cpyk2"
URL = "https://portal.seg-social.gob.es/wps/portal/importass/importass/tramites/simuladorRETAPublico/inicio/!ut/p/z0/04_Sj9CPykssy0xPLMnMz0vMAfIjo8zivQx8jTwcTYwC_L0MLQwCw0INDDyN3I18vQ31C7IdFQGK-Lid/"

META = {
    "id": ID,
    "country": "ES",
    "tax": "Seguridad Social Importass RETA 2026 (cuota mínima anual de autónomos)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "2300": "Cuota mensual sin descuentos (base mínima del tramo) x 12",
    },
    "families": [
        {"name": "self_employed", "case": {"age": 40, "wages": 0}, "income_key": "selfEmployment"},
    ],
    "range": (6000, 96000),
    "step": 120,
    "notes": "Official Importass public RETA 2026 simulator; compares annual minimum contribution (12 x cuota mínima mensual) against OECD 2300.",
}

INPUTS = {
    "selectTramos": "selfEmployment / 12 (rendimiento neto mensual -> RETA tramo 1..15)",
    "cuota-base": "minimum contribution for the selected tramo (default simulator selection)",
}

_STATE = {"pw": None, "browser": None, "page": None, "tramos": None}


def _close():
    for k in ("browser", "pw"):
        obj = _STATE.get(k)
        if obj is not None:
            try:
                obj.close() if k == "browser" else obj.stop()
            except Exception:
                pass
            _STATE[k] = None
    _STATE["page"] = None
    _STATE["tramos"] = None


atexit.register(_close)


def _get_page():
    if _STATE["page"] is not None:
        return _STATE["page"], _STATE["tramos"]
    from playwright.sync_api import sync_playwright

    fd = net._wait_turn(net.host_of(URL))
    try:
        pw = sync_playwright().start()
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(locale="es-ES")
        page = ctx.new_page()
        resp = page.goto(URL, wait_until="networkidle", timeout=30000)
        if resp is None or resp.status >= 400:
            code = resp.status if resp else 0
            browser.close()
            pw.stop()
            raise FetchError(f"HTTP {code} loading {URL}")
        page.wait_for_function(
            "() => document.querySelectorAll(\"#selectTramos option\").length > 5",
            timeout=15000,
        )
        raw_tramos = page.locator("#listaTramos").get_attribute("value")
        tramos = json.loads(raw_tramos)
        _STATE["pw"] = pw
        _STATE["browser"] = browser
        _STATE["page"] = page
        _STATE["tramos"] = tramos
        return page, tramos
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except Exception:
                pass


def _pick_tramo(tramos, monthly_net):
    for item in tramos:
        tr = item["tramo"]
        lo = float(tr["tramoDesde"])
        hi = float(tr["tramoHasta"])
        if monthly_net <= hi:
            return tr
    return tramos[-1]["tramo"]


def _parse_es_num(text):
    m = re.search(r"([0-9][0-9.]*,[0-9]+|[0-9]+)", text or "")
    if not m:
        raise FetchError(f"Cannot parse number from {text!r}")
    return float(m.group(1).replace(".", "").replace(",", "."))


def _fetch_one(monthly_net):
    page, tramos = _get_page()
    tr = _pick_tramo(tramos, monthly_net)
    num_tramo = str(tr["numTramo"])
    page.select_option("#selectTramos", num_tramo)
    page.wait_for_timeout(100)
    data = page.evaluate(
        """() => ({
            cuotaSinDescuentos: (document.querySelector("#cuotaSinDescuentos") || {}).innerText || "",
            cuotaDesde: (document.querySelector("#cuotaDesde") || {}).innerText || "",
            cuotaHasta: (document.querySelector("#cuotaHasta") || {}).innerText || "",
            cuotaMinimaExacta: (document.querySelector("#cuotaMinimaExacta") || {}).value || "",
            baseCotizacion: (document.querySelector("#baseCotizacion") || {}).innerText || "",
            porcentajeTotal: (document.querySelector("#porcentajeTotal") || {}).value || "",
            selectedTramo: (document.querySelector("#selectTramos") || {}).value || "",
            selectedLabel: (() => {
                const s = document.querySelector("#selectTramos");
                return s && s.selectedIndex >= 0 ? s.options[s.selectedIndex].text : "";
            })()
        })"""
    )
    data["monthly_net"] = monthly_net
    data["tramo"] = tr
    return json.dumps(data, ensure_ascii=False).encode("utf-8")


def _parse(raw):
    d = json.loads(raw.decode("utf-8"))
    monthly = _parse_es_num(d["cuotaSinDescuentos"])
    return {"2300": round(monthly * 12.0, 2)}


def snap(x):
    return int(round(x / 120.0)) * 120


def run(case):
    annual = float(case.get("selfEmployment", 0) or 0)
    if annual <= 0:
        return {"outputs": {"2300": 0.0}, "raw_file": None}
    # Deduct statutory 7% gastos genéricos under LGSS art. 308.1 before monthly tranche determination
    monthly = round((annual * 0.93) / 12.0, 2)
    return cached(ID, {"monthly_net": monthly}, lambda: _fetch_one(monthly), _parse, ext="json")
