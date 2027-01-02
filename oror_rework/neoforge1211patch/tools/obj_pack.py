"""obj_pack.py <file or folder>... (r121): the same models in fewer letters. Every corner, picture place and normal is written just before the face that first needs it, and the faces count backward to them, so that like faces read alike; noughts that
say nothing are left away. The faces, their order, their corners' order and every number stay what they were (checked here, face by face, before a file is written)."""
import os
import sys

K = ('v', 'vt', 'vn')


def num(s):
    s = s.rstrip('0').rstrip('.') if '.' in s else s
    s = '0' if s in ('-0', '', '-') else s
    return s[1:] if s.startswith('0.') else '-' + s[2:] if s.startswith('-0.') else s


def read(a):
    """-> [(what else stands there) or a face as its corners' numbers]"""
    V, out = {k: [] for k in K}, []
    for l in a.split('\n'):
        p = l.split()
        if not p or p[0].startswith('#'): continue
        if p[0] in V: V[p[0]].append(tuple(float(x) + 0. for x in p[1:]))
        elif p[0] == 'f': out.append(tuple(tuple(V[k][int(i) - 1 if int(i) > 0 else len(V[k]) + int(i)] if i else None for k, i in zip(K, c.split('/'))) for c in p[1:]))
        else: out.append(' '.join(p))
    return out


def pack(a):
    V, at, n, out = {k: [] for k in K}, {k: {} for k in K}, dict.fromkeys(K, 0), []
    for l in a.split('\n'):
        p = l.split()
        if not p or p[0].startswith('#'): continue
        if p[0] in V: V[p[0]].append(' '.join([p[0]] + [num(x) for x in p[1:]])); continue
        if p[0] != 'f': out.append(' '.join(p)); continue
        idx = [[int(q) if q else 0 for q in c.split('/')] for c in p[1:]]
        for c in idx:
            for j, (k, i) in enumerate(zip(K, c)):
                if i < 0: c[j] = i = len(V[k]) + i + 1
                if i and i not in at[k]: at[k][i] = n[k]; n[k] += 1; out.append(V[k][i - 1])
        out.append('f ' + ' '.join('/'.join(str(at[k][i] - n[k]) if i else '' for k, i in zip(K, c)) for c in idx))
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    F = [os.path.join(d, f) for p in sys.argv[1:] for d, _, fs in (os.walk(p) if os.path.isdir(p) else [(os.path.dirname(p), (), [os.path.basename(p)])]) for f in fs if f.endswith('.obj')]
    was = now = 0
    for f in F:
        a = open(f, encoding='utf-8').read(); b = pack(a); assert read(a) == read(b), f; was += len(a); now += len(b); open(f, 'w', encoding='utf-8', newline='\n').write(b)
    print(len(F), 'models', was, '->', now)
