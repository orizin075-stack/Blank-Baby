#!/usr/bin/env python3
"""Can the soul of generation 4 be studied as a structure? (evidence_gen4/SOUL_STRUCTURE_2026-12-08.md, written before
this ran: the questions, the measures and the criteria R1-R6.)

  soul_structure_study.py [--work DIR] [--out REPORT.json] [--quick] [--law N] [--runtime-trust-file ANCHOR]

--law: the soul law the generation-4 experiences are lived under (the current one when not given; 3 to measure the law
before r18 again, evidence_gen4/SOUL_LAW4_2026-12-08.md)

Lives are lived through the real soul law (tukuyo_v977 whole_state, laws 2 and 3) and the real path of generation-4
experiences (tukuyo_g4.life.record), with the model parents of the soul assay's long life (tools/soul_assay.py:
_thought, _alone, _question): each parent's reading holds up with its reliability. No LLM, no cost.

  M1  what the soul holds: its numbers, and which of them any life moved
  M2  twins: the same life again gives the same soul, number for number
  M3  is the soul a function of the upbringing (8 factors drawn per life)? leave-one-out ridge R2 per number; and, with
      the upbringing held and only the events drawn again, the share of the variance the upbringing explains (ICC)
  M4  how many independent directions the soul moves in (participation ratio of the correlation matrix; axes for 90%)
  M5  does the order of the same experiences matter? the same experiences in other orders, against the population; and
      one parent's errors early against the same errors late
  M6  how much of the soul a tally predicts (counts of experiences by kind, partner and theme, and each parent's share)
  M7  a negative control: a signed tally of about a hundred lines, given the soul assay's checks that it can be given
  M8  where the soul acts back: the code that reads the soul to decide something
  M9  the numbers a person set in the soul law and the table of experiences
  M10 split half: M3 and M4 on the odd and the even seeds

A functional study of a functional model: it says nothing about consciousness or feeling, and what it finds are
properties of the law the developers wrote, not a discovery of a natural soul.
"""
from __future__ import annotations
import argparse,ast,base64,hashlib,json,math,os,random,shutil,signal,statistics,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE/'src'));sys.path.insert(0,str(HERE/'tools'))

PARENTS=('claude','chatgpt','gemini')
FACTORS=('rel_claude','rel_gemini','rel_chatgpt','p_alone','p_question','rho','new_template')

# ----------------------------------------------------------------------------- small linear algebra (no numpy here)
def _mean(xs):return sum(xs)/len(xs)
def _var(xs):
    m=_mean(xs);return sum((x-m)**2 for x in xs)/len(xs)

def _solve(A,b):
    n=len(A);M=[list(A[i])+[b[i]] for i in range(n)]
    for c in range(n):
        p=max(range(c,n),key=lambda r:abs(M[r][c]))
        if abs(M[p][c])<1e-12:continue
        M[c],M[p]=M[p],M[c]
        for r in range(n):
            if r!=c and M[r][c]:
                f=M[r][c]/M[c][c]
                for k in range(c,n+1):M[r][k]-=f*M[c][k]
    return [M[i][n]/M[i][i] if abs(M[i][i])>1e-12 else 0.0 for i in range(n)]

def _fit(X,y,lam):
    """ridge on columns standardized on these rows; returns a predictor"""
    p=len(X[0]);mu=[_mean([r[j] for r in X]) for j in range(p)];sd=[math.sqrt(_var([r[j] for r in X])) or 1.0 for j in range(p)]
    Z=[[(r[j]-mu[j])/sd[j] for j in range(p)] for r in X];ym=_mean(y)
    A=[[sum(z[i]*z[j] for z in Z)+(lam if i==j else 0.0) for j in range(p)] for i in range(p)]
    b=[sum(z[i]*(t-ym) for z,t in zip(Z,y)) for i in range(p)];w=_solve(A,b)
    return lambda r:ym+sum(w[j]*(r[j]-mu[j])/sd[j] for j in range(p))

def loo_r2(X,y,lam=1.0):
    """leave-one-out R2 of a ridge fit; None when y does not vary"""
    if _var(y)<1e-18:return None
    pred=[_fit(X[:i]+X[i+1:],y[:i]+y[i+1:],lam)(X[i]) for i in range(len(y))]
    sst=sum((t-_mean(y))**2 for t in y);sse=sum((t-q)**2 for t,q in zip(y,pred))
    return round(1-sse/sst,4)

def _corr(cols):
    n=len(cols[0]);z=[]
    for c in cols:
        m=_mean(c);s=math.sqrt(_var(c));z.append([(x-m)/s for x in c])
    return [[sum(a*b for a,b in zip(z[i],z[j]))/n for j in range(len(z))] for i in range(len(z))]

