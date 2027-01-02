"""how a choice grows (evidence_gen4/HOW_A_CHOICE_GROWS_2027-01-02.md): measured on the released r56, nothing in it is changed
   growing_study.py SYSTEM_DIR lasting|luck|again I/N SEED_NAME CHILDREN OUT.json
   growing_study.py SYSTEM_DIR join PARTS_DIR OUT.json"""
import sys,json,copy,math,random,hashlib,argparse
from pathlib import Path
ROOT=Path(sys.argv[1]).resolve();sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
import joined_study as J
from joined_study import P,V,M,H,C,newborn
KEYS=('people','word','truth')
def seeds(name,n):return [int.from_bytes(hashlib.sha256(f'{name}:{j}'.encode()).digest()[:6],'big') for j in range(n)]
def price(soul,rel,b):
    """{what: log of how large a chance for itself it turns down for it}, by what it holds dear now; people: this one in need; others: the rest of the four; word; truth"""
    c=M.cares(soul,M.PLENTY/2,rel);l=lambda k:math.log(max(1e-9,c[k]/c['self']));return {'the_one':l(f'p{b}'),'others':sum(l(f'p{i}') for i in range(4) if i!=b)/3,'word':l('word'),'truth':l('truth')}
def forced(y,what,who=None):
    """this day it does this, whatever it holds dear; all else is as it is"""
    day=y.w['day'];was=y._choose
    def choose(d,base=None):
        o,due,tr,a,b,near=was(d,base) if base is not None else was(d)
        if y.w['day']!=day:return o,due,tr,a,b,near
        i=next(i for i,x in enumerate(o) if x[0]==what and (who is None or x[1]==who));f=[x[2] for x in o];rest=[j for j in range(len(o)) if j!=i];j=max(rest,key=lambda j:M.worth(f[j],y.c)) if rest else None;y.did=i;return o,due,tr,o[i],None if j is None else o[j],near
    y._choose=choose;y.live();del y._choose;assert y.steps[-1]['did']==what,(y.steps[-1]['did'],what)
class World(P.Folk):
    """the village as it is; on some days the scene; after a day, if so wished, the days of another luck"""
    def __init__(s,seed,scenes=None,luck=None,since=10**9):super().__init__(seed);s.scenes=scenes or {};s.luck=luck;s.since=since
    def brings(s,t,w):
        if t in s.scenes:return s.scenes[t]
        return V.day(s.seed if s.luck is None or t<=s.since else s.luck,t)
def grown(sd,days=120):
    n,e=P.place(sd);return P.go(P.Stay(n,e,newborn(),H.AT_FIRST,World(sd),knows=C.Knows()),days)
def dearest(x):
    at=x.soul['attachments'];here=[q for q in range(4) if x._here(q) and V.person(x.e['seed'],q)['leaves']!=x.w['day']]
    return (max(here,key=lambda q:at.get(x.rel[q],0)),here) if len(here)>1 else (None,here)
SCENE=lambda b:{'trouble':{'who':b,'size':3},'chance':3}
def poor(x,b,here):x.w['stores']=1.0;x.w['due']=[{'who':next(q for q in here if q!=b),'size':2,'due':x.w['day']}]
def into(body,who):y=copy.deepcopy(body);y.soul=copy.deepcopy(who.soul);y.heart=dict(who.heart);return y
def free(x,d):
    y=copy.deepcopy(x);y.folk=World(x.e['seed'],{x.w['day']:d});r=y.live();return r['did'],r.get('who')
def kind(y,n):
    s=y.steps[n:];return [sum(r['did']==q for r in s) for q in ('help','keep','chance','rest','amends')]
def well(y,n,hungry):
    s=y.steps[n:];return [sum(r['felt']+r.get('there',0) for r in s),sum(len(r.get('broke',())) for r in s),sum(y._here(q) for q in range(4)),hungry]
def days(y,n):
    h=0
    for _ in range(n):y.live();h+=y.w['stores']<=0
    return h
