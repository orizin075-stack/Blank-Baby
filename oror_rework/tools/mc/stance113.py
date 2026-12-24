"""stance113.py: (r113, the user: "人型キャラそれぞれもっと個性欲しいです") what tells one from another before the face is seen: how each stands and the small thing each
does now and then (STANCE, written to stances.json and played by client/Stance.java), and how each is built (BUILD, used by figure_bb).

Angles are added to the rig's rest, in radians, as a model part's: an arm's x below zero is forward, the right arm's z above zero outward, the left's below.
A gesture: every so many ticks, for so many ticks, an extra lean of the same kind, and (shake) a part swung so many times."""


def P(**k): return {a: list(v) for a, v in k.items()}
def join(*d):
    o = {}
    for x in d:
        for k, v in x.items(): o[k] = [a + b for a, b in zip(o[k] + [0] * (6 - len(o[k])), list(v) + [0] * (6 - len(v)))] if k in o else list(v)
    return o


HIP_R, HIP_L = P(arm_r=(.28, 0, .62), fore_r=(-.25, 0, -1.35)), P(arm_l=(.28, 0, -.62), fore_l=(-.25, 0, 1.35))
FOLD = P(arm_r=(-.72, 0, .06), fore_r=(-.42, 0, -1.4), arm_l=(-.9, 0, -.06), fore_l=(-.42, 0, 1.4))
CLASP = P(arm_r=(-.46, 0, -.02), fore_r=(-.5, 0, -.78), arm_l=(-.46, 0, .02), fore_l=(-.5, 0, .78))
PRAY = P(arm_r=(-.62, 0, -.05), fore_r=(-1.5, 0, -.62), arm_l=(-.62, 0, .05), fore_l=(-1.5, 0, .62))
BACK = P(arm_r=(.42, 0, .1), fore_r=(.0, 0, -.95), arm_l=(.42, 0, -.1), fore_l=(.0, 0, .95))
CHIN_R = P(arm_r=(-.68, 0, -.08), fore_r=(-1.95, 0, -.5)); CHIN_L = P(arm_l=(-.68, 0, .08), fore_l=(-1.95, 0, .5))
REST_L, REST_R = P(arm_l=(-.62, 0, 0), fore_l=(-.45, 0, 1.3)), P(arm_r=(-.62, 0, 0), fore_r=(-.45, 0, -1.3))        # the forearm across, the other elbow on it
UP_R, UP_L = P(arm_r=(-2.7, 0, .3), fore_r=(-.25, 0, 0)), P(arm_l=(-2.7, 0, -.3), fore_l=(-.25, 0, 0))
HOLD_R, HOLD_L = P(arm_r=(-.42, 0, .05), fore_r=(-.95, 0, 0)), P(arm_l=(-.42, 0, -.05), fore_l=(-.95, 0, 0))              # a thing held before one
WIDE = P(leg_r=(0, 0, .16), leg_l=(0, 0, -.16)); EASY = P(leg_r=(-.12, .12, .05), leg_l=(.08, -.18, -.07), hips=(0, 0, .035), torso=(0, 0, -.06))
SHY = P(leg_r=(0, -.22, -.03), leg_l=(0, .22, .03)); FLOAT = P(root=(0, 0, 0, 0, -3.2, 0), leg_r=(.22, 0, .02), leg_l=(.08, 0, -.02), shin_r=(.35, 0, 0), shin_l=(.55, 0, 0))
SEAT = P(root=(0, 0, 0, 0, -4.5, 0), leg_r=(-1.35, .16, .1), leg_l=(-1.25, -.16, -.1), shin_r=(1.25, 0, 0), shin_l=(.95, 0, 0), torso=(.06, 0, 0))
H = lambda x=0, y=0, z=0: P(head=(x, y, z)); T = lambda x=0, y=0, z=0: P(torso=(x, y, z))
def G(every, length, pose, **shake): return dict(every=every, len=length, pose=pose, shake={k: list(v) for k, v in shake.items()})      # shake: bone=(axis, amount, times)