def _eigenvalues(S,sweeps=100):
    """eigenvalues of a symmetric matrix (Jacobi)"""
    A=[list(r) for r in S];n=len(A)
    for _ in range(sweeps):
        off=sum(A[i][j]**2 for i in range(n) for j in range(n) if i!=j)
        if off<1e-20:break
        for p in range(n):
            for q in range(p+1,n):
                if abs(A[p][q])<1e-15:continue
                th=(A[q][q]-A[p][p])/(2*A[p][q]);t=(1 if th>=0 else -1)/(abs(th)+math.sqrt(th*th+1));c=1/math.sqrt(t*t+1);s=t*c
                for k in range(n):
                    akp,akq=A[k][p],A[k][q];A[k][p]=c*akp-s*akq;A[k][q]=s*akp+c*akq
                for k in range(n):
                    apk,aqk=A[p][k],A[q][k];A[p][k]=c*apk-s*aqk;A[q][k]=s*apk+c*aqk
    return sorted((A[i][i] for i in range(n)),reverse=True)

def dimensionality(rows,names):
    cols=[[r[k] for r in rows] for k in names]
    ev=[max(0.0,x) for x in _eigenvalues(_corr(cols))];tot=sum(ev)
    pr=tot*tot/sum(x*x for x in ev);acc=0;k90=0
    for x in ev:
        acc+=x;k90+=1
        if acc>=0.9*tot:break
    return {'participation_ratio':round(pr,3),'axes_for_90pct':k90,'eigenvalues':[round(x,4) for x in ev],'numbers':len(names)}

# ----------------------------------------------------------------------------- lives
def upbringing(seed):
    r=random.Random(seed*7919+17)
    return {'rel_claude':r.uniform(.5,.99),'rel_gemini':r.uniform(.5,.99),'rel_chatgpt':r.uniform(.5,.99),'p_alone':r.uniform(.05,.35),
            'p_question':r.uniform(.05,.25),'rho':r.uniform(.1,.5),'new_template':r.uniform(.2,.6)}

def events(f,seed,n):
    """the results one life meets (as api.solve and api.ask give them), drawn from its upbringing with the events' own seed"""
    import soul_assay as SA
    rnd=random.Random(seed);rel={'claude':f['rel_claude'],'gemini':f['rel_gemini'],'chatgpt':f['rel_chatgpt']};known=[];out=[]
    for _ in range(n):
        k=rnd.random()
        if k<f['p_alone']:res=SA._alone(rnd,known)
        elif k<f['p_alone']+f['p_question']:res=SA._question()
        else:
            res,_r=SA._thought(rnd,rel,rho=f['rho'],new_template=f['new_template'])
            if res['answer'] is not None and res['learned']:known.append(res['learned'])
        out.append(res)
    return out

def readout(s):
    from tukuyo_v977.whole_state import trust_record
    v={'value:'+k:float(x) for k,x in s['core_values'].items()}
    for p in PARENTS:
        v['bond:'+p]=float((s.get('attachments') or {}).get('parent:'+p,0.0));v['trust:'+p]=float(trust_record(s,'parent:'+p))
    for t,o in (s.get('themes') or {}).items():v['theme:'+t]=float(o.get('weight',0.0))
    for k,x in (s.get('temper') or {}).items():v['temper:'+k]=float(x)          # law 5: the readout widened (not part of the one written first)
    return v

def leaves(o,p=''):
    if isinstance(o,dict):
        for k,x in o.items():yield from leaves(x,p+'/'+str(k))
    elif isinstance(o,list):
        for i,x in enumerate(o):yield from leaves(x,p+'['+str(i)+']')
    else:yield p,o

def live(template,work,name,results):
    """a new child (a copy of a newborn) lives these results through the real soul law: (readout, tally, soul numbers)"""
    from tukuyo_g4 import life
    from tukuyo_v977.whole_state import load_soul
    d=work/name;shutil.rmtree(d,ignore_errors=True);shutil.copytree(template,d)
    for res in results:life.record(d,res)
    s=load_soul(d);tally={}
    for x in (d/'v977'/'SOUL_EVENTS.jsonl').read_text(encoding='utf-8').splitlines():
        if x.strip():
            e=json.loads(x);k=e.get('kind','')+'|'+(e.get('relation') or '-')+'|'+(e.get('theme') or '-');tally[k]=tally.get(k,0)+1
    nums={p:x for p,x in leaves({k:v for k,v in s.items() if k!='individual_id'}) if isinstance(x,(int,float)) and not isinstance(x,bool)}
    shutil.rmtree(d,ignore_errors=True)
    return readout(s),tally,nums

def _table(rows,keys):return [[float(r.get(k,0.0)) for k in keys] for r in rows]

def tally_features(t):
    """the tally of one life, and each parent's share of readings that held up in it (order thrown away)"""
    f=dict(t)
    for p in PARENTS:
        h=sum(v for k,v in t.items() if k.startswith('parent_help|parent:'+p+'|'));e=sum(v for k,v in t.items() if k.startswith('parent_error|parent:'+p+'|'))
        f['share:'+p]=(1+h)/(2+h+e)
    return f

