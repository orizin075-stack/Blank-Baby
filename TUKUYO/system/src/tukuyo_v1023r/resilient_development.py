"""Bounded local forecasts, evidence-preserving repair and an energy budget.

A model mismatch alone does not establish a temporal change. Only opposite
noise-free work outcomes at the same input request a new evidence epoch.
Public inherited observations are provisional, never personal hard anchors.
"""
from __future__ import annotations
import copy,math
from .agent import ResearchAgent,free_inputs,H,EPS
from .development import GOALS,economics,result_metrics as base_metrics

POLICY='tukuyo.v1022_8_3.resilient_goals/1'
RECENT=64

def memory():
    return {'active':None,'switches':0,'failures':[],'revisions':0,'last_reset_seq':0,
            'completed':{g:0 for g in GOALS},'pending_shift':None,'blocked':{},'recent':[],
            'anchors':{},'epoch_start':0,'representation':'LAW','representation_switches':0,
            'representation_recoveries':0,'representation_since':0,'pending_representation':False,
            'fit':[],'unpaid_steps':0}

def seed_memory(observations):
    m=memory()
    for o in observations:
        m['recent'].append({'seq':0,'observation':copy.deepcopy(o),'provisional':True})
    if observations:m['representation']='LOCAL'
    return m

def context(mem):
    if mem['pending_shift'] is None:return mem
    m=copy.deepcopy(mem);start=m['pending_shift'];m['epoch_start']=start;m['representation']='LAW'
    m['anchors']={};m['blocked']={k:v for k,v in m['blocked'].items() if v['seq']>=start}
    for r in m['recent']:
        o=r['observation']
        if r['seq']>=start and not r.get('provisional') and o['kind']=='work':
            m['anchors'][str(o['x'])]={'seq':r['seq'],'y':o['y']}
    return m

def local_probability(mem,x):
    key=str(x);anchor=mem['anchors'].get(key)
    rows=[r for r in mem['recent'] if r['seq']>=mem['epoch_start'] and r['observation']['x']==x][-4:]
    recent_own=[r for r in rows if not r.get('provisional')]
    replicated_conflict=(anchor is not None and len(recent_own)>=2 and
        all(r['observation']['kind']!='work' and r['observation']['y']!=anchor['y'] for r in recent_own[-2:]))
    if anchor is not None and not replicated_conflict:return (.995 if anchor['y'] else .005),True
    if not rows:return .5,False
    logodds=sum((1 if r['observation']['y'] else -1)*math.log((1-EPS)/EPS) for r in rows)
    return 1/(1+math.exp(-logodds)),True

def prediction(agent,mem,x,local=True):
    if x is None:return None
    if not local:return agent.p_on(x)
    m=context(mem);p,seen=local_probability(m,x)
    if str(x) in m['anchors']:return p
    if m['representation']=='LOCAL':return p
    _k,mass=agent.map_law()
    if seen and mass<.9:return p
    return agent.p_on(x)

def working(agent,mem,locked,econ,energy,local=True):
    m=context(mem);xs=[x for x in free_inputs(locked) if str(x) not in m['blocked']]
    if not xs:return None,0.,float('-inf')
    x=max(xs,key=lambda x:(round(prediction(agent,m,x,local),9),-x))
    p=prediction(agent,m,x,local)
    return x,p,p*econ['reward']-econ['work']-econ['fail_penalty']*(1-p)-econ['base']

def experiment(agent,mem,locked,energy,local=True,budget=True):
    m=context(mem);xs=list(range(32));need=max(0.,(7500-energy)/7500)
    if budget and (energy<6500 or m['unpaid_steps']>=4):
        feasible=[x for x in free_inputs(locked) if str(x) not in m['blocked']]
        if feasible:xs=feasible
    def value(x):
        p,seen=local_probability(m,x)
        gain=H(p) if local and (m['representation']=='LOCAL' or not seen) else agent.info_gain(x)
        return round(gain+(need*.8*prediction(agent,m,x,local) if budget else 0.),9),-agent.count[x],-x
    return max(xs,key=value)

