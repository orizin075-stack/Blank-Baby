"""python3 walk_back.py <structure dir> <template|kingdom> x,y,z [x0,x1,z0,z1,y ...]: walks a template from where one comes in (steps, ladders,
water, leaps over a gap, falls, its gates and hidden doors opened): what is not reached, and (r113) from where there is no way back."""
import gzip,os,sys,zlib
import numpy as np
from collections import deque,Counter
args=sys.argv[1:]
import struct,io
def rd(b):
    f=io.BytesIO(b)
    def s():
        n=struct.unpack('>H',f.read(2))[0];return f.read(n).decode('utf8','replace')
    def v(t):
        if t==1:return struct.unpack('>b',f.read(1))[0]
        if t==2:return struct.unpack('>h',f.read(2))[0]
        if t==3:return struct.unpack('>i',f.read(4))[0]
        if t==4:return struct.unpack('>q',f.read(8))[0]
        if t==5:return struct.unpack('>f',f.read(4))[0]
        if t==6:return struct.unpack('>d',f.read(8))[0]
        if t==7:return f.read(v(3))
        if t==8:return s()
        if t==9:
            e=f.read(1)[0];n=v(3);return [v(e) for _ in range(n)]
        if t==10:
            d={}
            while 1:
                e=f.read(1)[0]
                if e==0:return d
                k=s();d[k]=v(e)
        if t==11:return struct.unpack('>%di'%(n:=v(3)),f.read(4*n))
        if t==12:return struct.unpack('>%dq'%(n:=v(3)),f.read(8*n))
    f.read(1);s();return v(10)

D=args[0]
def piece(n,ox=0,oz=0):
    p=f'{D}/{n}.osb'
    if os.path.exists(p):                                       # a packed one (osb.py)
        b=zlib.decompress(open(p,'rb').read()[4:]);k=struct.unpack('>i',b[:4])[0];t=rd(b[4:4+k]);w,h_,d=t['size'];q=np.frombuffer(b[4+k:],'<u1').reshape(2,-1)
        a=(q[0].astype(int)|q[1].astype(int)<<8).reshape(h_,d,w);P=[None]+[(p['Name'].split(':')[1],p.get('Properties',{})) for p in t['palette']]
        for y,z,x in np.argwhere(a): g[int(x)+ox,int(y),int(z)+oz]=P[a[y,z,x]]
        for e in t['be']: x,y,z=e['at'];nb[x+ox,y,z+oz]=e['nbt']
    else:
        t=rd(gzip.decompress(open(f'{D}/{n}.nbt','rb').read()));P=[(p['Name'].split(':')[1],p.get('Properties',{})) for p in t['palette']]
        for b in t['blocks']:
            x,y,z=b['pos'];g[x+ox,y,z+oz]=P[b['state']]
            if b.get('nbt'): nb[x+ox,y,z+oz]=b['nbt']
    for e in t['entities']: E.append(((e['pos'][0]+ox,e['pos'][1],e['pos'][2]+oz),e['nbt']))
g={};nb={};E=[]
if args[1]=='kingdom':
    for i in(0,1):
        for j in(0,1): piece(f'royal036/kingdom_{i}_{j}',128*i,128*j)
else: piece(args[1])
start=tuple(map(int,args[2].split(',')))
FREE=('structure_void','air','cave_air','torch','carpet','lever','plate','redstone_wire','banner','tripwire','button','cobweb','candle','grass','roots','dandelion','poppy','flower','daisy','wheat','carrots','potatoes','beetroots','orchid','tulip','allium','bluet','lily','mushroom','vine','rail','sign','kelp','fern')
H={}
def hh(sq):
    s,q=sq
    if s in('water_cauldron','lava_cauldron','cauldron'): return 1
    if s in('water','bubble_column'): return 0
    if s=='lava': return 9
    if s=='ladder' or 'door' in s: return 0
    if s.endswith('_stairs'): return .5 if q.get('half')=='bottom' else 1
    if s.endswith('_slab'): return .5 if q.get('type')=='bottom' else 1
    if s=='lantern' or s=='soul_lantern' or s=='chain' or s=='end_rod': return .6
    if s.endswith('campfire') or s.endswith('_bed') or 'skull' in s: return .5
    if s.endswith('_wall') or s.endswith('_fence'): return 1.5
    if s.endswith('dirt_path') or s=='farmland': return 1
    for a in FREE:
        if a==s or (a not in('air','grass') and a in s): return 0
    if s in('short_grass','tall_grass'): return 0
    return 1
