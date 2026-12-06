"""Calibrated action selection. seq is the personal episode clock, including rests."""
from __future__ import annotations
import math,copy
from . import resilient_development as base
from .agent import ResearchAgent,free_inputs,H
from .development import GOALS,economics
from .resilient_development import context,local_probability,result_metrics
POLICY='tukuyo.v1022_8_4.calibrated_goals/1'
RECENT=base.RECENT
FIT={
  "0": [
    1,
    -0.09999999999999998
  ],
  "0/none": [
    1,
    -0.09999999999999998
  ],
  "0/none/0": [
    1,
    -0.09999999999999998
  ],
  "2": [
    106,
    -4.300201308051417
  ],
  "2/none": [
    106,
    -4.300201308051417
  ],
  "2/none/0": [
    104,
    -3.300201308051417
  ],
  "2/none/1": [
    2,
    -1.0
  ],
  "3": [
    261,
    -0.4374002319472826
  ],
  "3/none": [
    261,
    -0.4374002319472826
  ],
  "3/none/0": [
    236,
    9.062599768052673
  ],
  "3/none/1": [
    25,
    -9.500000000000002
  ],
  "4": [
    82,
    -1.738312030895231
  ],
  "4/none": [
    82,
    -1.738312030895231
  ],
  "4/none/0": [
    82,
    -1.738312030895231
  ],
  "5": [
    2464,
    -39.591629750937926
  ],
  "5/none": [
    447,
    -15.676629750938686
  ],
  "5/none/0": [
    447,
    -15.676629750938686
  ],
  "5/old": [
    922,
    -20.3899999999999
  ],
  "5/old/0": [
    921,
    -20.3949999999999
  ],
  "5/old/1": [
    1,
    0.0050000000000000044
  ],
  "5/recent": [
    1095,
    -3.5250000000000687
  ],
  "5/recent/0": [
    1094,
    -3.5300000000000686
  ],
  "5/recent/1": [
    1,
    0.0050000000000000044
  ]
}

def memory():return dict(base.memory(),clock=0)
def seed_memory(observations):return dict(base.seed_memory(observations),clock=0)
def advance(mem,row):
    if row['seq']!=mem['clock']+1:raise ValueError('CALIBRATED_EPISODE_CLOCK')
    return dict(base.advance(mem,row),clock=row['seq'])

def estimates(agent,mem,x):
    p=base.prediction(agent,mem,x);model=agent.p_on(x)
    if not all(math.isfinite(v) and -1e-12<=v<=1+1e-12 for v in (p,model)):raise ValueError('CALIBRATED_PROBABILITY')
    p=min(1.,max(0.,p));model=min(1.,max(0.,model))
    m=context(mem);a=m['anchors'].get(str(x));age=mem['clock']+1-a['seq'] if a else None
    bucket=sum(p>=v for v in (.1,.5,.75,.9,.99));age_group='none' if age is None else 'recent' if age<=8 else 'old'
    keys=[str(bucket),f'{bucket}/{age_group}',f'{bucket}/{age_group}/{int(abs(p-model)>.3)}']
    delta=0.
    for key,prior in zip(keys,(32,48,64)):
        n,err=FIT.get(key,(0,0.));delta=(prior*delta+err)/(prior+n)
    return p,model,max(.001,min(.999,p+delta)),a,age

def prediction(agent,mem,x,local=True):
    if x is None:return None
    return estimates(agent,mem,x)[2] if local else agent.p_on(x)

def assurance(agent,mem,x,action,reset):
    if action!='work' or x is None:return None
    raw,model,p,anchor,age=estimates(agent,mem,x)
    personal=bool(not reset and anchor and anchor['y']==1 and anchor['seq']>=mem['last_reset_seq'] and 1<=age<=8)
    unsettled=mem['pending_shift'] is not None and not reset
    return {'input':x,'raw':raw,'law':model,'probability':p,'personal_success_seq':anchor['seq'] if personal else None,
            'law_support':model>=.9,'transition_pending':unsettled,'personal_clock':mem['clock'],
            'high_assurance':bool(p>=.9 and not unsettled and (personal or model>=.9)),
            'origin':'pre_action_forecast'}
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

