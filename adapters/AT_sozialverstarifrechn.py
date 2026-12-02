"""Austria: Dachverband der Sozialversicherungsträger 'Beitragsrechtliche Werte in der Sozialversicherung 2026'
(ASVG / AMPFG / IESG / AK / WF contribution rates and ceilings, Angestellte, Stichtag 1. Jänner 2026).
Official PDF URL: https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858&version=1779189469
Index page: https://www.sozialversicherung.at/cdscontent/?contentid=10007.862683
Registry calculator page: https://www.sozialversicherung.at/trechner/views/tarifrechner.xhtml
Fixed-point adapter (b65, 30 Nov 2026). Source saved once: raw/AT_sozialverstarifrechn/source.txt.

Published 2026 figures (bw2026.pdf, pp. 3, 4, 8-9, Angestellte, 14 monthly pays = 12 regular + 2 Sonderzahlungen):
  Geringfügigkeitsgrenze (§ 5 Abs. 2 ASVG): EUR 551.10 / month (EUR 7,715.40 / year at 14 pays).
    At or below EUR 551.10/month: employee SSC = 0; employer UV = 1.10%.
  Höchstbeitragsgrundlage (§ 45 Abs. 1 ASVG): EUR 6,930.00 / month (EUR 83,160 / year regular)
    + EUR 13,860.00 / year Sonderzahlungen (total EUR 97,020.00 / year).
  Employee (Dienstnehmer) rates:
    KV 3.87%, PV 10.25%, AV 2.95% (low-income § 2a AMPFG: <=2,225: 0%; >2,225..2,427: 1%; >2,427..2,630: 2%),
    AK 0.50% (regular only; 0 on Sonderzahlungen), WF 0.50% non-Vienna (regular only; 0 on Sonderzahlungen).
  Employer (Dienstgeber) rates:
    KV 3.78%, UV 1.10%, PV 12.55%, AV 2.95%, IESG 0.10%, WF 0.50% non-Vienna (regular only; 0 on Sonderzahlungen).
  Note: BV-Beitrag (1.53%) is outside ASVG SSC headings 2100/2200 and not included in model heading 2200.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AT_sozialverstarifrechn'
META = {
    'id': ID,
    'country': 'AT',
    'tax': 'social security contributions (ASVG Angestellte)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'url': 'https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858&version=1779189469',
    'headings': {
        '2100': 'employee social security contributions (Angestellte)',
        '2200': 'employer social security contributions (Angestellte, excl. BV)',
    },
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
    'note': 'Official 2026 ASVG contribution rates and ceilings (bw2026.pdf, 14 monthly pays, non-Vienna WF).',
}
INPUTS = {'annual gross wages': 'wages'}

GERINGF_M = 551.10
MAX_M = 6930.00
WAGES = [7_715, 7_716, 14_000, 31_150, 31_200, 33_978, 34_000, 36_820, 37_000, 56_000, 97_020, 112_000]


def _av_emp_rate(m):
    if m <= 2225.00:
        return 0.0
    if m <= 2427.00:
        return 0.01
    if m <= 2630.00:
        return 0.02
    return 0.0295


def _calc_ssc(w):
    m = w / 14.0
    if m <= GERINGF_M:
        return 0.0, w * 0.011
    m_cap = min(m, MAX_M)
    reg_base = 12.0 * m_cap
    sz_base = 2.0 * m_cap
    av_dn = _av_emp_rate(m)
    dn_reg_rate = 0.0387 + 0.1025 + av_dn + 0.0050 + 0.0050
    dn_sz_rate = 0.0387 + 0.1025 + av_dn
    dg_reg_rate = 0.0378 + 0.0110 + 0.1255 + 0.0295 + 0.0010 + 0.0050
    dg_sz_rate = 0.0378 + 0.0110 + 0.1255 + 0.0295 + 0.0010
    dn = reg_base * dn_reg_rate + sz_base * dn_sz_rate
    dg = reg_base * dg_reg_rate + sz_base * dg_sz_rate
    return round(dn, 2), round(dg, 2)


def points():
    edges = [7_715.40, 31_150.0, 33_978.0, 36_820.0, 97_020.0]
    out = []
    for w in WAGES:
        dn, dg = _calc_ssc(w)
        out.append(F.pt('employee', {'wages': w, 'age': 40}, w, {'2100': dn, '2200': dg}, edges))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
