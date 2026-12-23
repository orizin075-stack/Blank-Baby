"""osb_edit.py: a packed structure (osb.py) opened, its cells read and set, and written again; what is not touched keeps its bytes' meaning."""
import re, struct, zlib
import numpy as np
import anvil


class Osb:
    def __init__(self, path):
        b = zlib.decompress(open(path, 'rb').read()[4:]); n = struct.unpack('>i', b[:4])[0]
        self.path, t = path, anvil.read_nbt_typed(b[4:4 + n]); self.t = t[1] if isinstance(t, tuple) else t
        self.w, self.h, self.d = (int(anvil.val(q)) for q in self.t['size'])
        k = np.frombuffer(b[4 + n:], '<u1').reshape(2, -1); self.a = (k[0].astype('<u2') | k[1].astype('<u2') << 8).reshape(self.h, self.d, self.w).copy()
        self.pal = [self.key(e) for e in self.t['palette']]

    @staticmethod
    def key(e):
        p = e.get('Properties'); return anvil.val(e['Name']) + ('[' + ','.join('%s=%s' % (k, anvil.val(p[k])) for k in sorted(p)) + ']' if p else '')

    def get(self, x, y, z):
        """The state's key; None where the world stays (or outside)."""
        if not (0 <= x < self.w and 0 <= y < self.h and 0 <= z < self.d): return None
        i = self.a[y, z, x]; return self.pal[i - 1] if i else None

    def set(self, x, y, z, state):
        """state None: the world stays there. A block entity that stood there goes."""
        if state is None: self.a[y, z, x] = 0
        else:
            m = re.match(r'([^\[]+)(?:\[(.*)\])?$', state); p = dict(q.split('=') for q in m[2].split(',')) if m[2] else None
            key = m[1] + ('[' + ','.join('%s=%s' % (k, p[k]) for k in sorted(p)) + ']' if p else '')
            if key not in self.pal:
                e = {'Name': m[1]}
                if p: e['Properties'] = p
                self.pal.append(key); self.t['palette'].append(e)
            self.a[y, z, x] = self.pal.index(key) + 1
        self.t['be'] = [e for e in self.t['be'] if tuple(e['at'][1]) != (x, y, z)]

    def save(self, path=None):
        head = anvil.write_nbt(self.t); q = self.a.astype('<u2').tobytes(); z = zlib.compressobj(9, zlib.DEFLATED, 15, 9)
        body = z.compress(struct.pack('>i', len(head)) + head + q[0::2] + q[1::2]) + z.flush()
        open(path or self.path, 'wb').write(b'OSB1' + body); return len(body) + 4