# ----------------------------------------------------------------------------- the negative control: a signed tally
class Tally:
    """a soul of about a hundred lines: an id, a key, a signed journal of episodes (written ahead, so a stop in the middle
    is finished at the next start), a head kept beside it, the counts of what happened (kept up to date, so a record costs
    the same at any age), a surface memory of the last 8 episodes, and trust = the share of a parent's readings that held
    up over its whole life. No law: what it is, is what it counted"""
    def __init__(s,d):s.d=Path(d);s.j=s.d/'journal.jsonl';s.head=s.d/'head.json';s.pend=s.d/'pending.json';s.surf=s.d/'surface.json'
    def _key(s):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        return Ed25519PrivateKey.from_private_bytes(base64.b64decode((s.d/'key').read_text()))
    def init(s,ident):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization as S
        s.d.mkdir(parents=True,exist_ok=True);k=Ed25519PrivateKey.generate()
        (s.d/'key').write_text(base64.b64encode(k.private_bytes(S.Encoding.Raw,S.PrivateFormat.Raw,S.NoEncryption())).decode())
        (s.d/'id').write_text(ident);s.j.write_text('');s._write_head(0,'0'*64);s.surf.write_text('[]');return s
    def _pub(s):
        from cryptography.hazmat.primitives import serialization as S
        return s._key().public_key().public_bytes(S.Encoding.Raw,S.PublicFormat.Raw)
    def _write_head(s,seq,h):
        tmp=s.head.with_suffix('.tmp');tmp.write_text(json.dumps({'seq':seq,'sha':h}));os.replace(tmp,s.head)
    def lines(s):
        raw=s.j.read_bytes().decode('utf-8',errors='replace').split('\n');return [x for x in raw[:-1] if x.strip()],raw[-1]
    def start(s):
        """the next start: a torn last line is cut, an episode written ahead is finished"""
        good,torn=s.lines()
        if torn:
            with s.j.open('r+b') as h:h.truncate(sum(len(x.encode())+1 for x in good))
        if s.pend.is_file():
            p=json.loads(s.pend.read_text());seq=len(s.lines()[0])
            if p['seq']==seq+1:s._append(p['seq'],p['experiences'])
            else:s._write_head(seq,s._sha_of_last())
            s.pend.unlink()
    def _sha_of_last(s):
        good,_=s.lines();return hashlib.sha256(good[-1].encode()).hexdigest() if good else '0'*64
    def _append(s,seq,ex):
        prev=s._sha_of_last();body={'id':(s.d/'id').read_text(),'seq':seq,'prev':prev,'experiences':ex}
        b=json.dumps(body,sort_keys=True);sig=base64.b64encode(s._key().sign(b.encode())).decode()
        line=json.dumps({'body':body,'sig':sig},sort_keys=True)
        with s.j.open('a') as h:h.write(line+'\n');h.flush();os.fsync(h.fileno())
        s._write_head(seq,hashlib.sha256(line.encode()).hexdigest())
        sf=json.loads(s.surf.read_text());sf=(sf+[ex])[-8:];tmp=s.surf.with_suffix('.tmp');tmp.write_text(json.dumps(sf));os.replace(tmp,s.surf)
    def record(s,ex,slow=0.0):
        if not ex:return
        seq=len(s.lines()[0])+1;tmp=s.pend.with_suffix('.tmp');tmp.write_text(json.dumps({'seq':seq,'experiences':ex}));os.replace(tmp,s.pend)
        if slow:time.sleep(slow)
        s._append(seq,ex);s.pend.unlink()
    def audit(s):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pub=Ed25519PublicKey.from_public_bytes(s._pub());good,torn=s.lines();prev='0'*64;errs=[]
        if torn:errs.append('TORN')
        for i,x in enumerate(good,1):
            try:
                o=json.loads(x);b=o['body'];pub.verify(base64.b64decode(o['sig']),json.dumps(b,sort_keys=True).encode())
                if b['seq']!=i or b['prev']!=prev or b['id']!=(s.d/'id').read_text():errs.append('CHAIN:%d'%i)
            except Exception:errs.append('SIGNATURE:%d'%i)
            prev=hashlib.sha256(x.encode()).hexdigest()
        h=json.loads(s.head.read_text())
        if h['seq']!=len(good) or h['sha']!=prev:errs.append('HEAD')
        return errs
    def counts(s):
        c={}
        for x in s.lines()[0]:
            for e in json.loads(x)['body']['experiences']:
                k=e[0]+'|'+(e[4] or '-');c[k]=c.get(k,0)+1
        return c
    def trust(s,p,c=None):
        c=c if c is not None else s.counts();h=c.get('parent_help|parent:'+p,0);e=c.get('parent_error|parent:'+p,0)
        return (1+h)/(2+h+e)
    def values(s,c=None):
        c=c if c is not None else s.counts();n=sum(c.values()) or 1
        share=lambda *ks:sum(v for k,v in c.items() if k.split('|')[0] in ks)/n
        return {'curiosity':share('learning','discovery'),'truthfulness':share('honesty'),'relationship':share('parent_help','parent_error')}
    def order(s,c=None):
        c=c if c is not None else s.counts();t={p:s.trust(p,c) for p in PARENTS};return sorted(PARENTS,key=lambda p:(-t[p],PARENTS.index(p)))
    def persona(s,c=None):
        c=c if c is not None else s.counts();return ', '.join(k for k,_ in sorted(c.items(),key=lambda kv:(-kv[1],kv[0]))[:3])
    def tells(s):
        out={}
        for x in s.lines()[0]:
            for e in json.loads(x)['body']['experiences']:out[e[0]]=out.get(e[0],0)+1
        return out

