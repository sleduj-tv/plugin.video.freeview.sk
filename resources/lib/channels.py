from resources.lib import ct, joj, stvr, ta3, nova, markiza, prima, ocko

CHANNELS = dict(ct.CHANNELS)
CHANNELS.update(joj.CHANNELS)
CHANNELS.update(stvr.CHANNELS)
CHANNELS.update(ta3.CHANNELS)
CHANNELS.update(nova.CHANNELS)
CHANNELS.update(markiza.CHANNELS)
CHANNELS.update(prima.CHANNELS)
CHANNELS.update(ocko.CHANNELS)


def group(channel):
    if channel in ocko.CHANNELS:
        return 'Óčko'
    if channel in prima.CHANNELS:
        return 'Prima'
    if channel in markiza.CHANNELS:
        return 'Markiza'
    if channel in nova.CHANNELS:
        return 'Nova'
    if channel in ta3.CHANNELS:
        return 'TA3'
    return 'Česká televize' if channel in ct.CHANNELS else ('STVR' if channel in stvr.CHANNELS else 'JOJ Group')


def resolve(channel, joj_quality='0', stvr_format='0'):
    if channel in ct.CHANNELS:
        return ct.resolve(channel), 'video/mpeg'
    if channel in joj.CHANNELS:
        return joj.resolve(channel, joj_quality), 'application/vnd.apple.mpegurl'
    if channel in stvr.CHANNELS:
        return stvr.resolve(channel, stvr_format)
    if channel in ta3.CHANNELS:
        return ta3.resolve(channel), 'application/vnd.apple.mpegurl'
    if channel in nova.CHANNELS:
        return nova.resolve(channel), 'application/vnd.apple.mpegurl'
    if channel in markiza.CHANNELS:
        return markiza.resolve(channel), 'application/vnd.apple.mpegurl'
    if channel in prima.CHANNELS:
        return prima.resolve(channel), 'application/vnd.apple.mpegurl'
    if channel in ocko.CHANNELS:
        return ocko.resolve(channel), 'application/vnd.apple.mpegurl'
    raise ValueError('Neznáma stanica.')
