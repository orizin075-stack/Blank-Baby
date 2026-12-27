"""holds_write.py <dir of the relics' models>: (r117, the user: "なんか刀の持ち方おかしくね") how each stands with what he holds: the hand is put by measure and the weapon told whither it points, its length known; into stances.json beside the stance itself (client/Stance, client/Hold)."""
import sys; from kit import *; import bodykit as K
W3 = os.path.join(sys.argv[1], 'assets/oror_supreme_bosses'); P_ = os.path.join(B.OVER, 'assets/oror_supreme_bosses/stances.json'); ST = json.load(open(P_))
def length(w):
    """How far it goes from the fist to its point, and to its butt (sixteenths)."""
    q = json.load(open(f'{W3}/models/item/{w}_weapon.json')); q = q.get('base', q)['display']['thirdperson_righthand']; y = [float(l.split()[2]) for l in open(f'{W3}/models/item/relic3d/{w}_weapon.obj') if l.startswith('v ')]; s = q['scale'][1] * 16; return (max(y) - .5) * s, (.5 - min(y)) * s
clampf = lambda v, a, b: max(a, min(b, v))
def staff(b, p, w, **k): up, dn = length(w); h = clampf(dn, 12.5, 20.5); return b.hand('r', p, (-7.4, h, 2.6), bend=(-1, -.5, -.6)), [-.05, .995, .05, 0, -.05, 1]
def plant(b, p, w, x=-6.6, z=4.4, both=False):
    up, dn = length(w); h = clampf(up, 13, 22); a = math.asin(clampf(h / up, 0, 1)); q = b.hand('r', p, (x, h, z), bend=(-1, -.3, -.5))
    if both: q = b.hand('l', q, (x + 2.6, h + .6, z - .2), bend=(1, -.3, -.5))
    return q, [(-.25 if x < -3 else 0) * math.cos(a), -math.sin(a), math.cos(a), -1, 0, 0]
def low(b, p, w): return b.hand('r', p, (-6.8, 13.4, 1.6), bend=(-1, -.3, -.6)), [-.24, -.60, .74, -.05, -.74, -.60]
def back(b, p, w): return b.hand('r', p, (-6.8, 13.6, -1.0), bend=(-1, -.2, -.8)), [-.30, -.42, -.84, .05, -.88, .42]
def shoulder(b, p, w): return b.hand('r', p, (-5.0, 21.4, 5.4), bend=(-1, -.8, 0)), [-.10, .36, -.92, .05, .92, .36]
def rest_down(b, p, w): return plant(b, p, w, -6.4, 3.6)
# (the user: "別に武器は持たせなくてもいいのよ", "設定的に必要な子は持たせたいけど") only those whose own text puts it into their hands: the sacred sword; Huang Linghua's slender staff; Merlinus' short one (and Kokuhaku's sword, in its scabbard)
WHO = dict(huang_linghua=staff, merlinus=staff, fallen_savior=lambda b, p, w: plant(b, p, w, -1.2, 6.2, True))
def easy(b):
    e = P(torso=[.02, .10, 0], head=[.02, -.08, 0], leg_r=[-.10, 0, .06], leg_l=[.12, 0, -.06], saya=[.30, 0, 0]); return b.hand('l', b.hand('r', e, (-5.6, 13.6, .6)), b.at('saya', pose=e) + np.array([.6, -.4, .8]), bend=(1, -.4, -.4))
for w, how in WHO.items():
    b = K.Body(w); p = {k: v for k, v in ST[w]['pose'].items() if k not in ('arm_r', 'fore_r')}; q, a = how(b, p, w); g = ST[w]['gesture']['pose']; g.pop('arm_r', None); g.pop('fore_r', None); ST[w]['gesture']['shake'].pop('arm_r', None); ST[w]['gesture']['shake'].pop('fore_r', None)
    if w == 'fallen_savior': [g.pop(k, None) for k in ('arm_l', 'fore_l')]
    ST[w]['pose'] = {k: [round(float(x), 4) for x in v] for k, v in q.items()}; ST[w]['aim'] = [round(float(x), 3) for x in a]; print(w, [round(x, 1) for x in length(w)], ST[w]['aim'])
ST['kokuhaku']['pose'] = {k: [round(float(x), 4) for x in v] for k, v in easy(K.Body('kokuhaku')).items()}; ST['kokuhaku']['sheathed'] = True; ST['kokuhaku']['gesture'] = dict(every=320, len=60, pose=dict(head=[.16, 0, 0]), shake={})
json.dump(ST, open(P_, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(P_))