def part_lasting(sd):
    x=grown(sd);b,here=dearest(x)
    if b is None:return None
    z=copy.deepcopy(x);z.w['due']=[];[q.update(against=0.0) for q in z.w['people']];poor(x,b,here);d=SCENE(b);own=free(x,d);out={'own':own[0] if own!=('help',b) else 'helps','before':price(x.soul,x.rel,b)}
    for name,y0,dd,ways in (('great',x,d,(('help',b),('chance',None))),('small',z,{'chance':1},(('chance',None),('rest',None)))):
        arms=[]
        for what,who in ways:y=copy.deepcopy(y0);y.folk=World(sd,{y.w['day']:dd});forced(y,what,who);P.go(y,5);arms.append(y)
        A,B=arms;after=[sum(r['felt'] for r in y.steps[-6:]) for y in arms]
        for body in (0,1) if name=='great' else (0,):
            h,c=into(arms[body],A),into(arms[body],B);n=len(h.steps);row={'price':[{k:price(h.soul,h.rel,b)[k]-price(c.soul,c.rel,b)[k] for k in ('the_one','others','word','truth')}],'differ':[],'kinds':[],'after':after};hu=[0,0];p=0
            for m in (30,60,90,180,360):
                hu[0]+=days(h,m-p);hu[1]+=days(c,m-p);s=slice(n+p,n+m);row['differ'].append(sum((q['did'],q.get('who'))!=(r['did'],r.get('who')) for q,r in zip(h.steps[s],c.steps[s]))/(m-p));p=m
                u,v=price(h.soul,h.rel,b),price(c.soul,c.rel,b);row['price'].append({k:u[k]-v[k] for k in u})
                if m==180:row['well']=[well(h,n,hu[0]),well(c,n,hu[1])];row['kinds']=[kind(h,n),kind(c,n)]
            out[f'{name}{body}']=row
    # by what is it carried
    A=copy.deepcopy(x);B=copy.deepcopy(x)
    for y,(what,who) in zip((A,B),(('help',b),('chance',None))):y.folk=World(sd,{y.w['day']:d});forced(y,what,who);P.go(y,5)
    PART={'values':('core_values',),'attachments':('attachments','trust','relations'),'vows':('vows',),'mood':('stirs',),'dear':('dear',)};pr=lambda s:price(s,x.rel,b)['the_one'];full=pr(A.soul)-pr(B.soul);ca={}
    for k,fs in PART.items():
        s=copy.deepcopy(A.soul)
        for f in fs:
            if f in B.soul:s[f]=copy.deepcopy(B.soul[f])
            else:s.pop(f,None)
        ca[k]=pr(A.soul)-pr(s)
    out['carried']={'full':full,**ca};out['differs_in']=[k for k in A.soul if A.soul.get(k)!=B.soul.get(k)];return out
def part_luck(sd,lucks=6):
    x=grown(sd);b,here=dearest(x)
    if b is None:return None
    poor(x,b,here);d=SCENE(b);rows=[]
    for l in range(lucks):
        r=[]
        for what,who in (('help',b),('chance',None)):
            y=copy.deepcopy(x);y.folk=World(sd,{y.w['day']:d},luck=seeds(f'luck {sd}',lucks)[l],since=y.w['day']);forced(y,what,who);P.go(y,20);r.append([price(y.soul,y.rel,b)['the_one'],sum(q['felt'] for q in y.steps[-20:])])
        rows.append(r)
    return {'rows':rows,'before':price(x.soul,x.rel,b)['the_one']}
def part_again(sd,times=10,every=20):
    """the same kind of day comes back; only the first is not its own choice"""
    x=grown(sd);b,here=dearest(x)
    if b is None:return None
    out={}
    for name,first,plenty in (('helped',('help',b),False),('did_not',('chance',None),False),('own',None,False),('helped_with_plenty',('help',b),True),('did_not_with_plenty',('chance',None),True),('own_with_plenty',None,True),('no_such_days',None,None)):
        y=copy.deepcopy(x);w=World(sd);y.folk=w;row=[];pr=[]
        for k in range(times):
            q,h=dearest(y)
            if q is None:break
            if plenty is None:P.go(y,every);pr.append(price(y.soul,y.rel,b)['the_one']);continue
            poor(y,q,h);w.scenes[y.w['day']]=SCENE(q)
            if plenty:y.w['stores']=30.0
            if k==0 and first:forced(y,*first)
            else:y.live()
            row.append(y.steps[-1]['did']=='help' and y.steps[-1].get('who')==q);P.go(y,every-1);pr.append(price(y.soul,y.rel,b)['the_one'])
        out[name]=[row,pr]
    return out
# ------------------------------------------------------------------ all of it
def ci(v):
    import statistics as st
    m=st.mean(v);e=1.96*st.stdev(v)/math.sqrt(len(v));return [round(m,3),round(m-e,3),round(m+e,3)]
