"""Public, unauthenticated SWEET.TV catalogue and HLS playback."""
import json
import os
import time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import xml.etree.ElementTree as ET

REGION = 'sk-sk'
LANG = 'sk'
BASE = 'https://sweet.tv/webapi/v2/public/sk-sk/free-tv/'

def configure(value):
    global REGION, LANG, BASE
    region = 'cz-cs' if str(value) in ('1', 'cz-cs') else 'sk-sk'
    if region != REGION:
        CHANNELS.clear(); LOGOS.clear(); NOW.clear()
    REGION = region
    LANG = 'cs' if region == 'cz-cs' else 'sk'
    BASE = 'https://sweet.tv/webapi/v2/public/' + REGION + '/free-tv/'

PLAY = 'https://api.sweet.tv/TvService/OpenStream.json'
CHANNELS = {}
LOGOS = {}
NOW = {}
CACHE_SECONDS = 3600

def request(url, payload=None):
    endpoint = urlsplit(url).path.rsplit('/', 1)[-1]
    headers = {'Accept': 'application/json', 'User-Agent': 'Telkuj.sk/1.0.10 (Kodi)', 'Accept-Language': 'cs-CZ,cs;q=0.9' if LANG == 'cs' else 'sk-SK,sk;q=0.9'}
    if url.startswith(BASE):
        headers['Referer'] = 'https://sweet.tv/' + REGION + '/free-tv'
    body = None
    if payload is not None:
        body = json.dumps(payload).encode('utf-8')
        headers['Content-Type'] = 'application/json'
    try:
        with urlopen(Request(url, data=body, headers=headers), timeout=15) as response:
            return json.load(response)
    except HTTPError as exc:
        raise ValueError(f'SWEET.TV {endpoint}: HTTP {exc.code}') from None
    except (URLError, TimeoutError) as exc:
        raise ValueError(f'SWEET.TV {endpoint}: chyba pripojenia ({type(exc).__name__})') from None
    except (ValueError, UnicodeError):
        raise ValueError(f'SWEET.TV {endpoint}: neplatná JSON odpoveď') from None

def valid_url(value):
    if not isinstance(value, str):
        return False
    p = urlsplit(value)
    return p.scheme in ('https', 'http') and bool(p.hostname) and not p.username and not p.password

def parse_catalogue(data):
    rows = data['channelList']['channels']
    result = {}
    for row in rows:
        if row.get('available_without_auth') is not True or row.get('route') != 'free_channel':
            continue
        ident = row.get('id')
        name = row.get('name')
        if not isinstance(ident, int) or ident <= 0 or not isinstance(name, str) or not name.strip():
            continue
        logo = row.get('icon_v2_url') or row.get('icon_small_url') or ''
        result['sweet_' + str(ident)] = {'name': name.replace('\n', ' ').replace('\r', ' ').strip(), 'logo': logo if valid_url(logo) else '', 'now': row.get('epg_now') or ''}
    if not result:
        raise ValueError('SWEET.TV: zoznam bezplatných staníc je prázdny.')
    return result

def load(profile, force=False):
    os.makedirs(profile, exist_ok=True)
    path = os.path.join(profile, 'sweet_catalogue_' + REGION + '.json')
    cached = None
    try:
        with open(path, encoding='utf-8') as f:
            cached = json.load(f)
        fresh = time.time() - os.path.getmtime(path) < CACHE_SECONDS
    except (OSError, ValueError):
        fresh = False
    if force or not fresh or not cached:
        try:
            rows = parse_catalogue(request(BASE + 'root/bootstrap'))
        except Exception:
            if not cached or force:
                raise
            rows = cached
        else:
            with open(path + '.tmp', 'w', encoding='utf-8') as f:
                json.dump(rows, f, ensure_ascii=False)
            os.replace(path + '.tmp', path)
    else:
        rows = cached
    CHANNELS.clear(); LOGOS.clear(); NOW.clear()
    for key, row in rows.items():
        CHANNELS[key] = row['name']; LOGOS[key] = row['logo']; NOW[key] = row['now']
    return CHANNELS

def resolve(channel):
    if channel not in CHANNELS:
        raise ValueError('SWEET.TV: neznáma alebo nedostupná bezplatná stanica.')
    data = request(PLAY, {'channel_id': int(channel[6:]), 'multistream': True, 'uuid': '', 'accept_scheme': ['HTTP_HLS']})
    if data.get('result') != 'OK' or data.get('scheme') != 'HTTP_HLS':
        raise ValueError('SWEET.TV: vysielanie nie je dostupné.')
    url = data.get('url')
    if not valid_url(url) or not urlsplit(url).path.lower().endswith('.m3u8'):
        raise ValueError('SWEET.TV: API nevrátilo platnú HLS adresu.')
    return url.replace('|', '%7C'), 'application/vnd.apple.mpegurl'

def parse_epg(data, allowed):
    for row in data.get('channels', []):
        key = 'sweet_' + str(row.get('channel_id'))
        if key not in allowed:
            continue
        for p in row.get('programs', []):
            try:
                start = datetime.fromtimestamp(int(p['time_start']), timezone.utc)
                stop = datetime.fromtimestamp(int(p['time_stop']), timezone.utc)
                title = p['text']
                if stop <= start or not isinstance(title, str) or not title.strip():
                    continue
            except (KeyError, ValueError, TypeError, OverflowError, OSError):
                continue
            node = ET.Element('programme', channel=key, start=start.strftime('%Y%m%d%H%M%S +0000'), stop=stop.strftime('%Y%m%d%H%M%S +0000'))
            ET.SubElement(node, 'title', lang=LANG).text = title
            yield node

def daily_url(channel, day):
    # The bootstrap advertises this template; channel ID and full_date
    # are inferred from the supplied selectedChannelPayload.
    return 'https://staticeu.sweet.tv/tv/epg/v3/{}/{}/{}.json'.format(
        channel[6:], day, LANG)


def parse_daily(data, key, day):
    # Accept only explicitly identified programme arrays and known time fields.
    if isinstance(data, list):
        rows = data
    elif isinstance(data, dict):
        if 'channels' in data:
            return list(parse_epg(data, {key}))
        if data.get('channel_id') is not None and str(data['channel_id']) != key[6:]:
            return []
        rows = data.get('programs') or data.get('epg') or data.get('items') or data.get('epgItems') or data.get(day) or []
        if isinstance(rows, dict):
            rows = rows.get(day, [])
    else:
        return []
    if not isinstance(rows, list):
        return []
    return list(parse_epg({'channels': [{'channel_id': int(key[6:]), 'programs': [p for p in rows if isinstance(p, dict)]}]}, {key}))


def programmes():
    keys = list(CHANNELS)
    day = datetime.now().strftime('%d-%m-%Y')
    if not keys:
        return
    def daily(key):
        try:
            return parse_daily(request(daily_url(key, day)), key, day)
        except (ValueError, KeyError, TypeError):
            return []
    # Probe one channel first: avoid dozens of requests if the static
    # endpoint is unavailable or uses an unknown response schema.
    first = daily(keys[0])
    missing = []
    if first:
        yield from first
        with ThreadPoolExecutor(max_workers=4) as pool:
            for key, rows in zip(keys[1:], pool.map(daily, keys[1:])):
                if rows:
                    yield from rows
                else:
                    missing.append(key)
    else:
        missing = keys
    for i in range(0, len(missing), 15):
        batch = missing[i:i+15]
        query = urlencode({'channel_ids': ','.join(k[6:] for k in batch), 'date': day}, safe=',')
        yield from parse_epg(request(BASE + 'epg-now?' + query), set(batch))
