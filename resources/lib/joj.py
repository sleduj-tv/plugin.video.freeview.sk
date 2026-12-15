import json
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

CHANNELS = {'joj': 'JOJ', 'plus': 'JOJ Plus', 'wau': 'JOJ Krimi', 'joj_news': 'JOJ 24', 'family': 'JOJ Family', 'jojko': 'JOJko', 'cs_mystery': 'CS Mystery'}
QUALITIES = ('1080', '720', '404')
REFERER = 'https://media.joj.sk/'


NEW_IDS = {
    'joj': 'LYyAwEjjqmj8kMY23Lqw',
    'plus': '60K9GwR6CLApIHVyNYOj',
    'wau': '0D9v2CuujVAlLJJTyLWd',
    'joj_news': '7tl6We5FhLyCfZcmSG6F',
}
SOURCE_API = 'https://europe-west3-tivio-production.cloudfunctions.net/getSourceUrl'
RESOLUTIONS = {'0': '1920x1080', '1': '1280x720', '2': '720x404'}


def uses_new_source(channel, source_index):
    return str(source_index) == '1' and channel in NEW_IDS


def _source_url(value):
    # Accept an HTTPS HLS URL in the callable response, without logging tokens.
    if isinstance(value, str):
        parsed = urlsplit(value)
        if parsed.scheme == 'https' and parsed.netloc and parsed.path.lower().endswith('.m3u8'):
            return value
    elif isinstance(value, dict):
        for key in ('url', 'sourceUrl', 'source', 'data', 'result'):
            if key in value:
                url = _source_url(value[key])
                if url:
                    return url
        for key, child in value.items():
            if key not in ('url', 'sourceUrl', 'source', 'data', 'result'):
                url = _source_url(child)
                if url:
                    return url
    elif isinstance(value, list):
        for child in value:
            url = _source_url(child)
            if url:
                return url
    return None


def resolve_new(channel):
    payload = {'data': {'capabilities': [{'codec': 'h264', 'protocol': 'hls', 'encryption': 'none'}],
                        'deviceId': '', 'documentType': 'tvChannel',
                        'id': NEW_IDS[channel], 'sourceHistory': []}}
    request = Request(SOURCE_API, data=json.dumps(payload).encode('utf-8'),
                      headers={'Content-Type': 'application/json'}, method='POST')
    with urlopen(request, timeout=15) as response:
        result = json.load(response)
    if isinstance(result, dict) and result.get('error'):
        raise ValueError('Nový zdroj JOJ odmietol požiadavku.')
    url = _source_url(result)
    if not url:
        raise ValueError('Nový zdroj JOJ nevrátil platnú HLS adresu.')
    return url


def resolve(channel, quality_index='0', source_index='0'):
    if channel not in CHANNELS:
        raise ValueError('Neznáma stanica JOJ.')
    if uses_new_source(channel, source_index):
        return resolve_new(channel)
    quality = {'0': '1080', '1': '720', '2': '404'}.get(str(quality_index), '1080')
    url = 'https://live.cdn.joj.sk/live/andromeda/{}-{}.m3u8'.format(channel, quality)
    return url + '|' + urlencode({'Referer': REFERER})
