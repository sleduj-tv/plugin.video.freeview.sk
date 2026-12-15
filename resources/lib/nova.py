import html
import re
import xbmcaddon
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

CHANNELS = {'nova': 'Nova', 'nova_fun': 'Nova Fun', 'nova_lady': 'Nova Lady', 'nova_gold': 'Nova Krimi', 'nova_cinema': 'Nova Cinema', 'nova_action': 'Nova Action', 'nova_tn': 'TN Live'}
SLUGS = {'nova': 'nova-live', 'nova_fun': 'nova-2-live', 'nova_lady': 'nova-lady-live', 'nova_gold': 'nova-gold-live', 'nova_cinema': 'nova-cinema-live', 'nova_action': 'nova-action-live', 'nova_tn': 'ETpdC5paJa8'}
REFERER = 'https://media.cms.nova.cz/'
EMBED_PROXY = 'https://sktv.mxnticek.eu/new/proxy.php?url='

def parse_response(text):
    text = html.unescape(text).replace(r'\/', '/').replace(r'\u0026', '&').replace(r'\u002F', '/').replace(r'\u003d', '=')
    if 'not available in your country' in text.lower():
        raise ValueError('Nova: vysielanie nie je dostupné v tvojej krajine.')
    for match in re.finditer(r'''(?:https?://|//)[^\s"'<>\\]+?\.m3u8(?:\?[^\s"'<>\\]*)?''', text, re.I):
        url = match.group(0)
        if url.startswith('//'):
            url = 'https:' + url
        parsed = urlsplit(url)
        if parsed.scheme in ('http', 'https') and parsed.hostname:
            return url.replace('|', '%7C')
    raise ValueError('Nova: v embed odpovedi sa nenašiel HLS stream.')


def resolve(channel):
    if channel not in SLUGS:
        raise ValueError('Neznáma stanica Nova.')
    base = 'https://mediatn.cms.nova.cz/' if channel == 'nova_tn' else REFERER
    url = base + 'embed/' + SLUGS[channel] + '?autoplay=1'
    headers = {
        'Accept': 'text/html,application/xhtml+xml',
        'User-Agent': 'Mozilla/5.0',
        'Referer': REFERER,
        'Origin': REFERER.rstrip('/'),
    }
    use_proxy = xbmcaddon.Addon().getSettingBool('nova_use_proxy')
    request_url = EMBED_PROXY + quote(url, safe='') if use_proxy else url
    try:
        with urlopen(Request(request_url, headers=headers), timeout=15) as response:
            stream = parse_response(response.read().decode('utf-8', errors='replace'))
    except HTTPError as exc:
        if exc.code == 451:
            raise ValueError('Nova: vysielanie nie je dostupné v tvojej krajine.') from None
        if exc.code in (401, 403):
            raise ValueError('Nova: prístup k vysielaniu bol odmietnutý (HTTP %d).' % exc.code) from None
        if exc.code in (500, 502, 503, 504):
            raise ValueError('Nova: server je momentálne nedostupný (HTTP %d).' % exc.code) from None
        raise
    except (URLError, TimeoutError):
        raise ValueError('Nova: nepodarilo sa pripojiť k serveru.') from None
    if channel != 'nova_tn':
        stream += '|' + urlencode({'Referer': REFERER})
    return stream