STANCE = {
    # the people of the realm
    'hanaen': (join(HIP_L, HOLD_R, EASY, H(0, .1, .06)), G(160, 50, P(arm_r=(-.35, 0, 0)), fore_r=(0, .35, 5))),                      # a hand on her hip, the knife ready; chops
    'shirin': (join(WIDE, T(.12), HOLD_R, P(arm_l=(-.3, 0, -.25), fore_l=(-.6, 0, .3)), H(.1)), G(120, 40, P(arm_r=(-1.0, 0, 0)), arm_r=(0, .6, 3))),  # bent to the work; hammers
    'qualia': (join(SHY, T(.1), H(.16, 0, .16), P(arm_l=(-.5, 0, 0), fore_l=(-1.0, 0, .25), arm_r=(-.1, 0, .02))), G(240, 80, H(.3, 0, .1))),              # nods off
    'byakuto': (join(HOLD_L, P(arm_r=(-.5, 0, -.05), fore_r=(-1.2, 0, -.55)), H(.05, -.08, -.05)), G(220, 50, H(.16))),
    'rurika': (join(EASY, HIP_R, P(arm_l=(-.75, 0, -.55), fore_l=(-1.75, 0, -.1)), H(-.08, -.12, -.1)), G(140, 40, P(arm_l=(.2, 0, 0)), fore_l=(2, .4, 4))),                      # shakes a phial at the light
    'grete': (join(WIDE, P(arm_r=(-.2, 0, 1.25), fore_r=(-.1, 0, 2.1), arm_l=(-.2, 0, -1.25), fore_l=(-.1, 0, -2.1)), H(-.08)), G(170, 40, T(0, .0, 0), torso=(1, .25, 2))),   # shows her arms
    'juno': (join(SHY, BACK, H(.08, .1, 0)), G(260, 40, H(.0, -.4, 0))),
    'leohart': (join(EASY, HIP_R, P(arm_l=(-.55, 0, -.02), fore_l=(-1.2, 0, .25)), H(-.05, .22, 0)), G(200, 60, P(arm_r=(-2.4, 0, -.45), fore_r=(-.9, 0, .7), head=(0, -.5, 0)))),  # a hand over the eyes, looks far
    'chiho': (join(P(arm_r=(-.3, 0, .1), fore_r=(-.7, 0, -.2)), HOLD_L, H(.0, 0, .08)), G(200, 50, P(arm_r=(-2.0, 0, 0), fore_r=(-1.0, 0, -.5), head=(-.1, 0, 0)))),   # wipes her brow
    'lyselia': (join(EASY, P(arm_r=(-.6, 0, .1), fore_r=(-1.5, 0, -.2)), REST_L, H(.1, 0, .1)), G(260, 60, H(.1, .3, -.2))),
    'fioretta': (join(T(.24), P(leg_r=(-.1, 0, 0), leg_l=(.1, 0, 0)), P(arm_r=(-1.0, 0, -.1), fore_r=(-.8, 0, -.25), arm_l=(.2, 0, -.05)), H(.12)), G(200, 60, T(.2))),   # bent over the glass
    'shiori': (join(CLASP, H(.1, 0, 0)), G(300, 60, T(.35))),                                                                          # bows
    'sephilia': (join(EASY, P(arm_l=(-.9, 0, -.3), fore_l=(-.9, 0, -.2), arm_r=(-.15, 0, .1)), H(-.05, -.15, .08)), G(240, 60, P(arm_l=(-.9, 0, 0)))),
    'sakuma': (join(WIDE, FOLD, T(-.05), H(.05)), G(260, 40, H(.22), head=(0, .08, 3))),
    'serephia': (join(P(arm_l=(-.5, 0, 0), fore_l=(-1.0, 0, .2), arm_r=(-.6, 0, -.05), fore_r=(-1.3, 0, -.5)), H(.22, .05, 0)), G(220, 60, H(-.2, .2, 0))),
    'orvio': (join(P(arm_l=(-1.0, 0, -.2), fore_l=(-.8, 0, 0), arm_r=(.1, 0, .06)), H(-.1, -.2, 0)), G(260, 70, H(-.2, 0, .0))),
    'phronophoros': (join(FLOAT, P(arm_r=(-.1, 0, .35), arm_l=(-.1, 0, -.35)), H(.08, 0, .1)), G(260, 80, P(arm_r=(-1.2, 0, .1), arm_l=(-1.2, 0, -.1)))),
    'axiom': (join(CHIN_L, REST_R, H(.18, 0, -.06)), G(180, 60, P(arm_l=(-.6, 0, -.2), fore_l=(1.0, 0, 0)), fore_l=(2, .25, 5))),   # writes a figure on the air
    'mangan': (join(FLOAT, PRAY, H(-.1, 0, .08)), G(240, 60, P(arm_r=(-.6, 0, .9), arm_l=(-.6, 0, -.9), fore_r=(1.3, 0, .5), fore_l=(1.3, 0, -.5)))),
    'verinoea': (join(EASY, HIP_R, P(arm_l=(-.9, 0, -.15), fore_l=(-1.1, 0, -.1)), H(-.1, .1, -.05)), G(220, 60, P(arm_l=(-.5, 0, 0)))),
    'metsuen': (join(SHY, CLASP, H(.18, 0, 0)), G(300, 70, H(-.35, 0, 0))),                                                              # looks up a while
    'mirei': (join(P(arm_l=(-.7, 0, 0), fore_l=(-.95, 0, .35), arm_r=(-.6, 0, -.05), fore_r=(-1.1, 0, -.2)), H(.08)), G(160, 40, T(.28))),
    'gozo': (join(WIDE, HIP_R, HIP_L, T(-.1), H(-.05)), G(180, 50, H(-.25), torso=(0, .06, 5))),                                         # laughs
    'noel': (join(EASY, P(arm_l=(-.9, 0, .2), fore_l=(-1.0, 0, .5), arm_r=(-.7, 0, -.1), fore_r=(-1.0, 0, -.6)), H(-.05, .15, .12)), G(100, 60, H(0, 0, -.1), fore_r=(0, .3, 6), torso=(2, .06, 3))),  # plays
    'togo': (join(WIDE, HOLD_R, HIP_L, H(0, .1, 0)), G(170, 40, P(arm_r=(-1.6, 0, .1)))),
    'tomari': (join(HOLD_L, HIP_R, H(0, 0, .1)), G(180, 40, P(arm_r=(-2.6, 0, .0), fore_r=(.2, 0, 1.3)), fore_r=(2, .4, 3))),                 # waves you in
    'kinsei': (join(P(arm_l=(-.8, 0, .05), fore_l=(-1.1, 0, .35)), BACK and P(arm_r=(-.6, 0, 0), fore_r=(-1.3, 0, -.25)), H(.08, 0, -.08)), G(150, 50, P(fore_r=(-.5, 0, 0)), fore_r=(0, .25, 4))),   # tosses a coin
    'lunaria': (join(P(arm_r=(-.95, 0, .15), fore_r=(-.7, 0, -.35), arm_l=(-.95, 0, -.15), fore_l=(-.7, 0, .35)), H(.2)), G(200, 80, P(arm_r=(0, 0, .3), arm_l=(0, 0, -.3)), fore_r=(1, .2, 3), fore_l=(1, .2, 3))),
    'iroha': (join(EASY, P(arm_r=(-1.25, 0, .1), fore_r=(-.5, 0, 0), arm_l=(-.5, 0, 0), fore_l=(-1.0, 0, .2)), H(0, -.1, -.18)), G(120, 50, H(0, 0, .36), arm_r=(1, .3, 3))),        # paints the air, head to a side
    'homura': (join(WIDE, UP_R, HIP_L, H(-.12)), G(200, 40, P(arm_r=(.1, 0, 0)), arm_r=(2, .35, 4))),
    'genzo': (join(T(.18), P(arm_r=(-.7, 0, 0), fore_r=(-.5, 0, -.1)), P(arm_l=(-.6, 0, 0), fore_l=(-.8, 0, .5)), H(.02)), G(240, 40, P(arm_r=(-.8, 0, 0)))),
    'mitsuba': (join(EASY, P(arm_r=(-.4, 0, 1.0), fore_r=(-.5, 0, .4)), HOLD_L, H(-.05, .2, .1)), G(180, 60, H(0, -.4, 0))),            # a bee on her finger
    'sawarabi': (join(P(torso=(.12, 0, 0), leg_r=(-.28, 0, 0), leg_l=(.28, 0, 0), arm_r=(.35, 0, .1), fore_r=(-1.0, 0, 0), arm_l=(-.35, 0, -.1), fore_l=(-1.0, 0, 0)), H(-.08)), G(90, 50, P(), leg_r=(0, .3, 4), leg_l=(0, -.3, 4))),  # runs in place
    'clemens': (join(PRAY, H(.2)), G(280, 80, P(arm_r=(-1.0, 0, .3), arm_l=(-1.0, 0, -.3), fore_r=(1.0, 0, .3), fore_l=(1.0, 0, -.3), head=(-.3, 0, 0)))),    # lifts his hands
    'kuro': (join(T(.14), CHIN_R, P(arm_l=(-.2, 0, -.1)), H(.06, .25, -.05)), G(220, 60, P(arm_l=(-.9, 0, -.5), fore_l=(-.6, 0, -.6)))),       # opens his coat
    # the gods, when nothing is to be fought
    'kokuhaku': (join(P(arm_l=(-.25, 0, .12), fore_l=(-.7, 0, .7), arm_r=(-.55, 0, -.25), fore_r=(-.5, 0, -.9), leg_r=(-.14, 0, .04), leg_l=(.14, 0, -.04)), H(.06)), G(320, 60, H(.18))),   # a hand at the hilt
    'riha': (join(P(arm_r=(-.1, 0, .3), fore_r=(-.12, 0, 0)), HOLD_L, EASY, H(-.1, 0, .16)), G(110, 40, P(root=(0, 0, 0, 0, -2.5, 0), arm_l=(-1.4, 0, -.5)), arm_l=(2, .4, 3))),
    'tenki': (join(WIDE, P(arm_r=(-.15, 0, .2), fore_r=(-.12, 0, 0), arm_l=(.42, 0, -.12), fore_l=(0, 0, .95)), T(-.08), H(-.04, 0, 0)), G(300, 60, H(-.1, .35, 0))),       # the great sword down, a hand behind his back
    'berit': (join(EASY, CHIN_L, REST_R, H(.05, .15, -.12)), G(200, 50, P(arm_l=(-.4, 0, -.4), fore_l=(1.2, 0, -.5)))),
    'elseria': (join(P(arm_l=(-.5, 0, 0), fore_l=(-.8, 0, .1), arm_r=(-.5, 0, .1), fore_r=(-1.0, 0, 0)), H(.1, .08, 0)), G(260, 80, P(arm_r=(-.5, 0, 0), head=(-.35, 0, 0)))),
    'valeria': (join(EASY, HIP_R, P(arm_l=(-.7, 0, 0), fore_l=(-1.2, 0, .3)), H(.12, -.12, 0)), G(180, 50, P(arm_l=(-.3, 0, 0)), fore_l=(1, .5, 3))),
    'huang_linghua': (join(P(leg_r=(-.18, .1, .04), leg_l=(.05, 0, -.05), hips=(0, 0, .06), torso=(-.05, 0, -.09), arm_r=(-.2, 0, .1), arm_l=(.25, 0, -.1), fore_l=(-.1, 0, .9)), H(.02, .18, .12)), G(280, 70, P(arm_l=(-2.0, 0, .1), fore_l=(-1.5, 0, 0), head=(-.25, 0, -.1)))),   # yawns
    'ferdinand': (join(BACK and P(arm_l=(.42, 0, -.1), fore_l=(0, 0, .95)), P(arm_r=(-1.0, 0, -.05), fore_r=(-1.75, 0, -.25)), EASY, H(.05, 0, .05)), G(220, 50, T(.2))),   # a finger to the monocle
    'nortia': (join(P(arm_r=(-.15, 0, .5), arm_l=(-.4, 0, -1.35), leg_l=(-.7, 0, -.1), shin_l=(.9, 0, 0), torso=(0, 0, -.1)), H(-.1, 0, -.18)), G(90, 40, P(root=(0, 0, 0, 0, -4, 0)), torso=(1, .5, 2))),      # on one leg
    'lucifara': (join(EASY, P(arm_r=(-.12, 0, .16), fore_r=(-.1, 0, 0), arm_l=(-.55, 0, -.5), fore_l=(-1.6, 0, -.1)), H(-.06, -.15, -.12)), G(240, 60, P(arm_l=(-.5, 0, -.35), fore_l=(.9, 0, 0)))),    # beckons
    'taika': (join(P(leg_r=(-.3, 0, .14), leg_l=(.3, 0, -.14), torso=(.06, -.25, 0), arm_r=(-.55, 0, .1), fore_r=(-1.65, 0, -.1), arm_l=(-1.0, 0, -.05), fore_l=(-1.2, 0, .1)), H(0, .22, 0)), G(160, 40, P(), arm_l=(0, -.6, 2), arm_r=(0, .6, 2))),   # guard up; two blows
    'mary_sue': (join(EASY, P(arm_r=(-.12, 0, .16), fore_r=(-.1, 0, 0), arm_l=(-2.55, 0, .6), fore_l=(-.15, 0, 0)), H(-.1, -.1, .05)), G(200, 40, P(torso=(0, 0, -.06)), arm_l=(2, .25, 3))),
    'savior': (join(P(arm_r=(-.45, 0, .55), fore_r=(-.4, 0, .1), arm_l=(-.45, 0, -.55), fore_l=(-.4, 0, -.1)), H(.12, 0, .05)), G(260, 70, P(arm_r=(-.6, 0, 0), arm_l=(-.6, 0, 0)))),    # hands held out
    'gokuka': (join(SHY, P(arm_r=(-.55, 0, .02), fore_r=(-.4, 0, -1.3), arm_l=(-.55, 0, -.02), fore_l=(-.4, 0, 1.3)), T(.12), H(.16, .1, .05)), G(280, 70, P(arm_l=(-.7, 0, -.4), fore_l=(-.2, 0, -1.0)))),   # holds its own arms; reaches, and draws back
    'merlinus': (join(P(arm_r=(-.25, 0, .5), fore_r=(-.35, 0, -.7)), HOLD_L, SHY, H(.04, 0, .1)), G(200, 50, T(.18))),       # the staff upright at his side, the book open
    'arcana': (join(FLOAT, P(arm_r=(-.15, 0, .5), fore_r=(-.1, 0, -.68), arm_l=(-.8, 0, -.25), fore_l=(-1.0, 0, .2)), H(.14, 0, -.05)), G(180, 80, P(), fore_l=(1, -.35, 3))),      # draws threads
    'hakyoku': (join(P(arm_r=(.08, 0, .28), arm_l=(.08, 0, -.28)), WIDE, H(0)), G(200, 30, H(0, .5, 0))),                            # a doll's straightness; the head turns
    'shinra': (join(SHY, HOLD_L, P(arm_r=(-.5, 0, -.05), fore_r=(-.95, 0, -.55)), H(.16, -.1, .06)), G(240, 60, T(.25))),
    'ain_sof_aur': (join(P(arm_l=(-.95, 0, -.1), fore_l=(-1.0, 0, 0), arm_r=(.2, 0, .1)), H(.1, -.15, 0)), G(280, 80, H(-.25, .3, 0))),
    'angra_mainyu': (join(P(arm_r=(-.12, 0, .16), fore_r=(-.1, 0, 0), arm_l=(-.6, 0, 0), fore_l=(-.8, 0, 1.0)), T(.08), H(.02, -.05, -.14)), G(260, 60, P(torso=(.25, 0, 0), arm_l=(0, 0, -.5)))),   # a bow, too polite
    'magna_mater': (join(P(arm_r=(-.55, 0, .7), fore_r=(-.5, 0, -.1), arm_l=(-.75, 0, -.1), fore_l=(-1.0, 0, .3)), H(.12, .08, .08)), G(260, 70, P(arm_r=(-.3, 0, -.6), fore_r=(-.4, 0, -.7)))),
    'ouroboros': (join(BACK, EASY, H(-.06, -.12, 0)), G(300, 70, P(arm_r=(-1.6, 0, .1), fore_r=(-.4, 0, .9)), arm_r=(2, .5, 1))),
    'miyohime': (join(SEAT, P(arm_r=(-.1, 0, .6), fore_r=(-.15, 0, -.85), arm_l=(-.6, 0, -.1), fore_l=(-1.4, 0, .2)), H(-.06, 0, .14)), G(100, 60, P(), shin_r=(0, .5, 3), shin_l=(0, -.5, 3))),  # sits on nothing, swings her feet
    'innocence': (join(P(torso=(.18, 0, 0), arm_r=(.35, 0, .1), fore_r=(0, 0, -.8), arm_l=(.35, 0, -.1), fore_l=(0, 0, .8)), H(-.2, 0, .24)), G(120, 50, P(root=(0, 0, 0, 0, -2, 0), head=(0, 0, -.48)))),    # leans in to look at you
    'brutality': (join(P(leg_r=(0, 0, .24), leg_l=(0, 0, -.24), torso=(.16, 0, 0), arm_r=(-.5, 0, .3), fore_r=(-1.1, 0, -.5), arm_l=(-.5, 0, -.3), fore_l=(-1.1, 0, .5)), H(-.1)), G(170, 40, P(arm_r=(-.2, 0, 0)), head=(2, .3, 2))),     # cracks his knuckles, his neck
    'cursed_love': (join(P(arm_r=(-.1, 0, .2), fore_r=(-.1, 0, 0), arm_l=(-.4, 0, 0), fore_l=(-.75, 0, .95)), SHY, H(.06, 0, -.22)), G(280, 80, P(arm_l=(-.5, 0, -.3), fore_l=(-.9, 0, -.3)))),  # a hand to her cheek
    'relentless_research': (join(P(arm_l=(-.7, 0, 0), fore_l=(-.9, 0, .6), arm_r=(-.75, 0, 0), fore_r=(-1.1, 0, -.1)), H(.16, .05, 0)), G(180, 50, H(-.2, 0, 0))),
    'fallen_savior': (join(T(.1), P(arm_r=(-.12, 0, .06), arm_l=(-.7, 0, .05), fore_l=(-1.0, 0, .8)), H(.26, 0, .04)), G(300, 80, H(-.4))),       # a hand on his heart, the head bowed
    'sweet_pact': (join(T(.12), P(arm_r=(-.95, 0, .25), fore_r=(-.5, 0, .2), arm_l=(-.4, 0, 0), fore_l=(-.8, 0, .9)), H(.05, 0, .16)), G(200, 60, P(arm_r=(-.2, 0, 0)))),    # an open palm
    'yggdrasil_avatar': (join(CLASP, SHY, H(.0, 0, .1)), G(200, 60, P(arm_r=(-.6, 0, 1.0), arm_l=(-.6, 0, -1.0), fore_r=(.4, 0, .8), fore_l=(.4, 0, -.8), head=(-.2, 0, 0)))),
    'forbidden_arcana': (join(P(arm_r=(-.35, 0, .6), fore_r=(-.35, 0, -.85), arm_l=(-.5, 0, -.7), fore_l=(-.7, 0, 0)), H(.1)), G(180, 60, P(arm_r=(-.4, 0, 0), arm_l=(-.4, 0, 0)))),
    'nun': (join(P(arm_r=(-.2, 0, .3), arm_l=(-.5, 0, -.5), fore_l=(-.6, 0, 0)), H(0, 0, .2)), G(160, 60, H(0, 0, -.5))),
}

