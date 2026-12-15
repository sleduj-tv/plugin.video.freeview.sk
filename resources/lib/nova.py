import html
import re
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
@@ -10,20 +8,6 @@
SLUGS = {'nova': 'nova-live', 'nova_fun': 'nova-2-live', 'nova_lady': 'nova-lady-live', 'nova_gold': 'nova-gold-live', 'nova_cinema': 'nova-cinema-live', 'nova_action': 'nova-action-live', 'nova_tn': 'ETpdC5paJa8'}
REFERER = 'https://media.cms.nova.cz/'

def parse_response(text):
    text = html.unescape(text).replace(r'\/', '/').replace(r'\u0026', '&').replace(r'\u002F', '/').replace(r'\u003d', '=')
    if 'not available in your country' in text.lower():
@@ -43,14 +27,11 @@ def resolve(channel):
        raise ValueError('Neznáma stanica Nova.')
    base = 'https://mediatn.cms.nova.cz/' if channel == 'nova_tn' else REFERER
    url = base + 'embed/' + SLUGS[channel] + '?autoplay=1'

    headers = {
        'Accept': 'text/html,application/xhtml+xml',
        'User-Agent': 'Mozilla/5.0',
        'Referer': REFERER,
        'Origin': REFERER.rstrip('/'),
    }
    try:
        with urlopen(Request(url, headers=headers), timeout=15) as response:
@@ -66,5 +47,5 @@ def resolve(channel):
    except (URLError, TimeoutError):
        raise ValueError('Nova: nepodarilo sa pripojiť k serveru.') from None
    if channel != 'nova_tn':
        stream += '|' + urlencode({'Referer': REFERER})
    return stream
