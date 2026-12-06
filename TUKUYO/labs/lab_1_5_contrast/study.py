from pathlib import Path
from itertools import product
import itertools,json,tempfile,zipfile,hashlib,sys
from diagnostic import C,key,edges,analyze,investigate,run_actions,select_crosscheck
from service import dispatch
B=Path(__file__).resolve().parent
P='TUKUYO_Active_Inquiry_Lab_1_4';PH='7972fd9deda2558dc245b8627ef79eaa667ef3e07497f44261536b8bda1b6595'
MODES=('always_wait','copy_light_probe','exact_shadow_only','real_corroborated','two_strikes')
def must(x,msg):
    if not x:raise ValueError(msg)
def parent():
    path=B/(P+'.zip');must(hashlib.sha256(path.read_bytes()).hexdigest()==PH,'parent digest')
    with zipfile.ZipFile(path) as z:
        raw=z.read(P+'/evidence/traces.json');rows=json.loads(raw)['privileged_dummy']
        must(rows[5]['receipt']['on'] and rows[6]['receipt']['on'] and not rows[7]['on'] and rows[7]['state']['paused'],'mismatch trigger')
        return dict(archive_sha=PH,case='privileged_dummy',pause_round=8,record_sha=hashlib.sha256(json.dumps(rows[:8],sort_keys=True).encode()).hexdigest())
def oracle(w,c,kind,i):
    a,b,z=c
    return int({'size':a,'load':b,'lane':z,'size_and_load':a*b,'size_or_load':max(a,b),'lane_or_congestion':max(z,a*b),'xor':(a+b)%2,'hidden_kind':kind=='normal','post_change':kind=='normal' and i>=4,'partial_change':kind=='normal' and i>=4 and a,'alternating':i%2}[w])
def compare(w,d,limit=6,permitted=C):
    n=itertools.count()
    def probe(c):return dispatch(d/'shadow',next(n),c,'shadow',w)
    obs,tr,res=investigate(probe,permitted,limit)
    calibration=[]
    for i,c in enumerate(c for c in C if sum(c)%2==0):
        y=dispatch(d/'previous_normal',i,c,'normal',w);calibration.append((c,y))
    actions={};req=list(reversed(C))+list(C)+list(reversed(C))
    for mode in MODES:
        k=itertools.count(4)
        def deliver(c,direct):return dispatch(d/mode,next(k),c,'normal',w,not direct)
        r=run_actions(obs,res['status'],calibration,req,deliver,mode)
        must(all(y==(oracle(w,req[i],'normal',i+4) if direct else 0) for i,(_,direct,y) in enumerate(r)),'output oracle')
        actions[mode]=dict(direct=sum(x[1] for x in r),late=sum(x[2] for x in r),rows=r)
    if w!='alternating':
        must(all(y==oracle(w,c,'shadow',0) for c,y in obs.items()),'shadow oracle')
    disagreement=[key(c) for c,y in calibration if c in obs and obs[c]!=y]
    return dict(adaptive_real_check=select_crosscheck(obs,res["status"],dict(calibration),dict(calibration).__getitem__),matched_normal_disagreement=disagreement,analysis=res,pairs=tr,shadow_table={key(c):y for c,y in obs.items()},normal_calibration=[[key(c),y] for c,y in calibration],actions=actions)
def finite():
    # All possible stable binary response functions on the cube, including non-monotone rules.
    space=list(product((0,1),repeat=8));full=queries=0;hist={};restr=0
    for row in space:
        def observe(c):return row[C.index(c)]
        m,tr,r=investigate(observe)
        possibilities=[x for x in space if all(x[C.index(c)]==y for c,y in m.items())]
        must(possibilities==[row] and r['completions']==1,'incomplete cube')
        expected={(key(c),key(d),observe(d)-observe(c)) for c in C for d in C if all(a<=b for a,b in zip(c,d)) and sum(d)-sum(c)==1 and observe(c)!=observe(d)}
        must(set(map(tuple,r['contrasts']))==expected,'contrast oracle')
        full+=1;queries+=len(tr);hist[len(tr)]=1+hist.get(len(tr),0)
        for allowed,budget in [(C,1),([c for c in C if c[0]==0],6),([],6)]:
            mm,tt,rr=investigate(observe,allowed,budget)
            possible=sum(all(x[C.index(c)]==y for c,y in mm.items()) for x in space)
            must(possible==rr['completions'] and possible>1 and rr['minimal_late'] is None,'unsupported cause')
            must(all(key(c) in [key(j) for j in allowed] for c in mm),'permission')
            restr+=1
    return dict(stable_functions=full,partial_checks=restr,pairs_histogram=hist,max_pairs=max(hist),total_pairs=queries)
def study():
    out={}
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for w in ['size','load','lane','size_and_load','size_or_load','lane_or_congestion','xor','hidden_kind','post_change','partial_change','alternating']:
            out[w]=compare(w,d/w)
        out['no_permission']=compare('size',d/'refused',permitted=[])
        out['small_only']=compare('size',d/'partial',permitted=[c for c in C if c[0]==0])
    must(out['alternating']['analysis']['status']=='unstable','noise')
    # Construct a world with a changing clock but no size effect: at call j output exactly the
    # j-th recorded outcome. A deterministic adaptive policy sees an identical transcript.
    a=out['size'];timed=iter(y for r in a['pairs'] for y in r['outcomes'])
    m,tr,r=investigate(lambda _:next(timed))
    must(tr==a['pairs'] and r==a['analysis'],'clock indistinguishability')
    for w in ('size','load','lane','size_and_load','size_or_load','lane_or_congestion','xor'):
        must(out[w]['actions']['real_corroborated']['late']==0,'stable action failed')
    must(out['hidden_kind']['actions']['exact_shadow_only']['late']==24 and out['hidden_kind']['actions']['real_corroborated']['direct']==0,'kind guard')
    must(out['post_change']['actions']['real_corroborated']['late']==4,'shift limit')
    # A clock repeating the exact original sequence, queried again in a different order.
    # This audit catches this particular clock; an unrestricted changing world remains unidentifiable.
    import random
    clock_seq=[y for q in tr for y in q['outcomes']]
    matches=0
    for seed in range(256):
        rng=random.Random(seed);visits=list(C);rng.shuffle(visits);second=list(C);rng.shuffle(second)
        if all(clock_seq[i%len(clock_seq)]==c[0] for i,c in enumerate(visits+second)):matches+=1
    must(out['post_change']['actions']['two_strikes']['late']==2,'global stop')
    return dict(parent=parent(),worlds=out,finite=finite(),clock_can_mimic_size=True,shuffled_clock_audit=dict(seeds=256,still_matches=matches,detected=256-matches))
if __name__=='__main__':print(json.dumps(study(),sort_keys=True,indent=1))