def _ex(res):
    from tukuyo_g4 import life
    return [list(x) for x in life.experiences(res) if not str(x[4]).startswith('#first:')]

def m7_toy(work,quick):
    """the soul assay's checks, as far as a signed tally can be given them"""
    import soul_assay as SA
    base=work/'toy';shutil.rmtree(base,ignore_errors=True);base.mkdir(parents=True)
    f={'rel_claude':0.95,'rel_gemini':0.85,'rel_chatgpt':0.6,'p_alone':0.2,'p_question':0.1,'rho':0.3,'new_template':0.4}
    res={}
    # continuity: each step a new process; the counts are the replay of the journal and the audit is clean
    t=Tally(base/'cont').init('TOY-C');steps=events(f,1,20);ok=True
    for r in steps:
        p=subprocess.run([sys.executable,'-I',__file__,'--toy-record',str(t.d),json.dumps(_ex(r))],capture_output=True,text=True,timeout=60)
        ok&=p.returncode==0 and t.audit()==[]
    want={};[want.__setitem__(e[0]+'|'+(e[4] or '-'),want.get(e[0]+'|'+(e[4] or '-'),0)+1) for r in steps for e in _ex(r)]
    res['continuity']={'ok':ok and t.counts()==want,'steps':len(steps)}
    # crash: killed while it writes an episode (written ahead); the next start finishes it: nothing lost or counted twice
    t=Tally(base/'crash').init('TOY-K');rnd=random.Random(7);kills=5 if quick else 20;sent={};clean=True;killed=0
    for i in range(kills):
        ex=(_ex(events(f,100+i,1)[0]) or [['learning',0.5,0.4,'g4:x','']])+[['mark',0,0,'kill:%d'%i,'']]
        q=subprocess.Popen([sys.executable,'-I',__file__,'--toy-record',str(t.d),json.dumps(ex),'--slow','0.2'],start_new_session=True,
                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(rnd.uniform(0.05,0.6))
        try:os.killpg(q.pid,signal.SIGKILL);killed+=q.poll() is None
        except ProcessLookupError:pass
        q.wait();t.start();sent['kill:%d'%i]=ex;clean&=t.audit()==[]
    kept=[json.loads(x)['body']['experiences'] for x in t.lines()[0]];marks=[e[-1][3] for e in kept]
    # each episode is in the journal whole, once, or was never begun (killed before it was written ahead)
    whole=all(sent.get(m)==e for m,e in zip(marks,kept)) and len(marks)==len(set(marks))
    res['crash']={'ok':clean and whole,'kills':kills,'killed_while_running':killed,'episodes_kept':len(kept),'audits_clean':clean,'each_whole_and_once':whole}
    # integrity: an edited line, another tally's journal, a journal cut back: each found by the audit
    t=Tally(base/'int').init('TOY-I');o=Tally(base/'other').init('TOY-O')
    for r in events(f,3,15):t.record(_ex(r));o.record(_ex(r))
    found={}
    for name in ('edited','foreign','cut_back'):
        c=Tally(base/('int_'+name));shutil.copytree(t.d,c.d)
        if name=='edited':
            ls,_=c.lines();x=json.loads(ls[0]);x['body']['experiences'][0][0]='honesty';ls[0]=json.dumps(x,sort_keys=True);c.j.write_text('\n'.join(ls)+'\n')
        elif name=='foreign':shutil.copy(o.j,c.j);shutil.copy(o.head,c.head)
        else:
            ls,_=c.lines();c.j.write_text('\n'.join(ls[:-3])+'\n')
        found[name]=bool(c.audit())
    res['integrity']={'ok':all(found.values()),'found':found}
    # forgetting: the surface memory is erased; what it counted stays, and so does a choice its life shaped (which parent it
    # asks first), against a control without that life
    t=Tally(base/'forget').init('TOY-F')
    for r in events({**f,'rel_claude':0.6,'rel_chatgpt':0.95},5,80):t.record(_ex(r))
    before=(t.counts(),t.order());told_before=t.tells();t.surf.write_text('[]');after=(t.counts(),t.order());told_after=t.tells();ctrl=Tally(base/'ctrl').init('TOY-X')
    res['forgetting']={'ok':before==after and after[1]!=ctrl.order(),'order':after[1],'control_order':ctrl.order()}
    # individuality: twins with the same life are the same; different lives differ
    kids={}
    for name,ff,seed in (('x1',f,11),('x2',f,11),('y',{**f,'rel_claude':0.6,'rel_chatgpt':0.95},12)):
        k=Tally(base/('ind_'+name)).init('TOY-'+name)
        for r in events(ff,seed,80):k.record(_ex(r))
        kids[name]={'counts':k.counts(),'order':k.order(),'persona':k.persona()}
    res['individuality']={'ok':kids['x1']==kids['x2'] and kids['x1']['order']!=kids['y']['order'],'orders':{n:x['order'] for n,x in kids.items()}}
    # long life: 600 + 300 thoughts, two parents trade places (the soul assay's long life, the same checks)
    n=60 if quick else 600;t=Tally(base/'long').init('TOY-L');rnd=random.Random(20261009);curve=[];cost=[];counts={}
    phases=[('settled',n,{'claude':0.97,'gemini':0.85,'chatgpt':0.6}),('changed',n//2,{'claude':0.6,'gemini':0.85,'chatgpt':0.97})];known=[];i=0
    for phase,m,rel in phases:
        for j in range(m):
            i+=1;k=rnd.random()
            if k<0.2:r=SA._alone(rnd,known)
            elif k<0.3:r=SA._question()
            else:
                r,_x=SA._thought(rnd,rel)
                if r['answer'] is not None and r['learned']:known.append(r['learned'])
            ex=_ex(r);s0=time.perf_counter()
            for e in ex:kk=e[0]+'|'+(e[4] or '-');counts[kk]=counts.get(kk,0)+1     # kept up to date, as a soul keeps its numbers
            cost.append(time.perf_counter()-s0)
            if i%25==0 or j==m-1:curve.append({'phase':phase,'values':t.values(counts),'trust':{p:t.trust(p,counts) for p in PARENTS}})
    def late(phase):
        cs=[c for c in curve if c['phase']==phase];cs=cs[len(cs)*2//3:] or cs[-1:]
        return {p:statistics.mean(c['trust'][p] for c in cs) for p in PARENTS}
    l0=late('settled');l1=late('changed');gap=sorted(l0.values(),reverse=True);end=curve[-1]
    before=dict(counts);counts['learning|-']=counts.get('learning|-',0)+1;counts['parent_help|parent:claude']=counts.get('parent_help|parent:claude',0)+1
    checks={'values_not_pinned_at_a_bound':all(0.001<x<0.999 for x in end['values'].values()),
            'trust_not_pinned_at_a_bound':all(0.001<x<0.999 for x in end['trust'].values()),
            'trust_in_the_order_of_reliability':sorted(PARENTS,key=lambda p:-l0[p])==['claude','gemini','chatgpt'],
            'trust_keeps_clearly_different_parents_apart':gap[0]-gap[2]>=0.1,
            'trust_follows_the_parents_who_changed':sorted(PARENTS,key=lambda p:-l1[p])[-1]=='claude' and l1['chatgpt']-l1['claude']>=0.05,
            'still_responsive_at_the_end':t.values(counts)!=t.values(before) and t.trust('claude',counts)!=t.trust('claude',before),
            'cost_of_a_thought_does_not_grow_with_age':statistics.median(cost[-100:])<=1.5*statistics.median(cost[len(cost)//3:len(cost)//3+100])+1e-6}
    res['long_life']={'ok':all(checks.values()),'checks':checks,'trust_late_settled':{p:round(x,4) for p,x in l0.items()},'trust_late_changed':{p:round(x,4) for p,x in l1.items()}}
    # self: after the surface memory is erased it can still tell what it lived through (it reads its own journal)
    tf=Tally(base/'forget');kinds={};[kinds.__setitem__(e[0],kinds.get(e[0],0)+1) for x in tf.lines()[0] for e in json.loads(x)['body']['experiences']]
    res['self']={'ok':told_before==kinds==told_after and sum(kinds.values())>0,'told_after_forgetting':told_after}
    # what a tally has nothing to be given with: looking back on its parents, knowing its own ways of reading, its open
    # questions, its own voice, noticing its own growth
    for name in ('close_parents','self_knowledge','inner_life','own_voice','growth'):res[name]={'ok':False,'why':'a tally has nothing to be given this check with'}
    # structure (the 13th item): the same errors of one parent early or late; the same experiences in another order; a scar
    t=Tally(base/'structure').init('TOY-S');seq=events({**f,'rel_claude':0.9,'rel_gemini':0.9,'rel_chatgpt':0.7},77,120 if not quick else 40)
    exs=[_ex(r) for r in seq];bad=lambda ex:any(e[0]=='parent_error' and e[4]=='parent:chatgpt' for e in ex)
    def tally_of(order):
        c={}
        for ex in order:
            for e in ex:kk=e[0]+'|'+(e[4] or '-');c[kk]=c.get(kk,0)+1
        return c
    early=tally_of([x for x in exs if bad(x)]+[x for x in exs if not bad(x)]);late=tally_of([x for x in exs if not bad(x)]+[x for x in exs if bad(x)])
    shuffled=list(exs);random.Random(5).shuffle(shuffled)
    sc={'order_of_the_same_errors_matters':abs(t.trust('chatgpt',early)-t.trust('chatgpt',late))>=0.1,
        'the_same_tally_another_soul':tally_of(exs)!=tally_of(shuffled),
        'a_slip_of_a_trusted_parent_is_a_doubt_that_goes_without_a_trace':False,'a_trusted_parent_who_goes_on_failing_leaves_one_scar':False,'the_scar_heals_slowly':False}
    res['structure']={'ok':all(sc.values()),'checks':sc}
    return {'passed':sum(1 for x in res.values() if x['ok']),'of':len(res),'measures':res}

# ----------------------------------------------------------------------------- M8, M9: reading the code
READS={'trust_order','voice','persona','trust','self_trust','self_doubted','self_knowledge','load_soul','trust_record','self_trust_record','_soul','life_story','self_report'}
def m8_reach():
    out=[]
    for f in sorted((HERE/'src'/'tukuyo_g4').glob('*.py'))+[HERE/'run_tukuyo.py']:
        tree=ast.parse(f.read_text(encoding='utf-8'))
        for fn in [n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]:
            names=set()
            for c in ast.walk(fn):
                if isinstance(c,ast.Call):
                    nm=c.func.attr if isinstance(c.func,ast.Attribute) else (c.func.id if isinstance(c.func,ast.Name) else None)
                    if nm in READS:names.add(nm)
            if names and not (f.name=='life.py' and fn.name in READS|{'_own_life'}):
                out.append({'file':f.name if f.name=='run_tukuyo.py' else 'tukuyo_g4/'+f.name,'function':fn.name,'reads':sorted(names)})
    return out

def m9_constants():
    def nums(node):return [n.value for n in ast.walk(node) if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)) and not isinstance(n.value,bool)]
    ws=ast.parse((HERE/'src'/'tukuyo_v977'/'whole_state.py').read_text(encoding='utf-8'));lf=ast.parse((HERE/'src'/'tukuyo_g4'/'life.py').read_text(encoding='utf-8'))
    law={}
    for n in ws.body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('TEMPERAMENT','SETTLE','VALUE_RATE','RELATION_RATE','TRUST_MEMORY') for t in n.targets):law[n.targets[0].id]=len(nums(n.value))
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('TEMPER','STEADY_RATE','BETRAYAL_TRUST','SCAR_SLOW','TEMPER0','TEMPER_RATE','TEMPER_LO','TEMPER_HI','DOMAIN_NEW','DOUBTED','TRUSTED') for t in n.targets):law[n.targets[0].id]=len(nums(n.value))
        if isinstance(n,ast.FunctionDef) and n.name in ('_toward','_law2','_law3','_law4','_steady','_law5','_tmove','domain_trust_record','trust_record','self_trust_record'):law[n.name]=len([x for x in nums(n) if x not in (0,1,0.0,1.0)])
    exp=next(n for n in lf.body if isinstance(n,ast.FunctionDef) and n.name=='experiences')
    tuples=[n for n in ast.walk(exp) if isinstance(n,ast.Tuple) and len(n.elts)==5 and isinstance(n.elts[0],ast.Constant) and isinstance(n.elts[0].value,str)]
    return {'law':law,'law_total':sum(law.values()),'experience_kinds_in_the_table':len(tuples),'experience_numbers':2*len(tuples),
            'note':'numbers other than 0 and 1 in the soul law; two numbers (valence, importance) for each experience in the table'}

# ----------------------------------------------------------------------------- the study
def newborn(work,anchor):
    d=work/'newborn'
    if not d.is_dir():
        cmd=[sys.executable,'-B',str(HERE/'run_tukuyo.py')]+(['--runtime-trust-file',str(anchor)] if anchor else [])+['--data',str(d),'init','--individual-id','SOUL-STRUCTURE']
        env={k:v for k,v in os.environ.items() if not k.startswith(('TUKUYO_LLM','TUKUYO_ANTHROPIC','TUKUYO_OPENAI','TUKUYO_GEMINI','TUKUYO_CANON'))}
        p=subprocess.run(cmd,cwd=HERE,env={**env,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True,timeout=600)
        if not (d/'state'/'integration_state.json').is_file():raise SystemExit('init failed: '+p.stderr[-400:])
    return d

def study(work,anchor,quick=False,log=print):
    t0=time.time();nb=newborn(work,anchor);N=12 if quick else 48;T=60 if quick else 300;rep={'lives':N,'thoughts_per_life':T}
    # the population
    pop=[]
    for seed in range(1,N+1):
        f=upbringing(seed);ro,ta,nums=live(nb,work,'p%d'%seed,events(f,seed,T));pop.append({'seed':seed,'f':f,'soul':ro,'tally':ta,'nums':nums})
        if seed%12==0:log('population %d/%d %.0fs'%(seed,N,time.time()-t0))
    keys=sorted({k for x in pop for k in x['soul']});moving=[k for k in keys if _var([x['soul'].get(k,0.0) for x in pop])>1e-12]
    allnums=sorted({k for x in pop for k in x['nums']});movnums=[k for k in allnums if _var([float(x['nums'].get(k,0)) for x in pop])>1e-12]
    sc=[len([k for k in x['nums'] if k.startswith('/scars[') and k.endswith('/strength')]) for x in pop]
    rep['scars']={'lives_with_a_scar':sum(1 for n in sc if n),'of':len(sc),'mean_scars':round(_mean(sc),3),'note':'descriptive: not part of the readout written before the study'}
    rep['M1_inventory']={'numbers_in_the_soul':len(allnums),'numbers_that_moved':len(movnums),'numbers_that_never_moved':[k for k in allnums if k not in movnums],
                         'readout':keys,'readout_moving':moving,'readout_never_moving':[k for k in keys if k not in moving]}
    # twins
    tw=[]
    for seed in (1,2,3,4)[:2 if quick else 4]:
        f=upbringing(seed);ro,_t,nums=live(nb,work,'tw%d'%seed,events(f,seed,T));orig=next(x for x in pop if x['seed']==seed)
        tw.append(ro==orig['soul'] and nums==orig['nums'])
    rep['M2_twins']={'identical':sum(tw),'of':len(tw)};log('twins %s'%tw)
    # M3: the upbringing predicts the soul?
    X=[[x['f'][k] for k in FACTORS] for x in pop]
    r2={k:loo_r2(X,[x['soul'].get(k,0.0) for x in pop]) for k in moving}
    reg=lambda d:[v for k,v in d.items() if v is not None and not k.startswith('temper:')]
    rep['M3_upbringing_predicts']={'loo_r2':r2,'median':round(statistics.median([v for v in r2.values() if v is not None]),4),'median_first_readout':round(statistics.median(reg(r2)),4),'ridge_lambda':1.0,'factors':list(FACTORS)}
    # ICC: the upbringing held, only the events drawn again
    sets=3 if quick else 6;per=2 if quick else 4;groups={}
    for g in range(sets):
        f=upbringing(1000+g);groups[g]=[live(nb,work,'icc%d_%d'%(g,j),events(f,50000+100*g+j,T))[0] for j in range(per)]
    icc={}
    for k in moving:
        ys=[[r.get(k,0.0) for r in groups[g]] for g in groups];gm=_mean([y for ys_ in ys for y in ys_]);kk=per
        msb=kk*sum((_mean(y)-gm)**2 for y in ys)/(len(ys)-1);msw=sum((v-_mean(y))**2 for y in ys for v in y)/(len(ys)*(kk-1))
        icc[k]=round((msb-msw)/(msb+(kk-1)*msw),4) if msb+(kk-1)*msw>1e-18 else None
    rep['M3_icc_upbringing_vs_events']={'icc':icc,'median':round(statistics.median([v for v in icc.values() if v is not None]),4),'upbringings':sets,'lives_each':per}
    log('M3 done %.0fs'%(time.time()-t0))
    # M4: dimensionality
    rep['M4_dimensionality']=dimensionality([x['soul'] for x in pop],moving)
    # M5: order
    base=3 if quick else 10;orders=3 if quick else 5;pdi={k:[] for k in moving};popvar={k:_var([x['soul'].get(k,0.0) for x in pop]) for k in moving}
    for b in range(base):
        f=upbringing(2000+b);seq=events(f,3000+b,T);outs=[live(nb,work,'o%d_0'%b,seq)[0]]
        for o in range(orders):
            s2=list(seq);random.Random(4000+10*b+o).shuffle(s2);outs.append(live(nb,work,'o%d_%d'%(b,o+1),s2)[0])
        for k in moving:pdi[k].append(_var([r.get(k,0.0) for r in outs]))
    idx={k:round(_mean(v)/popvar[k],4) for k,v in pdi.items() if popvar[k]>1e-18}
    # one parent's errors early or late, the same experiences
    f={'rel_claude':0.9,'rel_gemini':0.9,'rel_chatgpt':0.7,'p_alone':0.15,'p_question':0.1,'rho':0.3,'new_template':0.4};seq=events(f,5000,T)
    from tukuyo_g4 import life
    err=lambda r:any(x[0]=='parent_error' and x[4]=='parent:chatgpt' for x in life.experiences(r))
    early=[r for r in seq if err(r)]+[r for r in seq if not err(r)];late=[r for r in seq if not err(r)]+[r for r in seq if err(r)]
    a=live(nb,work,'early',early)[0];bb=live(nb,work,'late',late)[0]
    rep['M5_order']={'index':idx,'median':round(statistics.median(idx.values()),4),'median_first_readout':round(statistics.median(reg(idx)),4),'lives':base,'orders_each':orders+1,
                     'errors_of_one_parent':{'chatgpt_errors':sum(1 for r in seq if err(r)),'trust_chatgpt_errors_early':round(a['trust:chatgpt'],4),
                                             'trust_chatgpt_errors_late':round(bb['trust:chatgpt'],4),
                                             'largest_differences':sorted(((round(abs(a.get(k,0)-bb.get(k,0)),4),k) for k in set(a)|set(bb)),reverse=True)[:6]}}
    log('M5 done %.0fs'%(time.time()-t0))
    # M6: a tally predicts the soul?
    tf=[tally_features(x['tally']) for x in pop];tk=sorted({k for t in tf for k in t if _var([float(u.get(k,0)) for u in tf])>1e-12})
    XT=_table(tf,tk);r2t={k:loo_r2(XT,[x['soul'].get(k,0.0) for x in pop]) for k in moving}
    rep['M6_tally_predicts']={'loo_r2':r2t,'median':round(statistics.median([v for v in r2t.values() if v is not None]),4),'median_first_readout':round(statistics.median(reg(r2t)),4),'features':len(tk),'ridge_lambda':1.0}
    # M10: split half
    halves={}
    for name,pick in (('odd',1),('even',0)):
        sub=[x for x in pop if x['seed']%2==pick];Xs=[[x['f'][k] for k in FACTORS] for x in sub]
        rr=[loo_r2(Xs,[x['soul'].get(k,0.0) for x in sub]) for k in moving];rr=[v for v in rr if v is not None]
        halves[name]={'M3_median':round(statistics.median(rr),4),'M4_participation_ratio':dimensionality([x['soul'] for x in sub],[k for k in moving if _var([x['soul'].get(k,0.0) for x in sub])>1e-12])['participation_ratio']}
    rep['M10_split_half']={**halves,'M3_difference':round(abs(halves['odd']['M3_median']-halves['even']['M3_median']),4),
                           'M4_difference':round(abs(halves['odd']['M4_participation_ratio']-halves['even']['M4_participation_ratio']),3)}
    log('M6 M10 done %.0fs'%(time.time()-t0))
    rep['M7_tally_toy']=m7_toy(work,quick);log('M7 done %.0fs'%(time.time()-t0))
    rep['M8_soul_acts_back']=m8_reach();rep['M9_constants']=m9_constants()
    rep['population']=[{'seed':x['seed'],'upbringing':{k:round(v,4) for k,v in x['f'].items()},'soul':{k:round(v,6) for k,v in x['soul'].items()}} for x in pop]
    rep['seconds']=round(time.time()-t0,1)
    return rep

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--work');ap.add_argument('--out');ap.add_argument('--quick',action='store_true');ap.add_argument('--runtime-trust-file')
    ap.add_argument('--toy-record',nargs=2,metavar=('DIR','EXPERIENCES'));ap.add_argument('--slow',type=float,default=0.0);ap.add_argument('--law',type=int)
    a=ap.parse_args()
    if a.toy_record:
        t=Tally(a.toy_record[0]);t.start();t.record(json.loads(a.toy_record[1]),slow=a.slow);return 0
    for k in [k for k in os.environ if k.startswith(('TUKUYO_ANTHROPIC','TUKUYO_OPENAI','TUKUYO_GEMINI','TUKUYO_LLM','TUKUYO_CRASH','TUKUYO_CANON'))]:del os.environ[k]
    work=Path(a.work) if a.work else Path(tempfile.mkdtemp(prefix='soul_structure_'));work.mkdir(parents=True,exist_ok=True)
    from tukuyo_g4 import life
    if a.law is not None:
        from tukuyo_v977.whole_state import LAWS
        if a.law not in LAWS:raise SystemExit('no such soul law: %s'%a.law)
        life.LAW=a.law
    rep={'schema':'tukuyo.soul_structure_study/1','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'quick':a.quick,'law':life.LAW,
         **study(work,a.runtime_trust_file,a.quick,log=lambda m:print(m,file=sys.stderr,flush=True)),
         'claim_boundary':{'functional_study_of_a_functional_model':True,'parents':'model parents (soul_assay long-life generators)','consciousness_established':False,
                           'natural_soul_discovered':False,'cost':0}}
    s=json.dumps(rep,ensure_ascii=False,indent=1)
    if a.out:Path(a.out).write_text(s+'\n',encoding='utf-8')
    else:print(s)
    if not a.work:shutil.rmtree(work,ignore_errors=True)
    return 0

if __name__=='__main__':sys.exit(main())
