CHANNELS = {'vantage_music': 'Vantage Music',
 'vantage_base': 'Vantage Base',
 'vantage_rock': 'Vantage Rock',
 'vantage_classic': 'Vantage Classic',
 'vantage_dance': 'Vantage Dance'}
STREAMS = {'vantage_music': 'https://cdn-de1.lulzy.eu/vmusic_1080/index.m3u8',
 'vantage_base': 'https://cdn-de1.lulzy.eu/vbase_1080/index.m3u8',
 'vantage_rock': 'https://cdn-de1.lulzy.eu/vrock_1080/index.m3u8',
 'vantage_classic': 'https://cdn-de1.lulzy.eu/vclassic_1080/index.m3u8',
 'vantage_dance': 'https://cdn-de1.lulzy.eu/vdance_1080/index.m3u8'}


def resolve(channel):
    if channel not in STREAMS:
        raise ValueError('Neznáma stanica.')
    return STREAMS[channel]
