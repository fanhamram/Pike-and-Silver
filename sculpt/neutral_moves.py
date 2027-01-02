"""How the neutral troopers stand and strike. These are for judging the designs: a stance, a walk and a blow each."""
from troop_moves import *

def act(R, C, W, H, T=.8, step=.34, lift=.16, run_=True): return dict(idle=(2., 15, swayer(R)), walk=(T, 24, marcher(C, T, step, lift)), aim=(.18, 24, ready(R, W)), attack=(.42, 30, blow(W, H, R)), stun=(1.2, 12, dizzy(R)))
WIDE = dict(footL=((.09, 0, .10), .25, 0), footR=((-.09, 0, -.10), -.45, 0))

# ---- draugr: heavy, sunk into himself, the shield hanging low and the sword hauled over his head
DR = dict(WIDE, hip=(0, -.06, 0), hipR=(-.10, .06, 0), chestR=(-.18, .20, 0), headR=(.05, .06, .05), shield=((.30, 1.02, .46), (.35, .0, 1.)), freeL=(.42, 1.05, .20), poleL=(.9, -.7, -.1), hal=((-.56, 1.02, .22), (-.42, .80, .42), (.3, -.5, .8)), rg=0., lg=0., poleR=(-.9, -.6, -.4))
DC = dict(DR, chestR=(-.10, .30, 0), hal=((-.56, .96, .16), (-.30, .35, .88), (0, -.8, .5)))
DW = dict(DR, hip=(0, -.05, -.06), hipR=(-.4, 0, 0), chestR=(-.60, -.04, 0), hal=((-.44, 1.72, .04), (-.15, .75, -.60), (.2, .6, .8)), poleR=(-1., .1, -.2), shield=((.34, 1.06, .42), (.75, .05, .75)))
DH = dict(DR, hip=(.02, -.18, .12), hipR=(.25, .14, 0), chestR=(.45, .42, 0), headR=(.05, .15, 0), hal=((-.16, .98, .54), (.10, -.10, .95), (.35, -.9, 0)), poleR=(-.9, -.2, -.2), shield=((.42, 1.0, .33), (.5, .05, .9)), freeL=(.46, 1.04, .10))
DRAUGR = act(DR, DC, DW, DH, .96, .30, .12)

# ---- dwarf: bow-legged, leaning into his hammer
GR = dict(WIDE, hip=(0, -.03, 0), hipR=(.05, .06, 0), chestR=(.10, .18, 0), headR=(.0, .02, .0), hal=((-.48, 1.10, .24), (-.30, .90, .30), (.2, -.2, 1.)), rg=0., lg=0., poleR=(-.9, -.6, -.4), freeL=(.50, .98, .20), poleL=(.9, -.4, -.4), axL=(.1, .2, 1.))
GC = dict(GR, chestR=(.0, .28, 0), freeL=(.48, .98, .14))
GW = dict(GR, hipR=(-.3, 0, 0), chestR=(-.50, -.06, 0), hal=((-.42, 1.62, .0), (-.12, .8, -.58), (.2, .5, .8)), poleR=(-1., .1, -.2))
GH = dict(GR, hip=(0, -.12, .08), hipR=(.2, .2, 0), chestR=(.40, .46, 0), headR=(.05, .15, 0), hal=((-.10, .92, .50), (.10, -.05, .98), (.2, -.98, 0)), poleR=(-.9, -.2, -.2))
DWARF = act(GR, GC, GW, GH, .56, .22, .12)

