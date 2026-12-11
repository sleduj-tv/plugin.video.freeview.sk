import json
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError

CHANNELS = {'prima': 'Prima', 'prima_cool': 'Prima Cool', 'prima_zoom': 'Prima Zoom', 'prima_love': 'Prima Love', 'prima_max': 'Prima Max', 'prima_krimi': 'Prima Krimi', 'prima_news': 'CNN Prima NEWS', 'prima_star': 'Prima Star', 'prima_show': 'Prima Show'}
PRODUCTS = {'prima': 'id-p111013', 'prima_cool': 'id-p111014', 'prima_zoom': 'id-p111015', 'prima_love': 'id-p111016', 'prima_max': 'id-p111017', 'prima_krimi': 'id-p432829', 'prima_news': 'id-p650443', 'prima_star': 'id-p846043', 'prima_show': 'id-p899572'}
ENDPOINT = 'https://api.play-backend.iprima.cz/api/v1/products/'


def parse_response(data):
    if not isinstance(data, dict) or data.get('error') or data.get('isBlocked'):
        raise ValueError('Prima: API odmietlo vysielanie.')
    candidates = []
    for item in data.get('streamInfos') or []:
        if not isinstance(item, dict) or item.get('drm') or item.get('isBlocked'):
            continue
        url = item.get('url')
        if not isinstance(url, str):
            continue
        parsed = urlsplit(url)
        if parsed.scheme not in ('http', 'https') or not parsed.hostname:
            continue
        path = parsed.path.lower()
        if not path.endswith('.m3u8'):
            continue
        quality = str(item.get('quality', '')).lower()
        score = 2 if 'hd.m3u8' in path or quality in ('hd', '1080p', '720p') else (0 if 'lq.m3u8' in path else 1)
        candidates.append((score, url))
    if not candidates:
        raise ValueError('Prima: dostupny HLS stream sa nenasiel.')
    return max(candidates, key=lambda x: x[0])[1].replace('|', '%7C')


def resolve(channel):
    if channel not in PRODUCTS:
        raise ValueError('Neznama stanica Prima.')
    url = ENDPOINT + PRODUCTS[channel] + '/play'
    try:
        with urlopen(Request(url, headers={'Accept': 'application/json'}), timeout=15) as response:
            return parse_response(json.load(response))
    except HTTPError as exc:
        if exc.code in (401, 403, 451):
            raise ValueError('Prima: pristup k vysielaniu bol odmietnuty (HTTP %d).' % exc.code) from None
        raise
