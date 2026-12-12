CHANNELS = {'senzi': 'Senzi'}
STREAMS = {'senzi': 'http://lb.streaming.sk/senzi/stream/playlist.m3u8'}


def resolve(channel):
    if channel not in STREAMS:
        raise ValueError('Neznáma stanica.')
    return STREAMS[channel]
