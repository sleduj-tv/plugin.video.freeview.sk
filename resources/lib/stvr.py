import json
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

CHANNELS = {'stvr_1': 'Jednotka', 'stvr_2': 'Dvojka',
            'stvr_3': 'STVR 24', 'stvr_15': 'STVR Šport'}
ENDPOINT = 'https://www.stvr.sk/json/live5f.json'
FORMATS = {'0': ('application/x-mpegurl', '.m3u8'),
           '1': ('application/dash+xml', '.mpd')}


def parse_response(data, format_index='0'):
    clip = data.get('clip') or {}
    if data.get('error') or clip.get('internet') == 'N' or clip.get('isBlocked'):
        raise ValueError('Vysielanie STVR nie je dostupné.')
    mime, suffix = FORMATS.get(str(format_index), FORMATS['0'])
    for source in clip.get('sources') or []:
        if not isinstance(source, dict):
            continue
        url = source.get('src')
        if not isinstance(url, str):
            continue
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https') or not parsed.netloc:
            continue
        if source.get('type') == mime or (not source.get('type') and parsed.path.endswith(suffix)):
            return url, mime
    raise ValueError('STVR nevrátila stream vo vybranom formáte.')


def resolve(channel, format_index='0'):
    if channel not in CHANNELS:
        raise ValueError('Neznáma stanica STVR.')
    url = ENDPOINT + '?' + urlencode({
        'c': channel.split('_', 1)[1],
        'b': 'msie',
        'p': 'win',
        'v': '11',
        'f': '0',
        'd': '1',
    })
    with urlopen(Request(url, headers={'Accept': 'application/json'}), timeout=15) as response:
        return parse_response(json.load(response), format_index)
