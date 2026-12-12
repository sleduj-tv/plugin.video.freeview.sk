import html
import ipaddress
import random
import re
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

CHANNELS = {'nova': 'Nova', 'nova_fun': 'Nova Fun', 'nova_lady': 'Nova Lady', 'nova_gold': 'Nova Krimi', 'nova_cinema': 'Nova Cinema', 'nova_action': 'Nova Action', 'nova_tn': 'TN Live'}
SLUGS = {'nova': 'nova-live', 'nova_fun': 'nova-2-live', 'nova_lady': 'nova-lady-live', 'nova_gold': 'nova-gold-live', 'nova_cinema': 'nova-cinema-live', 'nova_action': 'nova-action-live', 'nova_tn': 'ETpdC5paJa8'}
REFERER = 'https://media.cms.nova.cz/'


# Backup URLs supplied by the user. Use only where distribution is authorized.
BACKUP_SLUGS = {
    'nova': 'nova_avod',
    'nova_fun': 'nova_2_avod',
    'nova_lady': 'nova_lady_avod',
    'nova_gold': 'nova_gold_avod',
    'nova_cinema': 'nova_cinema_avod',
    'nova_action': 'nova_action_avod',
    'nova_tn': 'nova-news',
}
BACKUP_BASE = 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/'

# Rozsahy IP adries (T-Mobile, Vodafone, O2 CZ) pre hlavicku X-Forwarded-For
RANGES = [
    '212.65.192.0/18', '213.210.128.0/18', '37.48.0.0/18', '62.168.0.0/18',      # T-Mobile
    '141.170.128.0/18', '178.77.192.0/18', '213.192.0.0/18', '213.220.192.0/18',  # Vodafone
    '83.208.64.0/18', '88.83.160.0/19', '90.176.64.0/18', '85.193.0.0/18',        # O2
]


def genip():
    net = ipaddress.IPv4Network(random.choice(RANGES))
    # nahodna hostitelska adresa bez vytvarania zoznamu vsetkych IP
    return str(net.network_address + random.randint(1, net.num_addresses - 2))


def backup_url(channel):
    return BACKUP_BASE + BACKUP_SLUGS[channel] + '/playlist/cze.m3u8'


class RegionUnavailable(ValueError):
    pass


def parse_response(text):
    text = html.unescape(text).replace(r'\/', '/').replace(r'\u0026', '&').replace(r'\u002F', '/').replace(r'\u003d', '=')
    if 'not available in your country' in text.lower():
        raise RegionUnavailable('Nova: vysielanie nie je dostupné v tvojej krajine.')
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
        'X-Forwarded-For': genip(),
    }
    try:
        with urlopen(Request(url, headers=headers), timeout=15) as response:
            stream = parse_response(response.read().decode('utf-8', errors='replace'))
    except RegionUnavailable:
        stream = backup_url(channel)
    except HTTPError as exc:
        if exc.code == 451:
            stream = backup_url(channel)
        elif exc.code in (401, 403):
            raise ValueError('Nova: prístup k vysielaniu bol odmietnutý (HTTP %d).' % exc.code) from None
        elif exc.code in (500, 502, 503, 504):
            stream = backup_url(channel)
        else:
            raise
    except (URLError, TimeoutError):
        stream = backup_url(channel)
    if channel != 'nova_tn':
        stream += '|' + urlencode({'Referer': REFERER, 'X-Forwarded-For': headers['X-Forwarded-For']})
    return stream
