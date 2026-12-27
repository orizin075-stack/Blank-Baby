"""bodykit.py: a body's own measures, so that a pose can be written by where a hand is and whither a blade points, not by guessed angles. Film's axes: x to the right of who looks at him from the front, y up, z the way he looks; sixteenths of a block from his feet."""
import json, math, os
import numpy as np
from scipy.optimize import minimize
import blocks as B
RIGS = json.load(open(os.path.join(B.OVER, 'assets/oror_supreme_bosses/rigs.json')))
def rot(x, y, z):
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
F = np.diag([1., -1., -1.])                                                                      # model's axes <-> film's
class Body:
    def __init__(self, who): self.b = {x['name']: x for x in RIGS[who]['bones']}; self.reach = self.b['fore_r']['p'].get('reach', 6.7) if 'fore_r' in self.b else 0
    def chain(self, bone, pose):
        """-> the bone's turn and place, in the model's axes (from the root)."""
        n, L = bone, []
        while n: L.append(n); n = self.b[n]['parent']
        R, T = np.eye(3), np.zeros(3)
        for n in reversed(L): b = self.b[n]; p = list(pose.get(n, (0, 0, 0))) + [0] * 6; T = T + R @ (np.array(b['at'], float) + p[3:6]); R = R @ rot(*(b['rot'][i] + p[i] for i in range(3)))
        return R, T
    def film(self, T): return np.array([T[0], 24 - T[1], -T[2]])
    def fist(self, side, pose): R, T = self.chain('fore_' + side, pose); return self.film(T + R @ np.array([0, self.reach, 0]))
    def hand(self, side, pose, to, bend=(0, -1, -.6), stiff=0.0):
        """The pose with that hand's fist at `to`; bend: whither the elbow goes."""
        pose = {k: list(v) for k, v in pose.items()}; a, f = 'arm_' + side, 'fore_' + side; to = np.array(to, float); bend = np.array(bend, float); bend /= np.linalg.norm(bend); s = -1 if side == 'l' else 1
        def cost(v): q = dict(pose); q[a] = [v[0], v[1], v[2]]; q[f] = [v[3], 0, 0]; el = self.film(self.chain(f, q)[1]); sh = self.film(self.chain(a, q)[1]); d = self.fist(side, q) - to; return d @ d + max(0, v[3]) ** 2 * 400 - .35 * (el - (sh + to) / 2) @ bend + .15 * v[1] ** 2
        best = min((minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=1600, xatol=1e-3, fatol=1e-3)) for x0 in ([-.6, 0, .2 * s, -.7], [-1.2, .5 * s, 0, -.9], [.2, 0, .5 * s, -.4], [-.9, -.6 * s, .3 * s, -.6])), key=lambda r: r.fun); v = best.x; pose[a] = [round(float(x), 4) for x in v[:3]]; pose[f] = [round(float(v[3]), 4), 0, 0]; off = float(np.linalg.norm(self.fist(side, pose) - to))
        if off > .7: print(f'   hand {side}: {off:.1f} short of {to}')
        return pose
    def along(self, bone, d, pose=None): """A bone's own direction (model's axes), in the film's."""; R, _ = self.chain(bone, pose or {}); return F @ (R @ np.array(d, float))
    def at(self, bone, d=(0, 0, 0), pose=None): R, T = self.chain(bone, pose or {}); return self.film(T + R @ np.array(d, float))
