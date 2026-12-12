CHANNELS = {'ocko': 'Óčko', 'ocko_star': 'Óčko Star', 'ocko_expres': 'Óčko Expres'}
SLUGS = {'ocko': 'ocko', 'ocko_star': 'ocko_gold', 'ocko_expres': 'ocko_expres'}
BASE = 'https://ocko-live.ssl.cdn.cra.cz/channels/'


def resolve(channel):
    if channel not in SLUGS:
        raise ValueError('Neznáma stanica Óčko.')
    return BASE + SLUGS[channel] + '/playlist.m3u8'
