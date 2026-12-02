"""United States (Georgia): Department of Revenue Title Ad Valorem Tax (TAVT) (Route 3 official DOR guidance & statute).
Sources (fetched, saved in raw/US_eservices2/source.txt, bulletin.pdf, mv7l.pdf):
  - https://dor.georgia.gov/motor-vehicles/vehicle-registration-license-plates/vehicle-taxes-title-ad-valorem-tax-tavt-and
    * Standard TAVT rate: 7.0% of the fair market value of the vehicle.
    * New residents to Georgia: 3% (effective July 1, 2019).
    * Immediate family transfer (Form MV-16) / inheritance (Form T-20) on TAVT-titled vehicle: 0.5%.
  - https://dor.georgia.gov/title-ad-valorem-tax-tavt-faq (O.C.G.A. s. 48-5C-1, s. 48-5-442):
    * New vehicle FMV = max(retail selling price [incl. delivery, freight, doc fees], state assessment manual value) - trade-in - dealer rebates/cash discounts.
    * Used vehicle FMV = state assessment manual value (avg wholesale & retail per O.C.G.A. s. 48-5-442), minus trade-in for dealer sales (not private sales).
  - https://dor.georgia.gov/georgia-motor-vehicle-assessment-manual-title-ad-valorem-tax
    * Confirms Current Year 2026 Motor Vehicle Assessment Manual for TAVT.
Original calculator https://eservices.drives.ga.gov/?Link=TAVTEst is not machine-readable (HTTP 302 infinite redirect loop).
Fixed-point adapter: the US KEPT model only models California vehicle license fee under heading 5200 and leaves Georgia TAVT unmodelled
(returns empty heads for {'kind': 'vehicle', 'usState': 'GA', ...}). Thus points() is empty and extra_points() records the GA DOR TAVT schedule.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_eservices2'
META = {
    'id': ID,
    'country': 'US',
    'tax': 'Georgia Title Ad Valorem Tax (TAVT)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'USD',
    'url': 'https://eservices.drives.ga.gov/?Link=TAVTEst',
    'headings': {'5200': 'Georgia TAVT (USD)'},
    'families': [
        {'name': 'ga_tavt_standard', 'income_key': 'price', 'case': {'kind': 'vehicle', 'usState': 'GA'}},
        {'name': 'ga_tavt_dealer_tradein', 'income_key': 'price', 'case': {'kind': 'vehicle', 'usState': 'GA'}},
        {'name': 'ga_tavt_new_resident', 'income_key': 'price', 'case': {'kind': 'vehicle', 'usState': 'GA'}},
        {'name': 'ga_tavt_family_transfer', 'income_key': 'price', 'case': {'kind': 'vehicle', 'usState': 'GA'}},
    ],
    'extra_inputs': {
        'manual_value': 'Georgia DOR Assessment Manual FMV (USD)',
        'trade_in': 'Dealer trade-in value deducted from taxable FMV (USD)',
        'rebate': 'Selling dealer rebate/cash discount for new vehicles (USD)',
        'transfer_type': 'standard (7.0%), new_resident (3.0%), family_transfer (0.5%)',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://dor.georgia.gov/motor-vehicles/vehicle-registration-license-plates/vehicle-taxes-title-ad-valorem-tax-tavt-and',
        'snapshot': '2026',
        'note': 'Georgia DOR TAVT rates (7.0% standard, 3.0% new resident, 0.5% family/inheritance), TAVT FAQ (O.C.G.A. s. 48-5C-1), and 2026 Motor Vehicle Assessment Manual.',
    },
}

INPUTS = {
    'price': 'Vehicle retail selling price / FMV (USD)',
    'trade_in': 'Dealer trade-in credit (USD)',
}


def snap(x):
    return round(x, 2)


def _tavt(price, manual_value=0, trade_in=0, rebate=0, rate=0.07):
    base = max(price, manual_value)
    taxable = max(0, base - trade_in - rebate)
    return round(taxable * rate, 2)


def points():
    # US model only implements California VLF under heading 5200; Georgia TAVT is not modelled.
    return []


def extra_points():
    pts = []
    # Standard 7.0% purchase (new or used at FMV)
    for v in (10_000, 20_000, 35_000, 50_000):
        c = {'kind': 'vehicle', 'usState': 'GA', 'price': v, 'value': v}
        pts.append(F.pt('ga_tavt_standard', c, v, {'5200': _tavt(v, v, 0, 0, 0.07)}, []))
    # Dealer sale with $5,000 trade-in reduction
    for v in (20_000, 35_000, 50_000):
        c = {'kind': 'vehicle', 'usState': 'GA', 'price': v, 'value': v, 'extra': {'trade_in': 5_000}}
        pts.append(F.pt('ga_tavt_dealer_tradein', c, v, {'5200': _tavt(v, v, 5_000, 0, 0.07)}, []))
    # New Georgia resident 3.0%
    for v in (15_000, 30_000):
        c = {'kind': 'vehicle', 'usState': 'GA', 'price': v, 'value': v, 'extra': {'transfer_type': 'new_resident'}}
        pts.append(F.pt('ga_tavt_new_resident', c, v, {'5200': _tavt(v, v, 0, 0, 0.03)}, []))
    # Family transfer / inheritance 0.5%
    for v in (15_000, 30_000):
        c = {'kind': 'vehicle', 'usState': 'GA', 'price': v, 'value': v, 'extra': {'transfer_type': 'family_transfer'}}
        pts.append(F.pt('ga_tavt_family_transfer', c, v, {'5200': _tavt(v, v, 0, 0, 0.005)}, []))
    return F.number(pts)


run = F.runner(ID, points)
