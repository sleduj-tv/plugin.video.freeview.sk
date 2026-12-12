from urllib.parse import urlencode

CHANNELS = {'joj': 'JOJ', 'plus': 'JOJ Plus', 'wau': 'JOJ Krimi', 'joj_news': 'JOJ 24', 'family': 'JOJ Family', 'jojko': 'JOJko', 'cs_mystery': 'CS Mystery'}
QUALITIES = ('1080', '720', '404')
REFERER = 'https://media.joj.sk/'


def resolve(channel, quality_index='0'):
    if channel not in CHANNELS:
        raise ValueError('Neznáma stanica JOJ.')
    quality = {'0': '1080', '1': '720', '2': '404'}.get(str(quality_index), '1080')
    url = 'https://live.cdn.joj.sk/live/andromeda/{}-{}.m3u8'.format(channel, quality)
    return url + '|' + urlencode({'Referer': REFERER})
