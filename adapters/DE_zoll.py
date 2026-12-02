"""Germany: BMF / Generalzolldirektion Abgabenrechner Zoll und Reise (2026).
URL: https://www.zoll.de/DE/Privatpersonen/Reisen/Abgabenrecher-Zoll-und-Reise/abgabenrecher-zoll-und-reise_node.html (kind js-app).
Computes German traveller import duties (Einfuhrabgaben: Pauschalsteuer / Zolltarif / Einfuhrumsatzsteuer, OECD 5123)
for goods imported in personal luggage from non-EU third countries."""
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
from net import FetchError, Refused

ID = "DE_zoll"
URL = "https://www.zoll.de/DE/Privatpersonen/Reisen/Abgabenrecher-Zoll-und-Reise/abgabenrecher-zoll-und-reise_node.html"
HOST = net.host_of(URL)

META = {
    "id": ID,
    "country": "DE",
    "tax": "Abgabenrechner Zoll und Reise (Einfuhrabgaben im Reiseverkehr)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "js-app",
    "url": URL,
    "currency": "EUR",
    "headings": {
        "5123": "Voraussichtliche Einfuhrabgaben (Pauschalsteuer / Zoll / Einfuhrumsatzsteuer, EUR)",
    },
    "families": [
        {"name": "books_air_jp", "case": {"age": 45, "transport": "air_sea", "country_de": "Japan", "product_de": "Bücher"}, "income_key": "value_eur"},
        {"name": "books_other_jp", "case": {"age": 45, "transport": "other", "country_de": "Japan", "product_de": "Bücher"}, "income_key": "value_eur"},
    ],
    "range": [100, 1200],
    "step": 1,
    "points": True,
    "note": "Official German customs traveller duty calculator (Reisefreimengen 430 EUR air/sea, 300 EUR land, 700 EUR Pauschalierung threshold).",
}

INPUTS = {
    "country": "country_de (third country of departure, e.g. Japan)",
    "age": "age (traveller age in years; 17+ for adults)",
    "transport": "transport (air_sea -> transportShipOrPlane, other -> transportOther)",
    "product": "product_de (goods category, e.g. Bücher)",
    "value_eur": "value_eur (goods value in EUR)",
}


def snap(x):
    return max(0, int(round(x)))


def _make_point(family, value_eur, transport, age=45, country_de="Japan", product_de="Bücher"):
    return {
        "family": family,
        "amount": value_eur,
        "edges": [300, 430, 700],
        "case": {
            "wages": 0,
            "age": age,
            "value_eur": value_eur,
            "transport": transport,
            "country_de": country_de,
            "product_de": product_de,
        },
    }


def points():
    pts = []
    for val in (200, 430, 431, 500, 700, 701, 1000):
        pts.append(_make_point("books_air_jp", val, "air_sea"))
    for val in (200, 300, 301, 500, 800):
        pts.append(_make_point("books_other_jp", val, "other"))
    return pts


_STATE = {}


def _close_browser():
    for k in ("page", "ctx", "browser", "pw"):
        obj = _STATE.pop(k, None)
        if obj is not None:
            try:
                if k == "pw":
                    obj.stop()
                else:
                    obj.close()
            except Exception:
                pass


atexit.register(_close_browser)


def _get_page():
    if "page" in _STATE:
        return _STATE["page"]
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    ctx = browser.new_context(locale="de-DE")
    page = ctx.new_page()
    _STATE.update({"pw": pw, "browser": browser, "ctx": ctx, "page": page})
    return page


