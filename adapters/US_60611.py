"""United States (Iowa): Iowa Department of Revenue Sales Tax Rate Lookup (TaxMapper, 2026).

Official calculator page:
  https://tax-mapper.iowa.gov/TaxMapper/SalesTaxRate

Live API flow (from /Scripts/lost.js on tax-mapper.iowa.gov):
  1. GET https://tax-mapper.iowa.gov/TaxMapper/GetUrl?keys=["apiBaseUrl","geoServiceUrl","schoolServiceUrl","emsServiceUrl"]
     -> returns apiBaseUrl (ArcGIS FeatureServer:
        https://geoservices.iowa.gov/arcgis/rest/services/revenue/SalesTaxRates/FeatureServer/)
  2. Layer 0 (tax_rate_state_sales): spatial point query in WKID 4326 -> state sales tax rate (0.06 = 6.00%).
  3. Layer 1 (tax_rate_local_option): spatial point query in WKID 4326 -> local option sales tax (LOST) rate
     (0.00 in unincorporated Johnson County, IA; 0.01 = 1.00% in Des Moines / Polk County, IA).
  4. Total sales tax = round(amount * (state_rate + local_rate), 2), matching lost.js lines 196-203.
"""
import json
import os
import sys
import urllib.parse

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from adapters._base import cached
import net

ID = 'US_60611'
URL = 'https://tax-mapper.iowa.gov/TaxMapper/SalesTaxRate'
GET_URL_ENDPOINT = (
    'https://tax-mapper.iowa.gov/TaxMapper/GetUrl?'
    + urllib.parse.urlencode({'keys': '["apiBaseUrl","geoServiceUrl","schoolServiceUrl","emsServiceUrl"]'})
)

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Iowa State and Local Option Sales Tax (TaxMapper, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'USD',
    'headings': {'5112': 'Iowa state and local option sales tax (USD)'},
    'families': [
        {
            'name': 'johnson_county_uninc_ia',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'other',
                'region': 'IA',
                'lon': -91.68,
                'lat': 41.55,
                'record': {
                    'id': 'p1',
                    'salesTaxState': 'IA',
                    'localRateBp': 0,
                    'exemption': '',
                    'usOrdinaryTaxableRetail': True,
                },
            },
        },
        {
            'name': 'des_moines_polk_ia',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'other',
                'region': 'IA',
                'lon': -93.625,
                'lat': 41.5868,
                'record': {
                    'id': 'p1',
                    'salesTaxState': 'IA',
                    'localRateBp': 100,
                    'exemption': '',
                    'usOrdinaryTaxableRetail': True,
                },
            },
        },
    ],
    'range': [100, 100000],
    'step': 1,
    'edges': [100, 1000, 10000, 50000],
    'notes': (
        'Live ArcGIS FeatureServer API used by Iowa DOR TaxMapper SalesTaxRate (lost.js): '
        'queries layer 0 (state sales tax, 6%) and layer 1 (local option sales tax, LOST) for WGS84 coordinates '
        'in unincorporated Johnson County (0% LOST, 6% total) and Des Moines / Polk County (1% LOST, 7% total).'
    ),
}

INPUTS = {
    'lblTaxAmount': 'price',
    'geometry (lon, lat)': 'region + record.salesTaxState + record.localRateBp',
}


def snap(x):
    return max(1, int(round(x)))


def _get_api_base_url():
    def _fetch():
        st, body = net.fetch(GET_URL_ENDPOINT)
        if st != 200:
            raise RuntimeError(f'GetUrl returned HTTP {st}')
        return body

    def _parse(b):
        data = json.loads(b.decode('utf-8'))
        if isinstance(data, list) and data and 'apiBaseUrl' in data[0]:
            return {'apiBaseUrl': data[0]['apiBaseUrl']}
        if isinstance(data, dict) and 'apiBaseUrl' in data:
            return {'apiBaseUrl': data['apiBaseUrl']}
        raise RuntimeError(f'Unexpected GetUrl payload: {data!r}')

    res = cached(ID, {'kind': 'get_url', 'endpoint': GET_URL_ENDPOINT}, _fetch, _parse)
    return res['outputs']['apiBaseUrl']


def _query_layer(base_url, layer_id, lon, lat):
    params = urllib.parse.urlencode({
        'where': 'enddate IS NULL',
        'geometry': f'{lon},{lat}',
        'geometryType': 'esriGeometryPoint',
        'inSR': '4326',
        'spatialRel': 'esriSpatialRelIntersects',
        'outFields': 'name,taxtype,taxrate,startdate,enddate',
        'returnGeometry': 'false',
        'f': 'json',
    })
    url = f'{base_url.rstrip("/")}/{layer_id}/query?{params}'
    st, body = net.fetch(url)
    if st != 200:
        raise RuntimeError(f'ArcGIS layer {layer_id} returned HTTP {st}')
    return json.loads(body.decode('utf-8'))


def _lookup_rates(lon, lat):
    def _fetch():
        base = _get_api_base_url()
        state_json = _query_layer(base, 0, lon, lat)
        local_json = _query_layer(base, 1, lon, lat)
        payload = {
            'lon': lon,
            'lat': lat,
            'state': state_json,
            'local': local_json,
        }
        return json.dumps(payload, sort_keys=True).encode('utf-8')

    def _parse(b):
        data = json.loads(b.decode('utf-8'))
        s_feats = data.get('state', {}).get('features') or []
        if not s_feats:
            raise RuntimeError('No state sales tax feature returned by ArcGIS layer 0')
        state_rate = float(s_feats[0]['attributes']['taxrate'])
        l_feats = data.get('local', {}).get('features') or []
        local_rate = 0.0
        if l_feats:
            r = float(l_feats[0]['attributes'].get('taxrate') or 0.0)
            if r > 0:
                local_rate = r
        return {'state_rate': state_rate, 'local_rate': local_rate}

    return cached(ID, {'kind': 'rate_lookup', 'lon': lon, 'lat': lat}, _fetch, _parse)


def run(case):
    price = float(case.get('price', 0))
    lon = float(case.get('lon', -91.68))
    lat = float(case.get('lat', 41.55))
    res = _lookup_rates(lon, lat)
    total_rate = res['outputs']['state_rate'] + res['outputs']['local_rate']
    tax = round(price * total_rate, 2)
    return {'outputs': {'5112': tax}, 'raw_file': res['raw_file']}
