"""Check the recorded causal contrasts, finite optimum, provenance and one deliberate boundary violation."""
import hashlib,subprocess,json,sys,tempfile
from pathlib import Path
from copy import deepcopy
from goal import BASE,PARENT,read,write,verified,require,expressions,training_score,admit
from world import initialize,act,act_unlocked,place
from goal_readback import meter

def verify():
    check=lambda b,msg:require(b,msg)
    check(hashlib.sha256((BASE/'cases.json').read_bytes()).hexdigest()==(BASE/'cases.sha256').read_text().split()[0],'CASES_DIGEST')
    cases=read(BASE/'cases.json');check(len(cases)==12 and all(k>=5 for _,k,u,n in cases),'UNSEEN_CAPACITY')
    src=PARENT/'evidence/ablation';signed=read(BASE/'issued/ablation.json')
    g=verified(src,signed)['goals'];check(len(g)==1 and g[0]['role']=='entrusted' and len(g[0]['support'])==2,'TARGET')
    e=g[0]['before_accept'];check(e==['sub',['size'],['occupied']],'SYNTHESIS')
    check(not verified(PARENT/'evidence/withheld',read(BASE/'issued/withheld.json'))['goals'],'WITHHELD')
    es=expressions();rank=training_score(tuple(e));ties=sum(training_score(x)[:2]==rank[:2] for x in es)
    def rejected(home,env):
        try:verified(home,env)
        except ValueError:return True
        return False
    fake=deepcopy(signed);fake['payload']['goals'][0]['target']=1
    check(rejected(src,fake) and rejected(PARENT/'evidence/other',signed) and rejected(PARENT/'evidence/entrusted_losses',signed),'OWNER_OR_PLAN_OR_FRONTIER_FAILURE')
    finite=compared=0
    for size in range(9):
        for occupied in range(size+1):
            for offered in range(9):
                finite+=1;s=dict(size=size,occupied=occupied,offered=offered);actual=admit(e,s)
                # Independent oracle: enumerate every promise and rank by least loss then greatest storage.
                def objective(a):
                    stored=min(a,size-occupied);return (a-stored,-stored)
                possibilities=range(offered+1);best=min(objective(a) for a in possibilities)
                check([a for a in possibilities if objective(a)==best]==[actual],'NOT_UNIQUE_OPTIMUM');compared+=len(possibilities)
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);fresh=t/'restarted'
        subprocess.run([sys.executable,'-B',str(BASE/'run.py'),str(fresh)],check=True)
        r=read(fresh/'results.json');check(r==read(BASE/'results.json'),'RESTART_DIFFERENCE')
        summary={}
        for arm,rs in r.items():
            enabled=arm in ('enabled','retarget_own')
            for i,((adapter,k,u,n),row) in enumerate(zip(cases,rs,strict=True)):
                saved=min(n,k-u);c=row['counts']
                # Independent standard library only readback, outside campaign process
                measured=json.loads(subprocess.check_output([sys.executable,'-B',str(BASE/'goal_readback.py'),str(fresh/arm/str(i)),adapter]))
                check(c==measured and c==dict(requested=n,accepted=saved if enabled else n,stored=saved,returned=n-saved if enabled else 0,lost=0 if enabled else n-saved),'WRONG_BEHAVIOR')
                check((row['probe'] is not None)==enabled,'PROBE')
            summary[arm]={k:sum(x['counts'][k] for x in rs) for k in rs[0]['counts']}
        # Capacity changes in the gap between observing it and placing the first request.
        races={}
        for adapter in ('shelf','calendar'):
            for guarded in (False,True):
                p=t/(adapter+str(guarded));initialize(p,adapter,2,1,1);child=[]
                def race_for_slot():
                    rival=subprocess.Popen([sys.executable,'-B',str(BASE/'competing_writer.py'),str(p),adapter],stdout=subprocess.PIPE,text=True)
                    child.append(rival);status=rival.stdout.readline().strip()
                    check(status==('blocked' if guarded else 'acquired'),'RACE_ORDER')
                    if not guarded:check(rival.wait(timeout=10)==0,'UNLOCKED_RIVAL')
                (act if guarded else act_unlocked)(p,adapter,'entrusted',g,True,race_for_slot)
                rival=child[0];check(rival.wait(timeout=10)==0,'RIVAL_TIMEOUT')
                got=json.loads(rival.stdout.readline());rival.stdout.close()
                race=meter(p,adapter);check(got==(not guarded) and race['lost']==int(not guarded),'RACE_EFFECT')
                races[adapter+('_guarded' if guarded else '_unguarded')]=dict(race,rival_got_slot=got)
    return dict(candidates=len(es),development_states=48,development_optima_before_tiebreak=ties,finite_states=finite,promises_compared=compared,cases_per_arm=len(cases),arms=summary,concurrent_capacity_tests=races,foreign_owner_rejected=True,modified_goal_rejected=True,stale_history_rejected=True,fresh_process_matched=True)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
