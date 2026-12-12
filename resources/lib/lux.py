CHANNELS = {'lux': 'TV LUX'}
STREAMS = {'lux': 'https://stream.tvlux.sk/luxtv/luxtv-livestream/playlist.m3u8'}


def resolve(channel):
    if channel not in STREAMS:
        raise ValueError('Neznáma stanica.')
    return STREAMS[channel]
