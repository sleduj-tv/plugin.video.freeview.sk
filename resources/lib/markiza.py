import html
import re
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError

CHANNELS = {'markiza': 'Markíza', 'markiza_doma': 'Doma', 'markiza_dajto': 'Dajto', 'markiza_krimi': 'Markíza Krimi', 'markiza_klasik': 'Markíza Klasik', 'markiza_tn': 'Markíza TN Live'}
SLUGS = {'markiza': 'markiza-live', 'markiza_doma': 'doma-live', 'markiza_dajto': 'dajto-live', 'markiza_krimi': 'krimi-live', 'markiza_klasik': 'klasik-live', 'markiza_tn': 'BQeGg0uPHJP'}
REFERER = 'https://media.cms.markiza.sk/'


def parse_response(text):
    text = html.unescape(text).replace(r'\/', '/').replace(r'\u0026', '&').replace(r'\u002F', '/').replace(r'\u003d', '=')
    if 'not available in your country' in text.lower():
        raise ValueError('Markíza: vysielanie nie je dostupné v tvojej krajine.')
    for match in re.finditer(r'''(?:https?://|//)[^\s"'<>\\]+?\.m3u8(?:\?[^\s"'<>\\]*)?''', text, re.I):
        url = match.group(0)
        if url.startswith('//'):
            url = 'https:' + url
        parsed = urlsplit(url)
        if parsed.scheme in ('http', 'https') and parsed.hostname:
            return url.replace('|', '%7C')
    raise ValueError('Markíza: v embed odpovedi sa nenašiel HLS stream.')


def resolve(channel):
    if channel not in SLUGS:
        raise ValueError('Neznáma stanica Markíza.')
    base = REFERER
    url = base + 'embed/' + SLUGS[channel] + '?autoplay=any'
    try:
        with urlopen(Request(url, headers={'Accept': 'text/html,application/xhtml+xml', 'User-Agent': 'Mozilla/5.0'}), timeout=15) as response:
            stream = parse_response(response.read().decode('utf-8', errors='replace'))
    except HTTPError as exc:
        if exc.code in (401, 403, 451):
            raise ValueError('Markíza: prístup k vysielaniu bol odmietnutý (HTTP %d).' % exc.code) from None
        raise
    stream += '|' + urlencode({'Referer': REFERER})
    return stream
