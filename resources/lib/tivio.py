CHANNELS = {'ballcasterz': 'Ballcasterz', 'dvtv_extra': 'DVTV Extra'}
STREAMS = {'ballcasterz': 'https://antik.streaming.tivio.studio/channels/yXDwkH0CbFfkhU7ZnHlT/index.m3u8',
 'dvtv_extra': 'https://antik.streaming.tivio.studio/channels/IxLi19VRasgu94bIaXbH/index.m3u8'}


def resolve(channel):
    if channel not in STREAMS:
        raise ValueError('Neznáma stanica.')
    return STREAMS[channel]