# shoulders, chest, depth, waist, hips, limbs: times the common figure's; head: the head's size (common .76, a child's .80)
def B(sh=1, ch=1, d=1, wa=1, hip=1, limb=1, leg=None, head=None, bust=None): return dict(sh=sh, ch=ch, d=d, wa=wa, hip=hip, limb=limb, leg=leg or limb, head=head, bust=bust)


BUILD = {
    'gozo': B(1.1, 1.24, 1.22, 1.2, 1.08, 1.34, 1.18, .74), 'brutality': B(1.06, 1.1, 1.14, 1.05, 1.0, 1.16, 1.1, .72), 'taika': B(1.06, 1.12, 1.08, .92, .98, 1.14, 1.1, .74), 'togo': B(1.04, 1.1, 1.08, 1.06, 1.02, 1.12, 1.06, .75),
    'sakuma': B(1.04, 1.12, 1.2, 1.3, 1.16, 1.12, 1.12, .8), 'tomari': B(1.02, 1.08, 1.14, 1.34, 1.18, 1.14, 1.16, .77), 'grete': B(1.14, 1.12, 1.1, 1.08, 1.0, 1.36, 1.2, .78), 'shirin': B(1.0, 1.0, 1.0, .96, .96, 1.0, 1.05, .82),
    'leohart': B(1.03, 1.05, 1.04, .94, .98, 1.06, 1.04, .74), 'tenki': B(1.08, 1.1, 1.05, .94, .98, 1.05, 1.04, .72), 'fallen_savior': B(1.05, 1.08, 1.05, 1, 1, 1.05, 1.02, .74), 'genzo': B(.94, .94, .94, 1.0, .94, .88, .86, .77), 'clemens': B(.96, .98, 1.08, 1.12, 1.04, .94, .94, .76),
    'kinsei': B(.96, .92, .92, .86, .9, .86, .84, .74), 'ferdinand': B(.98, .94, .94, .88, .92, .88, .86, .73), 'angra_mainyu': B(.95, .9, .9, .82, .88, .84, .82, .73), 'savior': B(.96, .93, .94, .86, .92, .88, .86, .74), 'kuro': B(1.0, .98, 1.08, 1.04, .98, .94, .92, .75), 'orvio': B(.96, .92, .92, .84, .9, .86, .84, .74),
    'magna_mater': B(1.02, 1.04, 1.12, .92, 1.16, 1.02, 1.06, .72, .95), 'lucifara': B(.99, 1.0, 1.08, .8, 1.08, .92, .96, .72, .85), 'huang_linghua': B(1.04, 1.04, 1.08, .9, 1.06, 1.0, 1.02, .72, .8), 'valeria': B(1.06, 1.06, 1.08, .92, 1.04, 1.08, 1.06, .71, .8), 'verinoea': B(1.0, 1.0, 1.06, .84, 1.06, .94, .98, .72, .8), 'arcana': B(.97, .96, 1.02, .8, 1.0, .88, .9, .73, .65),
    'hanaen': B(1.02, 1.04, 1.08, .92, 1.08, 1.04, 1.02, .75, .85), 'chiho': B(1.03, 1.05, 1.06, 1.06, 1.08, 1.08, 1.08, .77, .75), 'sephilia': B(1.0, 1.0, 1.04, .86, 1.04, .94, .96, .74, .7), 'shiori': B(.95, .94, 1.0, .84, .96, .86, .86, .73), 'cursed_love': B(.94, .94, 1.0, .8, .98, .84, .86, .75), 'serephia': B(.95, .94, .98, .84, .96, .86, .86, .75),
    'relentless_research': B(.99, .98, 1.0, .94, 1.0, .92, .92, .74), 'mary_sue': B(1.0, 1.0, 1.05, .86, 1.04, .96, .98, .75, .7), 'berit': B(.96, .95, 1.0, .82, 1.0, .86, .9, .74), 'byakuto': B(.99, .98, 1.02, .88, 1.0, .92, .92, .74), 'lyselia': B(.98, .98, 1.02, .86, 1.02, .92, .94, .75),
    'kokuhaku': B(.92, .92, .96, .84, .92, .84, .84, .77), 'elseria': B(.9, .9, .94, .82, .9, .8, .82, .78), 'gokuka': B(.9, .88, .92, .84, .88, .8, .8, .79), 'shinra': B(.9, .9, .94, .84, .9, .82, .84, .79), 'metsuen': B(.88, .88, .92, .84, .88, .8, .8, .8), 'mangan': B(.9, .9, .94, .82, .9, .82, .82, .79), 'phronophoros': B(.92, .9, .92, .82, .88, .82, .84, .77), 'axiom': B(.94, .92, .94, .88, .9, .84, .84, .77),
    'ouroboros': B(.96, .92, .92, .84, .9, .86, .86, .75), 'ain_sof_aur': B(.97, .94, .94, .84, .9, .86, .86, .74), 'innocence': B(.94, .94, 1.02, 1.04, .98, .94, .98, .84), 'riha': B(.94, .94, 1.0, 1.0, .98, .92, .96, .83), 'miyohime': B(.92, .92, 1.0, 1.0, .98, .9, .94, .84), 'merlinus': B(.92, .92, 1.0, 1.02, .98, .92, .96, .84), 'nortia': B(.92, .92, 1.0, 1.02, .98, .92, .96, .84),
    'yggdrasil_avatar': B(.92, .92, .98, .98, .96, .88, .92, .83), 'hakyoku': B(.92, .9, .94, .88, .9, .84, .88, .8), 'homura': B(.98, .98, 1.02, 1.04, 1.0, 1.0, 1.04, .83), 'juno': B(.92, .92, .96, .94, .92, .86, .9, .82), 'qualia': B(.9, .9, .94, .86, .9, .82, .84, .79),
}


if __name__ == '__main__':
    import json, os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    out = {k: dict(pose=p, gesture=g) for k, (p, g) in STANCE.items()}
    json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':')); print(len(out), 'stances')
