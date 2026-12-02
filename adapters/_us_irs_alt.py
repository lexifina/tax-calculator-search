"""Sources (all IRS, tax year 2026 unless noted):
  Form 1040-ES (2026): 2026 Tax Rate Schedules X, Y-1, Z; standard deduction $16,100 / $32,200 / $24,150;
      2026 Self-Employment Tax and Deduction Worksheet (92.35 %, 2.9 %, 12.4 % up to $184,500).
  Form W-4 (2026) Step 3: $2,200 per qualifying child under 17 (total income up to $200,000, $400,000 if married filing jointly).
  Publication 15-T (2026): Worksheet 1A, STANDARD Withholding Rate Schedules (Annual Percentage Method), line 1g $8,600 / $12,900.
  Publication 596 (2025): Earned Income Credit (EIC) Table.
See alt/ALT.tsv."""
import os, re

CALC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(CALC, 'raw')

# 2026 Tax Rate Schedules (Form 1040-ES 2026, p. 9): (over, base tax, rate)
SCHED_2026 = {
    'single': [(0, 0.0, .10), (12400, 1240.0, .12), (50400, 5800.0, .22), (105700, 17966.0, .24), (201775, 41024.0, .32), (256225, 58448.0, .35), (640600, 192979.25, .37)],
    'mfj':    [(0, 0.0, .10), (24800, 2480.0, .12), (100800, 11600.0, .22), (211400, 35932.0, .24), (403550, 82048.0, .32), (512450, 116896.0, .35), (768700, 206583.5, .37)],
    'hoh':    [(0, 0.0, .10), (17700, 1770.0, .12), (67450, 7740.0, .22), (105700, 16155.0, .24), (201750, 39207.0, .32), (256200, 56631.0, .35), (640600, 191171.0, .37)],
}
STD_2026 = {'single': 16100.0, 'mfj': 32200.0, 'hoh': 24150.0}
CTC_2026 = 2200.0   # Form W-4 (2026) Step 3

# Pub 15-T (2026) Annual Percentage Method, STANDARD Withholding Rate Schedules: (at least, tentative amount, rate)
P15T_2026 = {
    'mfj':    [(0, 0.0, 0.0), (19300, 0.0, .10), (44100, 2480.0, .12), (120100, 11600.0, .22), (230700, 35932.0, .24), (422850, 82048.0, .32), (531750, 116896.0, .35), (788000, 206583.5, .37)],
    'single': [(0, 0.0, 0.0), (7500, 0.0, .10), (19900, 1240.0, .12), (57900, 5800.0, .22), (113200, 17966.0, .24), (209275, 41024.0, .32), (263725, 58448.0, .35), (648100, 192979.25, .37)],
    'hoh':    [(0, 0.0, 0.0), (15550, 0.0, .10), (33250, 1770.0, .12), (83000, 7740.0, .22), (121250, 16155.0, .24), (217300, 39207.0, .32), (271750, 56631.0, .35), (656150, 191171.0, .37)],
}
P15T_1G = {'mfj': 12900.0, 'single': 8600.0, 'hoh': 8600.0}


def status_of(case):
    if case.get('married'): return 'mfj'
    return 'hoh' if case.get('children') else 'single'


def schedule(rows, x):
    x = max(0.0, float(x)); out = 0.0
    for lo, base, rate in rows:
        if x >= lo: out = base + rate * (x - lo)
    return out


def income_tax_2026(case):
    """Form 1040-ES (2026) worksheet lines 1-6 for a wage earner taking the standard deduction: tax on (wages - standard deduction)
    from the 2026 Tax Rate Schedules, minus the child tax credit ($2,200 per child under 17, Form W-4 Step 3)."""
    st = status_of(case)
    tax = schedule(SCHED_2026[st], float(case.get('wages', 0)) - STD_2026[st])
    kids = sum(1 for a in case.get('children', []) if a < 17)
    return round(tax - CTC_2026 * kids, 2)


def p15t_withholding_2026(case):
    """Pub 15-T (2026) Worksheet 1A, 2020-or-later Form W-4, Step 2 box not checked, no Step 4 entries: annual amount (line 2g) less
    Step 3 credits ($2,200 per child under 17, as the W-4 tells the employee to enter), floored at 0 (line 3c)."""
    st = status_of(case)
    adj = max(0.0, float(case.get('wages', 0)) - P15T_1G[st])
    kids = sum(1 for a in case.get('children', []) if a < 17)
    return round(max(0.0, schedule(P15T_2026[st], adj) - CTC_2026 * kids), 2)


def se_tax_2026(case):
    """Form 1040-ES (2026) Self-Employment Tax and Deduction Worksheet, lines 1a-10 (no wages, no CRP payments); no SE tax when
    net earnings (line 3) are under $400 (IRS self-employment tax page, Schedule SE)."""
    ne = 0.9235 * float(case.get('selfEmployment', 0))
    if ne < 400: return 0.0
    line7 = 184500.0 - float(case.get('wages', 0))
    return round(0.029 * ne + (0.124 * min(ne, line7) if line7 > 0 else 0.0), 2)


_EIC = None


def eic_table_2025():
    """Pub 596 (2025) EIC Table: {(at_least, but_less): (s0, s1, s2, s3, m0, m1, m2, m3)}; '*' cells are None."""
    global _EIC
    if _EIC is None:
        t = {}
        for line in open(os.path.join(RAW, 'US_irs_1c16', 'p596_2025.txt'), encoding='utf-8', errors='replace'):
            toks = line.split()
            if not toks or not all(re.fullmatch(r'[\d,]+|\*', x) for x in toks) or len(toks) not in (10, 20): continue
            for i in range(0, len(toks), 10):
                g = toks[i:i + 10]
                v = [None if x == '*' else int(x.replace(',', '')) for x in g]
                if v[0] is None or v[1] is None or v[1] <= v[0]: continue
                t[(v[0], v[1])] = tuple(v[2:])
        _EIC = t
    return _EIC


def eic_2025(case):
    w = float(case.get('wages', 0)); n = min(3, len(case.get('children', [])))
    col = (4 if case.get('married') else 0) + n
    for (lo, hi), vals in eic_table_2025().items():
        if lo <= w < hi: return vals[col]
    return 0 if w > 0 else None
