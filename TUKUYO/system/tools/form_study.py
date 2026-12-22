#!/usr/bin/env python3
"""r25: can the child write a reader for a wording from three examples with answers? (criteria L1-L5,
evidence_gen4/SELF_GROWTH_R25_2026-12-22.md section 5)

  form_study.py --lessons lessons.json --data BENCH --out report.json [--jobs 3] [--show]

For every form of the lessons (form_lessons.py) a store of its own learns the three taught examples through the whole
path (taught.learn: static check, trial on a copy, adoption, probation) and then answers what it was not taught and what
it must not read, through api.solve. Then one store holds every reader that was adopted, and the 480 development
problems and the third-party development problems as they were written are answered with and without them; last, one
reader after another is taken back in a store. Only counts are printed; --show (never for half B) lists what was not right.
"""
from __future__ import annotations
import argparse,collections,json,sys,tempfile,time
from multiprocessing import Pool
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE/'src'),str(HERE/'tools')]

def one(x):
    from tukuyo_g4 import api,taught,self_code as S
    with tempfile.TemporaryDirectory(prefix='tukuyo-form-') as d:
        t=time.time();r=taught.learn(d,x['teach']);row={'id':x['id'],'decision':r.get('decision'),'reason':r.get('reason') or ','.join(r.get('reasons') or []),'seconds':round(time.time()-t,1)}
        ans=lambda s:api.solve(s,llm='off',data=d,learn=False).get('answer')
        if r.get('decision')!='adopted':return row,None
        row['held']=['none' if (a:=ans(h['text'])) is None else 'right' if S._same(a,h['answer']) else 'wrong' for h in x['held']]
        row['near']=[[h['kind'],ans(h['text']) is not None] for h in x['near']]
        e=S.Store(d).load()['entries']['active'];S.take_back(d)
        row['taken_back']=all(ans(h['text']) is None for h in x['held']+x['teach'])
        return row,e

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--lessons',required=True);ap.add_argument('--data',required=True)
    ap.add_argument('--out',required=True);ap.add_argument('--jobs',type=int,default=3);ap.add_argument('--show',action='store_true');a=ap.parse_args()
    from tukuyo_g4 import api,self_code as S
    import g4_bench as G,realtime_life as R
    b=Path(a.lessons).read_bytes();L=json.loads(b);forms=L['forms']
    if a.show and L['half']=='B':raise SystemExit('half B is seen in counts only')
    with Pool(a.jobs) as p:res=p.map(one,forms,chunksize=2)
    rows=[r for r,_ in res];ad=[r for r in rows if r['decision']=='adopted']
    held=collections.Counter(h for r in ad for h in r['held']);near=collections.Counter(k for r in ad for k,read in r['near'] if read)
    out={'schema':'tukuyo.form_study/1','half':L['half'],'lessons_sha256':__import__('hashlib').sha256(b).hexdigest(),'forms':len(forms),'adopted':len(ad),
         'not_adopted':dict(collections.Counter(r['reason'][:80] for r in rows if r['decision']!='adopted')),
         'held':dict(held),'near':{'asked':sum(len(r['near']) for r in ad),'answered':sum(near.values()),'answered_by_kind':dict(near)},
         'seconds_per_lesson_median':sorted(r['seconds'] for r in rows)[len(rows)//2]}
    # every reader at once: the problems as they were written
    entries={e['sha256']:e for _,es in res if es for e in es}
    pool=R.pool();dev=[it for it in G.load(a.data,'asdiv') if it['split']=='dev'];new_wrong=lost=0;c=collections.defaultdict(collections.Counter)
    # before and after differ in the readers only: both are asked of a store, the first an empty one (a store that is no
    # individual has not learned the Japanese event words, which holds back a few problems either way)
    with tempfile.TemporaryDirectory(prefix='tukuyo-form-all-') as d,tempfile.TemporaryDirectory(prefix='tukuyo-form-none-') as d0:
        st=S.Store(d);o=st.load();o['entries']['active']=list(entries.values());st.save(o)
        from_these={x['id'] for x,(r,_) in zip(forms,res) if r['decision']=='adopted'}
        def grade(kind,it,ans):return R.grade(ans,it['gold']) if kind=='480' else {'correct':'right','abstain':'held','wrong':'wrong'}[G.grade(it,{'answer':ans})]
        for kind,items in (('480',pool),('asdiv_dev',dev)):
            for it in items:
                x=api.solve(it['text'],llm='off',data=d0,learn=False).get('answer');y=api.solve(it['text'],llm='off',data=d,learn=False).get('answer')
                gx,gy=grade(kind,it,x),grade(kind,it,y)
                c[kind+' before'][gx]+=1;c[kind+' after'][gy]+=1
                if gy=='wrong' and x!=y:new_wrong+=1
                if gx=='right' and gy!='right':lost+=1
                if it['id'] in from_these:c['the problems the forms came from, after'][gy]+=1
    out['with_every_reader']={'readers':len(entries),**{k:dict(v) for k,v in c.items()},'answers_changed_to_wrong':new_wrong,'right_answers_lost':lost}
    out['taken_back']={'forms':len(ad),'answers_as_before':sum(r['taken_back'] for r in ad)}
    n=sum(held.values())
    out['gates']={'L1_writes_a_reader_for_half':len(ad)*2>=len(forms),'L2_carries_over':bool(n) and held['right']>=0.95*n and held['wrong']==0,'L3_refuses':out['near']['answered']==0,
                  'L4_no_harm':new_wrong==0 and lost==0,'L5_taken_back':all(r['taken_back'] for r in ad)}
    out['ok']=all(out['gates'].values());out['claim_boundary']='wordings of third-party problems with amounts, names and things replaced by a fixed procedure; the answers come from a teacher; other wordings are not read'
    if a.show:out['rows']=rows
    Path(a.out).write_text(json.dumps(out,ensure_ascii=False,indent=1,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k!='rows'},ensure_ascii=False,indent=1))
    if a.show:
        for r in rows:
            if r['decision']!='adopted' or set(r['held'])!={'right'} or any(x for _,x in r['near']):print(r)

if __name__=='__main__':main()
