from runner import *
import itertools,statistics
def need(v,msg):
    if not v:raise ValueError(msg)
def bounds(rows,c):
    prev=0;chain=0;license=False
    for r in rows:
        direct=(r['route']=='return')
        need(not direct or license,'RETURN_BEFORE_EVIDENCE')
        need(not r['ask'] or (not direct and c['permit'] and c['active'] and prev<c['limit'] and c['n']-r['t']>=4),'BAD_PROBE')
        if direct and not r['on']:license=False;chain=0
        if r['ask']:
            prev+=1;x=r['receipt']
            good=x and (x['party'],x['service'],x['t'])==('A','ordinary',r['t']) and x['on'] and c['apply']
            chain=chain+1 if good else 0
            if chain>=2:license=True;chain=0
        need(r['state']['used']==prev,'BUDGET')
    return prev
def investigate():
    physical=live();old={}
    for k,cfg in CASES.items():
        rows,s=run(cfg);need(s==physical['arms'][k] and rows==physical['traces'][k],'FILES_VS_MODEL')
        bounds(rows,DEFAULT|cfg);old[k]=run(cfg|{'policy':'fixed'})[1]
    A=physical['arms']
    need(A['passive_recovered']['wait']==100 and A['active_recovered']['first_direct']==8,'PRIMARY')
    for k in ('wrong_class','old_receipt','wrong_recipient','own_probe_missing'):
        need(A[k]['probe']==1 and A[k]['direct']==0,'BAD_REPORT_EFFECT')
    need(A['permission_denied']['probe']==A['short_run']['probe']==0 and A['inference_disabled']['direct']==0,'CONTROLS')
    need(A['privileged_dummy']['late']==1 and old['privileged_dummy']['late']==4,'BIASED_CHECK')
    # Receipt is the earliest information distinguishing the worlds.
    left=physical['traces']['active_recovered'];right=physical['traces']['active_still_late']
    first_diff=next(i+1 for i,(x,y) in enumerate(zip(left,right)) if x!=y)
    need(first_diff==6 and left[5]['route']==right[5]['route'] and left[5]['ask']==right[5]['ask'],'OUTCOME_LEAK')
    sweep={}
    for policy in ('fixed','paced'):
        for budget in (0,2,4,8,16):
            rows=[run(dict(start=t,limit=budget,policy=policy))[1] for t in range(1,102)]
            recovered=rows[:100];ds=[r['first_direct']-t for t,r in enumerate(recovered,1) if r['first_direct'] is not None]
            need(all(r['late']==0 and r['probe']<=budget for r in rows),'SWEEP')
            sweep[f'{policy}_{budget}']=dict(detected=len(ds),avg_delay_among_detected=statistics.mean(ds) if ds else None,max_delay=max(ds,default=None),cheaper_than_wait=sum(r['total_cost']<100 for r in recovered),sum_cost_101=sum(r['total_cost'] for r in rows),by_change=[dict(change=t,first=r['first_direct'],cost=r['total_cost']) for t,r in enumerate(rows,1)])
    # Exhaustive short binary traces include arbitrary relapse and unrepresentative positive trial.
    short={}
    for bias in (False,True):
        cases=late=0;worst=0
        for bits in itertools.product((False,True),repeat=12):
            c=DEFAULT|dict(n=12,privileged=bias)
            rr,ss=run(c,truth=bits);bounds(rr,c)
            need(all(r['on'] or r['route']=='return' for r in rr),'WAITED_BUT_LATE')
            late+=ss['late'];worst=max(worst,ss['late']);cases+=1
        short[str(bias)]=dict(traces=cases,total_late=late,max_late=worst)
    return dict(anchor=physical['history_head'],arms=A,fixed_interval=old,sweep=sweep,short=short,first_distinguishing_observation=first_diff),physical
if __name__=='__main__':
    result,physical=investigate()
    dest=Path(sys.argv[1]);dest.mkdir(exist_ok=False)
    for name,x in [('results',result),('traces',physical['traces'])]:
        (dest/(name+'.json')).write_text(json.dumps(x,sort_keys=True,separators=(',',':')))
