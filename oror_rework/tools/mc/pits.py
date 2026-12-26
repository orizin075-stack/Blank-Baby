"""pits.py: the last look over a plan: small hollows one can fall into and not get out of on foot (villagers stood in such for a whole day). Found, and filled level with the floor."""
import collections
D = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def find(g,size,h):
    w,H,d=size; sol=h.solid
    def tall(x,y,z):                                                        # stands higher than its block: no step on it
        s=g.get(x,y,z) or ''; return any(k in s for k in('_fence','_wall[','cobblestone_wall'))
    def foot(x,y,z):                                                        # one can stand with his feet in this block
        if y<0 or y>=H-1: return False
        def through(q):
            t=g.get(*q) or ''
            if '_door[' in t or 'fence_gate' in t or 'trapdoor' in t and ('open=true' in t or 'ladder' in (g.get(q[0],q[1]-1,q[2]) or '')): return True
            return not sol(*q) and not any(k in (g.get(*q) or '') for k in ('fence','_wall','pane','bars','leaves','lava','fire'))
        return through((x,y,z)) and through((x,y+1,z)) and (sol(x,y-1,z) or 'ladder' in (g.get(x,y-1,z) or '') or 'ladder' in (g.get(x,y,z) or '') if y>0 else True) and not (y>0 and tall(x,y-1,z))
    N={(x,y,z) for x in range(w) for z in range(d) for y in range(0,H-1) if foot(x,y,z)}
    def out(p):
        x,y,z=p
        for a,b in D:
            q=(x+a,y,z+b)
            if q in N: yield q
            elif (x+a,y+1,z+b) in N and not sol(x,y+2,z): yield (x+a,y+1,z+b)
            else:
                if not sol(x+a,y,z+b) and not sol(x+a,y+1,z+b):
                    for k in (1,2,3):
                        if (x+a,y-k,z+b) in N: yield (x+a,y-k,z+b); break
                        if sol(x+a,y-k,z+b): break
        s=g.get(x,y,z) or ''; 
        for v in (1,-1):
            if 'ladder' in s or 'ladder' in (g.get(x,y-1,z) or '') and v<0: 
                if (x,y+v,z) in N: yield (x,y+v,z)
    E={p:list(out(p)) for p in N}; B=collections.defaultdict(list)
    for p,L in E.items():
        for q in L: B[q].append(p)
    free={p for p in N if p[1]<=1 and (p[0] in (0,w-1) or p[2] in (0,d-1))}
    if h.start and tuple(h.start) in N: free.add(tuple(h.start))
    def flood(A,G):
        C=set(A); Q=list(A)
        while Q:
            for q in G[Q.pop()]:
                if q not in C: C.add(q); Q.append(q)
        return C
    to=flood(free,E); R=[]; seen=set()                                      # small ones only: wherever one goes from there, it stays within twelve places, and there is neither door nor ladder
    for p in sorted(to):
        if p in seen: continue
        C={p}; Q=[p]
        while Q and len(C)<=12:
            for q in E[Q.pop()]:
                if q not in C: C.add(q); Q.append(q)
        if len(C)>12 or C&free: continue
        if any(k in (g.get(x+a,y+v,z+b) or '') for x,y,z in C for v in(-1,0,1,2) for a,b in D+[(0,0)] for k in('door','ladder','fence_gate','scaffolding','vine')): continue
        if any((x+a,y,z+b) not in N and not sol(x+a,y,z+b) and not sol(x+a,y+1,z+b) and (x+a,y,z+b) not in C and not any((x+a,y-k,z+b) in C for k in (1,2,3)) for x,y,z in C for a,b in D): continue      # (a ledge or the end of a beam: one may jump down)
        seen|=C; R.append(sorted(C))
    return R


def fill(h, size):
    """Up to four times: each place of such a hollow a block higher, of what it is floored with. Not where a chest, a bed or a post is."""
    g = h.g; n = 0; left = 0
    for _ in range(4):
        P = find(g, size, h); did = 0; left = 0
        for C in P:
            if any(k in (g.get(x + a, y + v, z + b) or '') for x, y, z in C for v in (0, 1) for a, b in D + [(0, 0)] for k in ('chest', 'barrel', '_bed')) or any(c in h.marks for c in C): left += 1; continue
            for x, y, z in C:
                if any(k in (g.get(x, y - 1, z) or '') for k in ('water', 'lava', 'magma', 'fire')): continue
                s = next((q for q in [g.get(x, y - 1, z)] + [g.get(x + a, y - 1, z + b) for a, b in D] + [g.get(x + a, y, z + b) for a, b in D] if q and not any(k in q for k in ('stairs', 'slab', 'air', 'pane', 'glass', 'door', 'fence', '_wall', 'chest', 'barrel', 'lantern', 'candle', 'pot', 'carpet', 'log', 'water', 'sand[', 'gravel', 'light', 'table', 'furnace', 'smoker', 'leaves'))), None)
                if not s or not g.empty(x, y, z) and 'carpet' not in (g.get(x, y, z) or '') and 'light' not in (g.get(x, y, z) or ''): continue
                g.set(x, y, z, s); did += 1
        n += did
        if not did: break
    return n, left
