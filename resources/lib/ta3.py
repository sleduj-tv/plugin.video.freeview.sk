import json
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

CHANNELS = {'ta3': 'TA3'}
ENDPOINT = 'https://embed.livebox.cz/ta3_v2/live-source.js'


def parse_response(text):
    match = re.search(r'my\.embedurl\s*=\s*', text)
    if not match:
        raise ValueError('TA3 nevrátila zoznam streamov.')
    try:
        sources, _ = json.JSONDecoder().raw_decode(text[match.end():])
    except ValueError:
        raise ValueError('Nepodarilo sa spracovať odpoveď TA3.')
    if not isinstance(sources, list):
        raise ValueError('Neplatný zoznam streamov TA3.')
    for source in sources:
        url = source.get('src') if isinstance(source, dict) else None
        if not isinstance(url, str):
            continue
        if url.startswith('//'):
            url = 'https:' + url
        parsed = urlsplit(url)
        if parsed.scheme in ('http', 'https') and parsed.hostname and parsed.path.endswith('.m3u8'):
            return url.replace('|', '%7C')
    raise ValueError('TA3 nevrátila dostupný HLS stream.')


def resolve(channel):
    if channel not in CHANNELS:
        raise ValueError('Neznáma stanica TA3.')
    with urlopen(Request(ENDPOINT, headers={'Accept': 'application/javascript, */*'}), timeout=15) as response:
        return parse_response(response.read().decode('utf-8-sig'))