def work_possible(agent,mem,energy,reservoir,locked,econ,local=True,budget=True):
    e=economics(econ,reservoir,energy);x,p,net=working(agent,mem,locked,e,energy,local)
    # With less than two experiments plus one work cost left, an uncertain
    # work attempt can preserve a chance of survival that resting loses.
    emergency=(budget and energy<2*(e['base']+e['probe'])+e['base']+e['work']
               and e['reward']>e['base']+e['work'] and p>0)
    return x,p,net,bool(x is not None and energy>e['base']+e['work'] and (net>0 or emergency)),emergency

def propose(agent,mem,energy,remaining,reservoir,locked,econ,local=True,budget=True):
    e=economics(econ,reservoir,energy);m=context(mem)
    x,p,net,can_work,emergency=work_possible(agent,mem,energy,reservoir,locked,econ,local,budget)
    need=max(0.,(7500-energy)/7500);can_probe=energy>e['base']+e['probe'] and remaining>1 and reservoir>0
    rows=[{'id':'rest','signals':{'survival':.25,'integrity':.1},'reason':'avoid_unfunded_cost','criterion':{'extra_cost':0}}]
    if mem['pending_shift'] is not None and (can_probe or can_work):
        rows.append({'id':'repair_prediction','signals':{'survival':1.5+5*need,'truthfulness':2.,'curiosity':.4},
            'reason':'opposite_personal_noise_free_outcomes','criterion':{'new_epoch_from':mem['pending_shift'],'preserve_biography':True}})
        return rows
    if can_work:
        rows.append({'id':'secure_energy','signals':{'survival':(.8+5*need if budget else .65+4*need),
            'curiosity':.05,'truthfulness':.05,'threat':1-p if energy<=e['base']+e['work']+e['fail_penalty'] else 0.},
            'reason':'last_affordable_survival_chance' if emergency and net<=0 else 'positive_total_energy_expectation',
            'criterion':{'estimated_probability':round(p,9),'expected_net_energy':round(net,6),'uncertain_action_is_not_verified_knowledge':True}})
    reserve=e['base']+e['work']+e['fail_penalty']+2*(e['base']+e['probe'])
    learning_allowed=can_probe and not (budget and can_work and (energy<reserve or mem['unpaid_steps']>=6))
    if learning_allowed:
        rows.append({'id':'learn_rule','signals':{'curiosity':min(2.,agent.entropy_bits()/4)+.4,
            'survival':.2*need,'truthfulness':.2},'reason':'affordable_uncertainty_reduction',
            'criterion':{'preserve_work_reserve':budget,'representation':m['representation']}})
    if can_probe and energy>=7500 and m['representation']=='LAW' and (agent.rep is not None or agent.want_replication()):
        rows.append({'id':'verify_rule','signals':{'truthfulness':1.7,'curiosity':.6,'survival':-.3*need},
            'reason':'replication_with_energy_reserve','criterion':{'status':'CONFIRMED'}})
    if mem['pending_representation'] and (can_probe or can_work):
        rows.append({'id':'repair_prediction','signals':{'truthfulness':1.2,'curiosity':.5,'survival':.4+need},
            'reason':'unexplained_model_mismatch_preserve_evidence','criterion':{'reset_model':False,'representation':'LOCAL'}})
    if len(rows)==1:rows.append({'id':'secure_energy','signals':{'survival':-.5},'reason':'no_affordable_income_or_experiment','criterion':{'energy_at_least':7500}})
    return rows

