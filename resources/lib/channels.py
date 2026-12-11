from resources.lib import ct, joj, stvr

CHANNELS = dict(ct.CHANNELS)
CHANNELS.update(joj.CHANNELS)
CHANNELS.update(stvr.CHANNELS)


def group(channel):
    return 'Česká televize' if channel in ct.CHANNELS else ('STVR' if channel in stvr.CHANNELS else 'JOJ Group')


def resolve(channel, joj_quality='0', stvr_format='0'):
    if channel in ct.CHANNELS:
        return ct.resolve(channel), 'video/mpeg'
    if channel in joj.CHANNELS:
        return joj.resolve(channel, joj_quality), 'application/vnd.apple.mpegurl'
    if channel in stvr.CHANNELS:
        return stvr.resolve(channel, stvr_format)
    raise ValueError('Neznáma stanica.')