opened=set()
for p,(s,q) in g.items():
    if s=='piston_head' and q.get('type')=='sticky' and q.get('facing')!='down':
        dx,dz={'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}[q['facing']];opened|={(p[0]+dx,p[1],p[2]+dz),p}
gates=[]
for p,n in nb.items():
    G=n.get('NeoForgeData',{}).get('OrorGate')
    if G:
        bs=list(G.get('Doors') or G.get('Door'));gates.append((p,G))
        for i in range(0,len(bs),6):
            b=[bs[i+k]+p[k%3] for k in range(6)]
            for x in range(min(b[0],b[3]),max(b[0],b[3])+1):
                for y in range(min(b[1],b[4]),max(b[1],b[4])+1):
                    for z in range(min(b[2],b[5]),max(b[2],b[5])+1): opened.add((x,y,z))
X1=max(p[0] for p in g);Z1=max(p[2] for p in g);LOW={'kingdom':52}.get(args[1],30 if any(v[0]=='cave_air' for v in g.values()) else -1)
def h(p):
    if p in opened: return 0
    b=g.get(p)
    if b is None and (p[0]<0 or p[2]<0 or p[0]>X1 or p[2]>Z1 or p[1]<=LOW): return 1
    return 0 if b is None else hh(b)
def free(x,y,z): return h((x,y,z))<=.6 and h((x,y+1,z))==0
lad=lambda p:(g.get(p) or ('',))[0] in('ladder','bubble_column','vine','scaffolding') or 'trapdoor' in (g.get(p) or ('',))[0] and (g.get((p[0],p[1]-1,p[2])) or ('',))[0]=='ladder'
wat=lambda p:(g.get(p) or ('',))[0]=='water'
seen={start};dq=deque([start]);back={}
while dq:
    x,y,z=dq.popleft();out=[]
    for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
        a=(x+dx,y,z+dz)
        if free(*a): out.append(a)
        b=(x+dx,y+1,z+dz)
        if free(*b) and h((x,y+2,z))==0 and h(a)<=1: out.append(b)
        c=(x+2*dx,y,z+2*dz)                                # a jump over one block's gap
        if free(*a) and h((a[0],y+2,a[2]))==0 and h((x,y+2,z))==0 and free(*c) and h((a[0],y-1,a[2]))==0 and h((c[0],y-1,c[2]))>0: out.append(c)
    if 0<h((x,y-1,z))<=.6: out.append((x,y-1,z))            # on a stair or a slab: the same place
    if lad((x,y,z)) or wat((x,y,z)):
        for d in(1,-1):
            if free(x,y+d,z): out.append((x,y+d,z))
    for p in out:
        if (p[0],p[2]) and p[1]>0:
            q=p;f=0
            while not lad(q) and not wat(q) and h((q[0],q[1]-1,q[2]))==0 and q[1]>1 and f<14: q=(q[0],q[1]-1,q[2]);f+=1
            if f>12 or h((q[0],q[1]-1,q[2]))==9: continue
            if free(*q):
                back.setdefault(q,[]).append((x,y,z))
                if q not in seen: seen.add(q);dq.append(q)
home={p for p in seen if abs(p[0]-start[0])<4 and abs(p[2]-start[2])<4 and abs(p[1]-start[1])<2};dq=deque(home)                                  # who can walk back to where he came in
while dq:
    for q in back.get(dq.popleft(),()):
        if q not in home: home.add(q);dq.append(q)
left=seen-home;parts=[]
while left:
    p=left.pop();part=[p];dq=deque([p])
    while dq:
        x,y,z=dq.popleft()
        for a in(-1,0,1):
            for b in(-2,-1,0,1,2):
                for c in(-1,0,1):
                    q=(x+a,y+b,z+c)
                    if q in left: left.discard(q);part.append(q);dq.append(q)
    parts.append(part)
parts.sort(key=len,reverse=True)
print('no way back from',sum(map(len,parts)),'cells')
for p in parts[:int(os.environ.get('PARTS','14'))]:
    if len(p)>=4:
        S_=set(p);inn=sorted({(q,o) for q in p for o in back.get(q,()) if o in home},key=lambda e:e[1][1]-e[0][1])
        print('  %d cells x%d-%d y%d-%d z%d-%d  e.g. %s'%(len(p),min(q[0] for q in p),max(q[0] for q in p),min(q[1] for q in p),max(q[1] for q in p),min(q[2] for q in p),max(q[2] for q in p),p[0]),'| in from',[(o,q) for q,o in inn[:4]],'of',len(inn))
if os.environ.get('LADDERS'):                                    # where a ladder up a wall leads out: "x y z facing n wet"
    solid=lambda p:p in g and h(p)==1 and p not in opened and g[p][0] not in('ladder','iron_bars','chest','barrel','spawner') and 'pane' not in g[p][0] and 'leaves' not in g[p][0] and 'door' not in g[p][0]
    out=[]
    for part in parts:
        if len(part)<4: continue
        cand=[]
        for x,y,z in part:
            if h((x,y-1,z))==0 and not wat((x,y,z)) and not lad((x,y-1,z)): continue
            for dx,dz,f in((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
                n=0
                while n<34 and solid((x+dx,y+n,z+dz)) and h((x,y+n,z))==0 and h((x,y+n+1,z))==0 and (g.get((x,y+n,z)) or ('air',))[0] in('air','cave_air','water','light','structure_void'): n+=1
                if 1<n<34 and h((x,y+n,z))==0 and h((x,y+n+1,z))==0 and (x+dx,y+n,z+dz) in home and free(x+dx,y+n,z+dz): cand.append((n,x,y,z,f))
        cand.sort();use=[]
        for c in cand:
            if all(abs(c[1]-u[1])+abs(c[3]-u[3])>=30 for u in use): use.append(c)
            if len(use)>=(1 if len(part)<300 else 10): break
        if not use: print('  no wall for a ladder: %d cells by %s'%(len(part),part[0]))
        out+=use
    for n,x,y,z,f in out:
        for k in range(n): print('LADDER',x,y+k,z,f,1 if wat((x,y+k,z)) else 0)
near=lambda p,r=1:any((p[0]+a,p[1]+b,p[2]+c) in seen for a in range(-r,r+1) for b in(-2,-1,0,1) for c in range(-r,r+1))
print('reached',len(seen),'gates',len(gates))
for p,q in nb.items():
    if ('LootTable' in q or g[p][0] in('vault','trial_spawner','spawner')) and not near(p): print('  unreached',g[p][0],p,q.get('LootTable'))
for p,(s,q) in g.items():
    if s=='lever' and not near(p,2): print('  lever unreached',p)
un=Counter()
for p,n in E:
    p=tuple(int(v//1) for v in p)
    if not near(p): un[n['id'].split(':')[1]]+=1;print('  someone unreached',p,n['id'].split(':')[1],n.get('NeoForgeData',{}).get('OrorMotor') or '') if un[n['id'].split(':')[1]]<6 else None
beds=[p for p,(s,q) in g.items() if s.endswith('_bed') and q.get('part')=='foot'];print('beds',len(beds),'unreached',[b for b in beds if not near(b)][:12])
for p,G in gates:
    sp=G.get('Spots');
    if sp is not None:
        for i in range(0,len(sp),3):
            q=tuple(sp[i+k]+p[k] for k in range(3))
            if h(q)>0 or h((q[0],q[1]+1,q[2]))>0 or h((q[0],q[1]-1,q[2]))==0: print('  bad spot',q,g.get(q),g.get((q[0],q[1]-1,q[2])))
if len(args)>3:
    for a in args[3:]:
        x0,x1,z0,z1,y=map(int,a.split(','));print('map y',y)
        for z in range(z0,z1+1): print('%4d '%z+''.join('*' if (x,y,z) in seen else '#' if h((x,y,z))>=1 else '+' if h((x,y,z))>0 else 'L' if lad((x,y,z)) else 'o' if g.get((x,y,z)) and g[x,y,z][0] not in('structure_void','cave_air') else ' ' for x in range(x0,x1+1)))