# ---- the boar king: shoulders first, the shears held low in one hand
BR = dict(WIDE, hip=(0, -.05, 0), hipR=(.05, .08, 0), chestR=(.05, .22, 0), headR=(.05, .0, .0), hal=((-.60, .98, .28), (-.35, .78, .52), (1., .2, .3)), rg=0., lg=0., poleR=(-.9, -.6, -.4), freeL=(.60, .94, .24), poleL=(.9, -.4, -.4), axL=(.1, .2, 1.))
BC = dict(BR, chestR=(0, .36, 0), freeL=(.58, .94, .18))
BW = dict(BR, hipR=(-.3, 0, 0), chestR=(-.60, -.04, 0), hal=((-.56, 1.50, -.04), (-.30, .70, -.60), (1., .2, 0)), poleR=(-1., .1, -.2))
BH = dict(BR, hip=(0, -.16, .12), hipR=(.25, .2, 0), chestR=(.50, .40, 0), headR=(.10, -.05, 0), hal=((-.14, 1.06, .58), (.30, .06, .95), (1., 0, -.3)), poleR=(-.9, -.1, -.2))
BOAR = act(BR, BC, BW, BH, .84, .36, .16)

# ---- the reborn: upright and in step, as on the cauldron, the trumpet held tall
RR = dict(F0, shield=((.16, 1.08, .40), (.25, .02, 1.)), freeL=(.27, 1.10, .15), poleL=(.9, -.7, -.1), hip=(0, -.03, 0), hipR=(-.10, 0, 0), chestR=(-.15, .0, 0), headR=(0, .0, 0), hal=((-.40, 1.10, .22), (.0, 1., .06), (0, 0, 1.)), rg=0., lg=0., poleR=(-.9, -.6, -.4))
RC = dict(RR, chestR=(-.08, .10, 0), hal=((-.40, 1.10, .20), (.02, .96, .26), (0, 0, 1.)))
RW = dict(RR, hip=(0, -.05, -.05), hipR=(-.4, 0, 0), chestR=(-.60, -.06, 0), hal=((-.36, 1.48, .02), (-.10, .90, -.42), (.1, .3, 1.)), poleR=(-1., .1, -.2), shield=((.20, 1.10, .38), (.70, .05, .75)))
RH = dict(RR, hip=(.02, -.14, .12), hipR=(.25, .10, 0), chestR=(.46, .32, 0), hal=((-.14, 1.06, .46), (.05, .16, .96), (.1, -1., .1)), poleR=(-.9, -.2, -.2), footL=((.06, 0, .30), .05, 0), footR=((-.08, .03, -.30), -.5, .3), shield=((.28, 1.05, .32), (.5, .05, .9)), freeL=(.32, 1.08, .10))
REBORN = act(RR, RC, RW, RH, .64, .36, .18)

# ---- the idol: a post stays straight. It rocks from foot to foot and turns as one piece
IR = dict(footL=((.0, 0, .05), .10, 0), footR=((0, 0, .0), -.10, 0), hip=(0, 0, 0), hipR=(.0, 0, 0), chestR=(.0, 0, 0), headR=(.0, 0, 0), hal=((-.60, .96, .22), (-.20, .96, .14), (.9, .1, -.4)), rg=0., lg=0., poleR=(-.9, -.5, -.5), freeL=(.56, 1.20, .34), poleL=(.9, -.7, -.3), axL=(.0, 1., .15))
IW = dict(IR, hip=(0, .0, -.04), hipR=(-.55, -.08, 0), chestR=(-.55, -.08, 0), headR=(-.55, -.08, 0), hal=((-.50, 1.62, .0), (-.05, .85, -.50), (1., 0, .1)), poleR=(-1., .1, -.2))
IH = dict(IR, hip=(0, -.03, .10), hipR=(.45, .22, 0), chestR=(.45, .22, 0), headR=(.45, .22, 0), hal=((-.24, 1.02, .58), (.20, .0, .98), (.2, -1., 0)), poleR=(-.9, -.1, -.2))
def waddle(t, T=1.0): ph = t / T * 2 * pi; a = .16 * np.sin(ph); s = np.sin(ph); k = dict(IR, hip=(-.05 * s, .03 * abs(s), 0)); r = (.22 * np.cos(ph), .03, a * .55); k.update(hipR=r, chestR=r, headR=r, footL=((0, .10 * max(s, 0), .10 - .16 * np.cos(ph) * -1 - .06), .1, 0), footR=((0, .10 * max(-s, 0), .04 - .16 * np.cos(ph)), -.1, 0)); return k
def still(P): return lambda t: (lambda a: dict(P, hipR=(a, 0, 0), chestR=(a, 0, 0), headR=(a, 0, 0)))(.05 * np.sin(t * pi))
IDOL = dict(act(IR, IR, IW, IH), idle=(2., 15, still(IR)), walk=(1.0, 24, waddle))

