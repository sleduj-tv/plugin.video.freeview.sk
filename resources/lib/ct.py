import json
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

CHANNELS = {'CH_1': 'ČT1', 'CH_2': 'ČT2', 'CH_24': 'ČT24', 'CH_4': 'ČT sport', 'CH_5': 'ČT :D / ČT art'}
ENDPOINT = 'https://hbbtv.ceskatelevize.cz/modules/videoplayer-v4/services/videodetail.php'

def stream_address(value):
    if isinstance(value, str):
        value = value.strip()
        parsed = urlparse(value)
        if parsed.scheme in ('http', 'https') and parsed.netloc:
            return value
    if isinstance(value, dict):
        if value.get('isBlocked') or value.get('drmOnly') or value.get('error'):
            raise ValueError('Vysielanie je obmedzené alebo chránené.')
        for key in ('url', 'src', 'streamUrl', 'manifestUrl', 'uri'):
            result = stream_address(value.get(key))
            if result:
                return result
    return None

def parse_response(data, channel):
    if data.get('error'):
        raise ValueError('API hlási chybu alebo nedostupné vysielanie.')
    root = data.get('playlist') or {}
    if not isinstance(root, dict):
        root = {}
    items = (data.get('detail') or {}).get('playlist') or []
    candidates = [root] + [item for item in items if isinstance(item, dict) and item.get('videoId') == channel]
    for item in candidates:
        urls = item.get('streamUrls') or {}
        if item.get('isBlocked') or item.get('drmOnly') or urls.get('isBlocked') or urls.get('drmOnly'):
            raise ValueError('Vysielanie je obmedzené alebo chránené.')
    for item in candidates:
        address = stream_address((item.get('streamUrls') or {}).get('main'))
        if address:
            return address
    main = (root.get('streamUrls') or {}).get('main')
    raise ValueError('API nevrátilo dostupný stream. main: ' + type(main).__name__ + '; prázdny: ' + str(not main))

QUALITIES = ('max1080p', 'max720p', 'max540p', 'max360p', 'max180p')


def resolve(channel, quality_index='0'):
    if channel not in CHANNELS:
        raise ValueError('Neznáma stanica')
    index = str(quality_index)
    quality = dict(zip(map(str, range(len(QUALITIES))), QUALITIES)).get(index, QUALITIES[0])
    params = {'id': channel, 'qualities': json.dumps({'LIVE': quality}, separators=(',', ':'))}
    url = ENDPOINT + '?' + urlencode(params, safe='{}:')
    with urlopen(Request(url, headers={'Accept': 'application/json'}), timeout=15) as response:
        data = json.load(response)
    return parse_response(data, channel)