def _query(value_eur, transport, age, country_de, product_de):
    _lock_fd = net._wait_turn(HOST)
    os.close(_lock_fd)
    page = _get_page()
    page.goto("about:blank")
    resp = page.goto(URL, wait_until="domcontentloaded", timeout=25000)
    status = resp.status if resp else 0
    if status in (401, 403, 429):
        raise Refused(f"HTTP {status} from {URL}")

    app = page.locator("#zollUndReiseApp")
    app.wait_for(timeout=15000)
    body0 = page.inner_text("body")
    if re.search(r"verify you are human|access denied", body0, re.I):
        raise Refused("challenge page on zoll.de")

    # Welcome -> Info -> Select country
    app.locator("button[data-param=\"calculatorInfo\"]").click()
    app.locator("button[data-param=\"calculatorSelectCountry\"]").click()

    # Country selection
    app.locator("button.dropdown").click()
    app.locator("input.react-autosuggest__input").fill(country_de)
    app.locator(".react-autosuggest__suggestion").first.click()
    app.locator("button[data-param=\"calculatorSelectAge\"]").click()

    # Age selection
    age_param = "-15" if age < 15 else ("-17" if age < 17 else "17+")
    app.locator(f"button[data-param=\"{age_param}\"]").click()
    app.locator("button[data-param=\"calculatorSelectTransport\"]").click()

    # Transport selection
    tr_param = "transportShipOrPlane" if transport == "air_sea" else "transportOther"
    app.locator(f"button[data-param=\"{tr_param}\"]").click()
    if transport != "air_sea":
        app.locator("button[data-param=\"calculatorShowNonEuTransportOtherNotification\"]").click()
    app.locator("button[data-param=\"calculatorSelectSpecialGoods\"]").click()

    # Special goods (skip)
    app.locator("button[data-param=\"calculatorSelectGoods\"]").click()

    # Goods value vs free threshold
    free_limit = 175 if age < 15 else (430 if transport == "air_sea" else 300)
    if value_eur <= free_limit:
        app.locator("button[data-param=\"lessThanFreeAmount\"]").click()
        app.locator("button[data-param=\"calculatorShowResults\"]").click()
    else:
        app.locator("button[data-param=\"moreThanFreeAmount\"]").click()
        app.locator("select.dropdown").select_option(label="Euro (EUR)")
        app.locator("button.dropdown").first.click()
        app.locator("input.react-autosuggest__input").first.fill(product_de)
        app.locator(".react-autosuggest__suggestion").first.click()
        ci = app.locator("input.currencyInput").first
        ci.click()
        ci.press_sequentially(str(int(round(value_eur))))
        app.locator("button[data-param=\"calculatorShowResults\"]").click()

    res_loc = app.locator(".calculatorShowResults")
    res_loc.wait_for(timeout=10000)
    txt = res_loc.inner_text()
    m = re.search(r"Voraussichtliche Einfuhrabgaben\s*([0-9.]+,[0-9]{2})\s*€", txt)
    if not m:
        m = re.search(r"([0-9.]+,[0-9]{2})\s*€\*", txt)
    if not m:
        raise FetchError(f"Could not parse Einfuhrabgaben from zoll.de output: {txt[:300]}")
    duty = float(m.group(1).replace(".", "").replace(",", "."))
    payload = {
        "country_de": country_de,
        "age": age,
        "transport": transport,
        "product_de": product_de,
        "value_eur": int(round(value_eur)),
        "duty_eur": duty,
        "text_excerpt": txt[:600],
    }
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


def _parse(raw_bytes):
    d = json.loads(raw_bytes.decode("utf-8"))
    return {"5123": round(float(d["duty_eur"]), 2)}


def run(case):
    value_eur = int(round(case.get("value_eur", case.get("wages", 500))))
    transport = str(case.get("transport", "air_sea"))
    age = int(case.get("age", 45))
    country_de = str(case.get("country_de", "Japan"))
    product_de = str(case.get("product_de", "Bücher"))
    key_inputs = {
        "country_de": country_de,
        "age": age,
        "transport": transport,
        "product_de": product_de,
        "value_eur": value_eur,
    }
    return cached(
        ID,
        key_inputs,
        lambda: _query(value_eur, transport, age, country_de, product_de),
        _parse,
        ext="json",
    )