# ---- domovoi: bent forward, the oven fork held across him
VR = dict(WIDE, hip=(0, -.02, 0), hipR=(.05, .05, 0), chestR=(.05, .08, 0), headR=(.0, .0, .06), hal=((-.42, 1.20, .30), (.10, .90, .34), (1., 0, -.2)), rg=0., lg=0., poleR=(-.9, -.4, -.4), freeL=(.46, 1.12, .26), poleL=(.9, -.4, -.4), axL=(.1, .2, 1.))
VC = dict(VR, chestR=(.05, .20, 0))
VW = dict(VR, chestR=(-.45, -.05, 0), hipR=(-.2, 0, 0), headR=(-.1, 0, 0), hal=((-.44, 1.24, .08), (.20, .30, .92), (1., 0, -.2)))
VH = dict(VR, hip=(0, -.05, .10), chestR=(.45, .22, 0), hipR=(.2, .1, 0), headR=(.1, .1, 0), hal=((-.22, 1.14, .46), (-.28, .10, .95), (1., 0, .2)))
DOMOVOI = act(VR, VC, VW, VH, .50, .20, .12)

# ---- basajaun: slow, leaning on his crook, one foot round
SR = dict(WIDE, hip=(0, -.05, 0), hipR=(-.05, .05, 0), chestR=(-.08, .14, 0), headR=(.05, .05, .0), hal=((-.56, 1.22, .36), (.03, 1., .04), (.35, 0, 1.)), rg=0., lg=0., poleR=(-.9, -.5, -.5), freeL=(.62, .92, .20), poleL=(.9, -.4, -.4), axL=(.1, .2, 1.))
SC = dict(SR, chestR=(0, .22, 0))
SW = dict(SR, hipR=(-.3, 0, 0), chestR=(-.55, -.04, 0), hal=((-.48, 1.62, .02), (-.15, .80, -.56), (.2, .4, 1.)), poleR=(-1., .1, -.2))
SH = dict(SR, hip=(0, -.14, .12), hipR=(.25, .16, 0), chestR=(.46, .36, 0), headR=(.05, .1, 0), hal=((-.14, 1.06, .56), (.12, .05, .98), (.1, -1., 0)), poleR=(-.9, -.1, -.2))
BASAJAUN = act(SR, SC, SW, SH, 1.0, .34, .14)

# ---- lamia: light on her webbed feet, the comb in one hand
LR = dict(footL=((.0, 0, .08), .20, 0), footR=((0, 0, -.06), -.30, 0), hip=(.02, -.02, 0), hipR=(-.15, 0, .05), chestR=(-.10, .0, -.05), headR=(.05, .0, .08), hal=((-.38, 1.06, .24), (-.12, .98, .12), (.9, .1, .3)), rg=0., lg=0., poleR=(-.9, -.6, -.4), freeL=(.42, 1.00, .16), poleL=(.9, -.4, -.5), axL=(.2, .0, 1.))
LC = dict(LR, chestR=(0, .14, 0))
LW = dict(LR, chestR=(-.60, -.05, 0), hipR=(-.3, 0, 0), hal=((-.34, 1.50, .0), (-.10, .85, -.50), (1., 0, 0)), poleR=(-1., .1, -.2))
LH = dict(LR, hip=(0, -.10, .10), chestR=(.45, .26, 0), hipR=(.2, .1, 0), hal=((-.12, 1.06, .44), (.10, .05, .98), (1., 0, -.1)), poleR=(-.9, -.1, -.2), footL=((.02, 0, .26), .05, 0), footR=((-.04, .03, -.22), -.4, .3))
LAMIA = act(LR, LC, LW, LH, .60, .30, .16)
