CHANNELS = {'retro': 'Retro Music TV'}
STREAMS = {'retro': 'https://newstream.mediawork.cz/retrotv/smil:retrotv_new.smil/playlist.m3u8'}


def resolve(channel):
    if channel not in STREAMS:
        raise ValueError('Neznáma stanica.')
    return STREAMS[channel]
