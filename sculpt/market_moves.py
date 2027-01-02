"""Hephaestus strikes the iron three times and looks at it. Ptah stands as he always has, and his scales swing a little. Everything else here stands still."""
from rig import *
STILL = dict(idle=(1., 2, lambda t: {}))
def work(t):   # a blow lands at .55, 1.45 and 2.35 seconds: scripts/terraces.gd throws the sparks then
    if t < 2.7: u = t % .9; a = -.50 * sst(0, .36, u) * sst(.56, .44, u) + .42 * sst(.44, .55, u) * sst(.90, .62, u); return dict(ArmR=(0, a, 0), Chest=(0, .07 * sst(.42, .55, u) * sst(.9, .6, u) - .03 * sst(0, .36, u) * sst(.56, .44, u), 0))
    u = t - 2.7; b = sst(0, .5, u) * sst(1.9, 1.3, u); return dict(Chest=(0, .10 * b, .03 * b), ArmR=(0, .25 * b, 0))
FORGE = dict(idle=(4.6, 30, work))
def scales(t): a = .07 * np.sin(2 * pi * t / 5.); return dict(Beam=(0, a, 0), PanF=(0, -a, 0), PanB=(0, -a, 0))
KIOSK = dict(idle=(5., 12, scales))
ASCLEPIUS = CIPPUS = PARAPET = SCREEN = PIER = PILLAR = BENCH = KERB = STILL
