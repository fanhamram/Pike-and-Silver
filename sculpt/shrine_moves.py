"""The disc of a shrine turns slowly, by itself. The game makes it quicker as the next troops come."""
from rig import *
CLIPS = dict(idle=(40., 1, lambda t: dict(Disk=(2 * pi * t / 40., 0, 0))))
STILL = dict(idle=(1., 2, lambda t: {}))