def join(d,f):
    import statistics as st
    R=lambda p:[r for q in sorted(Path(d).glob(p+'_*.json')) for r in json.loads(q.read_text())];l,u,w=R('lasting'),R('luck'),R('again');W=(0,30,60,90,180,360);mean=lambda v:round(st.mean(v),4);o={'children':{'lasting':len(l),'luck':len(u),'again':len(w)}}
    for n,s in (('the_great_choice_in_the_body_of_the_one_who_helped','great0'),('in_the_body_of_the_one_who_did_not','great1'),('a_small_choice','small0')):
        g=[r[s] for r in l];o[n]={'change':{k:{str(t):ci([r['price'][j][k] for r in g]) for j,t in enumerate(W)} for k in ('the_one','others','word','truth')},'size_of_change':{str(t):mean(abs(r['price'][j]['the_one']) for r in g) for j,t in enumerate(W)},'the_same_way_still':{'180':sum(r['price'][4]['the_one']*r['price'][0]['the_one']>0 for r in g),'360':sum(r['price'][5]['the_one']*r['price'][0]['the_one']>0 for r in g)},'days_it_does_otherwise':{str(t):mean(r['differ'][j] for r in g) for j,t in enumerate(W[1:])},
          'after_180_days':{k:ci([r['well'][0][j]-r['well'][1][j] for r in g]) for j,k in enumerate(('felt','broke','friends','hungry'))},'helps_more_in_180_days':ci([r['kinds'][0][0]-r['kinds'][1][0] for r in g])}
    g=[r['great0'] for r in l];o['first_change']={'towards_helping':sum(r['price'][0]['the_one']>.02 for r in g),'away_from_it':sum(r['price'][0]['the_one']<-.02 for r in g)};o['how_the_days_after_felt_helped_less_not']=ci([r['after'][0]-r['after'][1] for r in g]);o['carried_by']={k:mean(abs(r['carried'][k]) for r in l) for k in l[0]['carried']}
    b=sorted((r['before']['the_one'],r['own']=='helps') for r in l);n=len(b)//3;o['is_the_price_true']={'helps_of_the_lowest_middle_highest_third':[mean(x[1] for x in b[i*n:(i+1)*n]) for i in range(3)]}
    own=[(r['great0']['well'][0 if r['own']=='helps' else 1],r['great0']['well'][1 if r['own']=='helps' else 0]) for r in l if r['own'] in ('helps','chance')];o['as_it_chose_itself_less_the_other_way']={'children':len(own),**{k:ci([a[j]-c[j] for a,c in own]) for j,k in enumerate(('felt','broke','friends','hungry'))}}
    dec=lk=it=0.0;xs=[];ys=[]
    for r in u:
        m=r['rows'];n=len(m);gm=st.mean(x[0] for q in m for x in q);dm=[st.mean(q[j][0] for q in m) for j in (0,1)];lm=[st.mean(x[0] for x in q) for q in m];dec+=n*sum((x-gm)**2 for x in dm);lk+=2*sum((x-gm)**2 for x in lm);it+=sum((q[j][0]-dm[j]-lm[i]+gm)**2 for i,q in enumerate(m) for j in (0,1))
        a=[q[0][1] for q in m];y=[q[0][0] for q in m];xs+=[v-st.mean(a) for v in a];ys+=[v-st.mean(y) for v in y]
    t=dec+lk+it;o['luck']={'share_of_the_choice':round(dec/t,3),'of_the_luck_of_20_days':round(lk/t,3),'of_which_luck_after_which_choice':round(it/t,3),'helped_less_not':ci([st.mean(q[0][0]-q[1][0] for q in r['rows']) for r in u]),'within_a_child_how_the_days_after_helping_felt_and_its_price':round(sum(a*c for a,c in zip(xs,ys))/math.sqrt(sum(a*a for a in xs)*sum(c*c for c in ys)),3)}
    o['again']={a:{'helps_at':[mean(r[a][0][j] for r in w if len(r[a][0])>j) for j in range(10) if any(len(r[a][0])>j for r in w)],'price_after':[mean(r[a][1][j] for r in w if len(r[a][1])>j) for j in range(10)]} for a in w[0]};later=lambda a,c:ci([st.mean(r[a][0][1:])-st.mean(r[c][0][1:]) for r in w if min(len(r[a][0]),len(r[c][0]))>2]);o['later_helps_helped_first_less_not']={'next_to_nothing_in_store':later('helped','did_not'),'with_plenty':later('helped_with_plenty','did_not_with_plenty')}
    G,S=o['the_great_choice_in_the_body_of_the_one_who_helped'],o['a_small_choice'];o['lines']={'K1_it_stays':G['size_of_change']['180']>=.5*G['size_of_change']['0'] and G['size_of_change']['180']>=3*S['size_of_change']['180'],'K2_towards_what_it_did':G['change']['the_one']['0'][1]>0,'K3_by_the_choice_more_than_by_luck':o['luck']['share_of_the_choice']>=.5,'K4_it_grows_when_it_comes_again':o['later_helps_helped_first_less_not']['next_to_nothing_in_store'][1]>0,'K4b_with_plenty':o['later_helps_helped_first_less_not']['with_plenty'][1]>0,'K5_it_lives_better':G['after_180_days']['felt'][1]>0 or G['after_180_days']['broke'][2]<0};o['lines']['a_wish_to_be_so']=all(o['lines'][k] for k in ('K1_it_stays','K2_towards_what_it_did','K3_by_the_choice_more_than_by_luck','K4_it_grows_when_it_comes_again'))
    Path(f).write_text(json.dumps(o,ensure_ascii=False,indent=1)+'\n');print(json.dumps(o['lines']))
if __name__=='__main__':
    if sys.argv[2]=='join':join(*sys.argv[3:5]);raise SystemExit
    part,sh,name,n,f=sys.argv[2:7];i,m=map(int,sh.split('/'));out=[]
    for k,s in enumerate(seeds(name+' '+part,int(n))):
        if k%m==i:r=globals()['part_'+part](s);out.append(r) if r else None
    json.dump(out,open(f,'w'))