def enact(agent,mem,goal,energy,remaining,reservoir,locked,econ,seq,local=True,budget=True):
    if goal not in GOALS:raise ValueError('RESILIENT_UNKNOWN_GOAL')
    a=ResearchAgent.from_compact(copy.deepcopy(agent.to_compact()));m=context(mem);reset=False
    if goal=='repair_prediction' and mem['pending_shift'] is not None:
        a=ResearchAgent(invent=agent.invent);reset=True
        for r in mem['recent']:
            if r['seq']>=mem['pending_shift']:a.observe(copy.deepcopy(r['observation']))
    if m['representation']=='LOCAL':a.claim=None;a.rep=None;a.status='UNEXPLAINED'
    if goal=='rest':return a,'rest',None,reset
    x,p,net,can_work,_=work_possible(a,m,energy,reservoir,locked,econ,local,budget)
    if goal=='secure_energy' or (goal=='repair_prediction' and can_work):
        if can_work and (mem['pending_shift'] is None or reset):return a,'work',x,reset
        if goal=='secure_energy':return a,'rest',None,reset
    e=economics(econ,reservoir,energy)
    if energy<=e['base']+e['probe'] or remaining<=1 or reservoir<=0:return a,'rest',None,reset
    if goal=='verify_rule' and m['representation']=='LAW':
        if a.rep is None and a.want_replication():a.start_replication();a._advance_confirmation()
        if a.rep is not None:
            if a.rep['queue']:return a,'probe',a.rep['queue'][0],reset
            return a,'trial',None,reset
    return a,'probe',experiment(a,m,locked,energy,local,budget),reset

def result_metrics(before,after,goal,observation,credit,probability):
    row=base_metrics(before,after,goal,observation,credit,probability)
    p=before.p_on(observation['x']) if observation is not None else None
    row.update({'model_prediction':p,'model_surprise':bool(observation is not None and abs(observation['y']-p)>=.8)})
    return row

def advance(mem,row):
    m=copy.deepcopy(mem);o=row['observation'];seq=row['seq']
    if m['active']!=row['goal']:m['switches']+=int(m['active'] is not None);m['active']=row['goal']
    if row['reset_model']:
        if m['pending_shift'] is None:raise ValueError('RESILIENT_RESET_WITHOUT_TEMPORAL_EVIDENCE')
        ctx=context(m);m['anchors']=ctx['anchors'];m['blocked']=ctx['blocked'];m['epoch_start']=ctx['epoch_start']
        m['revisions']+=1;m['last_reset_seq']=seq;m['pending_shift']=None;m['fit']=[]
        m['representation']='LAW';m['pending_representation']=False;m['failures']=[]
    if row['goal']=='repair_prediction':m['pending_representation']=False
    m['unpaid_steps']=0 if row['credit']>0 else min(2048,m['unpaid_steps']+1)
    if o is not None:
        key=str(o['x']);old=m['anchors'].get(key)
        if o['kind']=='work':
            if old is not None and old['y']!=o['y']:m['pending_shift']=m['pending_shift'] or seq
            m['anchors'][key]={'seq':seq,'y':o['y']}
            if not o['y']:m['blocked'][key]={'seq':seq,'positive_retests':0}
            else:m['blocked'].pop(key,None)
        elif key in m['blocked']:
            rec=m['blocked'][key];rec['positive_retests']=rec['positive_retests']+1 if o['y'] else 0
            if rec['positive_retests']>=2:m['blocked'].pop(key)
        m['recent']=(m['recent']+[{'seq':seq,'observation':copy.deepcopy(o),'provisional':False}])[-RECENT:]
        p=row['model_prediction'];good=(p>=.8 and o['y']==1) or (p<=.2 and o['y']==0)
        m['fit']=(m['fit']+[{'seq':seq,'x':o['x'],'good':good,'bad':row['model_surprise']}])[-12:]
        if row['model_surprise']:
            m['failures']=(m['failures']+[{'seq':seq,'x':o['x'],'kind':o['kind']}])[-12:]
            repeated=sum(r['x']==o['x'] and r['bad'] for r in m['fit'])>=2
            if (o['kind']=='work' or repeated) and m['representation']=='LAW' and m['pending_shift'] is None:
                m['representation']='LOCAL';m['representation_switches']+=1;m['representation_since']=seq;m['pending_representation']=True
        recent=[r for r in m['fit'] if r['seq']>m['representation_since']][-8:]
        if (m['representation']=='LOCAL' and len(recent)==8 and all(r['good'] for r in recent)
            and len({r['x'] for r in recent})>=4):
            m['representation']='LAW';m['representation_recoveries']+=1;m['pending_representation']=False
    if row['progress']:m['completed'][row['goal']]+=1
    return m
