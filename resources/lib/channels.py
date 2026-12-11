from resources.lib import ct, joj

CHANNELS = dict(ct.CHANNELS)
CHANNELS.update(joj.CHANNELS)


def group(channel):
    return 'Česká televize' if channel in ct.CHANNELS else 'JOJ Group'


def resolve(channel, joj_quality='0'):
    if channel in ct.CHANNELS:
        return ct.resolve(channel), 'video/mpeg'
    if channel in joj.CHANNELS:
        return joj.resolve(channel, joj_quality), 'application/vnd.apple.mpegurl'
    raise ValueError('Neznáma stanica.')
