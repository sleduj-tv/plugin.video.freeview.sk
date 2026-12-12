# -*- coding: utf-8 -*-
import re
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

CHANNELS = {
    'nova': 'Nova',
    'nova_fun': 'Nova Fun',
    'nova_lady': 'Nova Lady',
    'nova_gold': 'Nova Krimi',
    'nova_cinema': 'Nova Cinema',
    'nova_action': 'Nova Action',
    'nova_tn_live': 'TN Live',
}

EMBEDS = {
    'nova': ('https://media.cms.nova.cz/embed/nova-live?autoplay=1', 'https://media.cms.nova.cz/'),
    'nova_fun': ('https://media.cms.nova.cz/embed/nova-2-live?autoplay=1', 'https://media.cms.nova.cz/'),
    'nova_lady': ('https://media.cms.nova.cz/embed/nova-lady-live?autoplay=1', 'https://media.cms.nova.cz/'),
    'nova_gold': ('https://media.cms.nova.cz/embed/nova-gold-live?autoplay=1', 'https://media.cms.nova.cz/'),
    'nova_cinema': ('https://media.cms.nova.cz/embed/nova-cinema-live?autoplay=1', 'https://media.cms.nova.cz/'),
    'nova_action': ('https://media.cms.nova.cz/embed/nova-action-live?autoplay=1', 'https://media.cms.nova.cz/'),
    'nova_tn_live': ('https://mediatn.cms.nova.cz/embed/ETpdC5paJa8?autoplay=1', 'https://mediatn.cms.nova.cz/'),
}

BACKUPS = {
    'nova': 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/nova_avod/playlist/cze.m3u8',
    'nova_cinema': 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/nova_cinema_avod/playlist/cze.m3u8',
    'nova_fun': 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/nova2_avod/playlist/cze.m3u8',
    'nova_action': 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/nova_action_avod/playlist/cze.m3u8',
    'nova_lady': 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/nova_lady_avod/playlist/cze.m3u8',
    'nova_gold': 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/nova_gold_avod/playlist/cze.m3u8',
    'nova_tn_live': 'https://nova-ott-live-mob-tn.ssl.cdn.cra.cz/channels/nova-news/playlist/cze.m3u8',
}

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


def _http_get(url, referer=None, timeout=15):
    headers = {
        'User-Agent': USER_AGENT,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    }
    if referer:
        headers['Referer'] = referer

    req = Request(url, headers=headers)
    with urlopen(req, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or 'utf-8'
        return response.read().decode(charset, errors='replace')


def _extract_m3u8(html):
    if not html:
        return None

    patterns = [
        r'"src"\s*:\s*"([^"]+\.m3u8[^"]*)"',
        r'"hls"\s*:\s*"([^"]+\.m3u8[^"]*)"',
        r'"playlist"\s*:\s*"([^"]+\.m3u8[^"]*)"',
        r'https?:\/\/[^"\']+\.m3u8[^"\']*',
        r'\/\/[^"\']+\.m3u8[^"\']*',
    ]

    for pattern in patterns:
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            url = match.group(1) if match.groups() else match.group(0)
            url = url.replace('\\/', '/').strip()
            if url.startswith('//'):
                url = 'https:' + url
            return url
    return None


def _is_geoblocked(text):
    if not text:
        return False

    lowered = text.lower()
    phrases = (
        'not available in your country',
        'not available in this country',
        'not available in your region',
        'toto video nie je dostupné vo vašej krajine',
        'tento obsah nie je dostupný vo vašej krajine',
        'tento obsah nie je vo vašej krajine dostupný',
        'video nie je dostupné vo vašej krajine',
        'licenč',
        'licenc',
        'geoblock',
        'geo block',
    )
    return any(p in lowered for p in phrases)


def _fallback_url(channel):
    url = BACKUPS.get(channel)
    if not url:
        raise ValueError('Nova: záložný stream nie je definovaný.')
    return url


def resolve(channel):
    if channel not in CHANNELS:
        raise ValueError('Nova: neznáma stanica.')

    embed_url, referer = EMBEDS[channel]

    try:
        html = _http_get(embed_url, referer=referer)

        if _is_geoblocked(html):
            return _fallback_url(channel)

        stream = _extract_m3u8(html)
        if stream:
            return stream.replace('|', '%7C')

        # ak embed stránka nevráti stream, ale zároveň nehlási geoblokáciu
        # skús ešte fallback
        return _fallback_url(channel)

    except HTTPError as exc:
        # ak hlavný zdroj explicitne odmietne prístup / geoblok
        if exc.code in (401, 403, 404, 451):
            return _fallback_url(channel)
        raise ValueError('Nova: HTTP chyba %d.' % exc.code)

    except URLError as exc:
        # technická chyba hlavného zdroja -> fallback
        try:
            return _fallback_url(channel)
        except Exception:
            reason = getattr(exc, 'reason', exc)
            raise ValueError('Nova: sieťová chyba (%s).' % reason)

    except Exception:
        # posledný pokus: fallback
        try:
            return _fallback_url(channel)
        except Exception:
            raise ValueError('Nova: nepodarilo sa získať stream.')
