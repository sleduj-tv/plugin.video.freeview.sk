"""Integration point for the public SWEET.TV FAST catalogue.
No API endpoint or channel identifiers have been verified yet.
Populate CHANNELS with unique sweet_ IDs when the provider is integrated.
"""
CHANNELS = {}


def resolve(channel):
    raise ValueError('SWEET.TV: zdroj zatiaľ nie je nakonfigurovaný.')
