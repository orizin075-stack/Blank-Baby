"""Finite resource ecology whose participants are actual independent runtimes.

Task answers affect resource transfers. Each runtime burns energy and becomes
irreversibly dead at energy exhaustion. Succession retains the mortality gate.
"""
from __future__ import annotations
import copy,hashlib,json,os,re,secrets,subprocess,sys
from pathlib import Path
from tukuyo_common.atomic_fs import atomic_write_bytes,atomic_write_text,maybe_crash
from tukuyo_v977 import whole_state as whole
from tukuyo_v1018 import succession
from tukuyo_v1019 import evolution
from tukuyo_v1019.transaction import transactional
from tukuyo_v978 import heart_loop
from tukuyo_v1007 import organism2
from . import cognition,store

NS='v1022_ecology';COMPONENT='runtime_metabolism_v1022';SCHEMA='tukuyo.v1022.metabolism/1'
CLAIMS={'every_participant_is_actual_runtime':True,'action_task_result_affects_energy':True,'energy_death_without_injury':True,
        'single_actual_trait_line':True,'mortality_gated_successor':True,'living_parent_reproduction':False,
        'natural_selection_established':False,'open_ended_evolution':False,'self_code_modification':False,'consciousness_established':False,'24h_completed':False}
def root(d):return Path(d)/NS
def child(d,rid):
    if not re.fullmatch(r'R\d{6}',rid):raise ValueError('V1022_RUNTIME_ID')
    return root(d)/'runtimes'/rid
def _adaptive_life(s):
    if s['config'].get('calibrated_goals'):
        from . import calibrated_life
        return calibrated_life
    if s['config'].get('resilient_goals'):
        from . import resilient_life
        return resilient_life
    from . import adaptive_life
    return adaptive_life
def _cli(d,rid,*args):
    runtime=Path(__file__).resolve().parents[2];token=(root(d)/'private/delegation.token').read_text().strip()
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','TUKUYO_OWNER_DELEGATION':token};env.pop('TUKUYO_CRASH_POINT',None)
    p=subprocess.run([sys.executable,'-B',str(runtime/'run_tukuyo.py'),'--runtime-trust-file',str(root(d)/'RUNTIME_TRUST.txt'),
                      '--data',str(child(d,rid)),*map(str,args)],capture_output=True,text=True,env=env,timeout=180)
    try:r=json.loads(p.stdout)
    except Exception:raise ValueError('V1022_CHILD_OUTPUT')
    if p.returncode or not r.get('ok'):raise ValueError('V1022_CHILD_COMMAND:'+str(r.get('error',args[0])))
    return r
def _snapshot(d,rid):
    # The owner's mutable stage is not permission to re-sign an old child head.
    from tukuyo_v1019.transaction import ACTIVE
    token=ACTIVE.set(False)
    try:return _committed_snapshot(d,rid)
    finally:ACTIVE.reset(token)
def _committed_snapshot(d,rid):
    p=child(d,rid)
    if not whole.audit(p).get('ok'):raise ValueError('V1022_CHILD_AUDIT:'+rid)
    s=succession.ensure_state(p)[0];o=organism2.load(p)
    return {'individual_id':whole._live_identity(p)['individual_id'],'family':s['family_lineage_id'],'generation':s['generation'],
        'succession_public_key':succession.public_key(p),'whole_public_key':whole._key_paths(p)[1].read_text().strip(),
        'whole_sha256':hashlib.sha256(whole.state_path(p).read_bytes()).hexdigest(),
        'soul_sha256':hashlib.sha256(whole.soul_path(p).read_bytes()).hexdigest(),'heart_sha256':hashlib.sha256(heart_loop.state_path(p).read_bytes()).hexdigest(),
        'lifecycle':o['lifecycle'],'energy':int(round(o['energy']*100)),'profile':succession.effective_values(p),'learning_rounds':cognition.state(p)['rounds']}
def _claims(config):
    # v1022.8.2 r10: an ecology made with --reproduction has births by living parents. They are not lineage reproduction
    # (living_parent_reproduction stays False): the heritable trait line still passes only through a parent's death.
    return {**CLAIMS,'living_parent_births_without_trait_inheritance':True} if config.get('reproduction') else CLAIMS
def _validate(s):
    if s.get('schema')!=SCHEMA or s.get('claim_boundary')!=_claims(s.get('config',{})):raise ValueError('V1022_METABOLISM_SCHEMA')
    if s['config'].get('resilient_goals') and (not s['config'].get('adaptive_goals') or s['config'].get('developmental_goals')):raise ValueError('RESILIENT_CONFIGURATION')
    if 'calibrated_goals' in s['config'] and (s['config']['calibrated_goals'] is not True or not s['config'].get('adaptive_goals') or s['config'].get('developmental_goals') or s['config'].get('resilient_goals')):raise ValueError('CALIBRATED_CONFIGURATION')
    max_ticks,max_runtimes=bounds(s)
    if type(s['tick']) is not int or not 0<=s['tick']<=max_ticks or len(s['runtimes'])>max_runtimes or len(s['active'])>8:raise ValueError('V1022_METABOLISM_BOUND')
    changes=s.get('environment_changes',[])
    if any(type(c.get('tick')) is not int or type(c.get('regeneration')) is not int or not 0<=c['regeneration']<=100000 for c in changes):raise ValueError('V1022_ENVIRONMENT_CHANGE')
    if changes and changes[-1]['regeneration']!=s['config']['regeneration']:raise ValueError('V1022_ENVIRONMENT_BINDING')
    if any(type(s[k]) is not int or s[k]<0 for k in ('reservoir','burned','initial_total','regenerated')):raise ValueError('V1022_RESOURCE_TYPE')
    if not set(s['active'])<=set(s['runtimes']) or len(s['active'])!=len(set(s['active'])):raise ValueError('V1022_ACTIVE_BINDING')
    energy=sum(s['runtimes'][r]['energy'] for r in s['active'])
    # v1022.8.2 r10: energy found by exploring enters the ecology (found); the seed energy of founders not yet born waits
    # in the nursery. Both are 0 (absent) in an ecology made without those options.
    c=s['config']
    if any(k in s and (type(s[k]) is not int or s[k]<0) for k in ('found','nursery','wild','wild_grown')):raise ValueError('V1022_RESOURCE_TYPE')
    if ('wild' in s or 'found' in s)!=bool(c.get('explore')) or ('nursery' in s)!=bool(c.get('stagger')) or ('births' in s)!=bool(c.get('reproduction')):raise ValueError('V1022_OPTION_BINDING')
    # the wild (outside the ecology until found) keeps its own account: all that ever grew there is still there or was found
    if c.get('explore') and (s['wild']>c['explore']['wild_cap'] or s['wild']+s['found']!=s['wild_grown']):raise ValueError('V1022_WILD_BOUND')
    if c.get('stagger') and (not isinstance(s.get('unborn'),list) or s['nursery']!=6500*len(s['unborn']) or s['unborn']!=sorted(s['unborn'])):raise ValueError('V1022_NURSERY_BINDING')
    if s['initial_total']+s['regenerated']+s.get('found',0)!=s['reservoir']+s['burned']+energy+s.get('nursery',0):raise ValueError('V1022_RESOURCE_CONSERVATION')
    if any(s['runtimes'][r]['lifecycle']=='DEAD' for r in s['active']):raise ValueError('V1022_ACTIVE_DEAD')
    rewards=s.get('grounded_rewards',[]);receipt_ids=[]
    for i,row in enumerate(rewards,1):
        if (row.get('seq')!=i or not re.fullmatch(r'R\d{6}',row.get('runtime',''))
                or not re.fullmatch(r'[0-9a-f]{64}',row.get('receipt_sha256',''))
                or type(row.get('requested')) is not int or type(row.get('paid')) is not int
                or not 1<=row['paid']<=row['requested']<=1000):raise ValueError('V1022_GROUNDED_REWARD_ROW')
        receipt_ids.append(row['receipt_sha256'])
    if len(receipt_ids)!=len(set(receipt_ids)):raise ValueError('V1022_GROUNDED_RECEIPT_REPLAY')
    if 'research' in s:
        # claude-patch5 opt-in research niche (metabolism-init --research-world)
        from tukuyo_v1023r import niche
        if s['config'].get('adaptive_goals'):
            from tukuyo_v1023r import changing_niche as niche
            interval=s['config']['world_change_interval']
            if type(interval) is not int or (interval!=0 and not 8<=interval<=512):raise ValueError('ADAPTIVE_CHANGE_INTERVAL')
            if set(s['research']['runtimes'])!=set(s['runtimes']):raise ValueError('ADAPTIVE_RUNTIME_BINDING')
        niche.validate(s['research'])
        if s['config'].get('research_world') is not True or not set(s['active'])<=set(s['research']['runtimes']):raise ValueError('V1023R_NICHE_BINDING')
# v1022.7.9: a long run (the roadmap's v1022.8.2 asks for 1,000 steps or more) chooses larger bounds at init. An
# ecology made before keeps the old ones (512 ticks, 64 runtimes); the largest are 4096 ticks and (since round 10, when a
# population can grow by births) 512 runtimes.
TICK_BOUND,RUNTIME_BOUND=4096,512
# v1022.8.2 r10: the wild's own growth per tick and what it can hold (metabolism-init --explore)
WILD_REGENERATION,WILD_CAP=1200,24000
def bounds(s):
    c=s['config'];t=c.get('max_ticks',512);r=c.get('max_runtimes',64)
    if type(t) is not int or type(r) is not int or not 32<=t<=TICK_BOUND or not 8<=r<=RUNTIME_BOUND:raise ValueError('V1022_METABOLISM_BOUND_CONFIG')
    return t,r
def preflight(d):
    s=store.load(d,NS,COMPONENT,_validate)
    if s.get('grounded_rewards'):
        from . import grounded_sensor
        authorized={whole.sha_obj(r['receipt_envelope']):r for r in grounded_sensor.load(d)['outcomes'] if r['success'] and r['resource_credit']}
        for reward in s['grounded_rewards']:
            source=authorized.get(reward['receipt_sha256'])
            if not source or source['runtime_id']!=reward['runtime'] or source['resource_credit']!=reward['requested']:
                raise ValueError('V1022_GROUNDED_AUTHORIZATION_BINDING')
    for rid,row in s['runtimes'].items():
        if _snapshot(d,rid)!=row:raise ValueError('V1022_RUNTIME_DRIFT:'+rid)
        if s['config'].get('adaptive_goals'):
            from tukuyo_v1023r import changing_niche
            changing_niche.audit(child(d,rid),s['seed'],s['research']['runtimes'][rid],rid,s['config']['world_change_interval'],life=_adaptive_life(s))
        elif s['config'].get('developmental_goals'):
            from tukuyo_v1023r import niche
            niche.audit_development(child(d,rid),s['seed'],s['research']['runtimes'][rid],rid)
    for k in ('succession_public_key','whole_public_key'):
        if len({r[k] for r in s['runtimes'].values()})!=len(s['runtimes']):raise ValueError('V1022_SHARED_KEY')
    for e in s['successions']+s.get('births',[]):
        if s['config'].get('adaptive_goals'):
            from tukuyo_v1023r import changing_niche
            rec=s['research']['runtimes'][e['child']]
            changing_niche.audit_seed(child(d,e['child']),child(d,e['parent']),rec['world_commitment'],life=_adaptive_life(s))
        if e['public_learning_commitment']:
            proofs=cognition.state(child(d,e['child']))['inherited_public_learning'];p=next((p for p in proofs if whole.sha_obj(p)==e['public_learning_commitment']),None)
            if p is None or p['public_key']!=s['runtimes'][e['parent']]['whole_public_key'] or p['payload']['source_individual_id']!=s['runtimes'][e['parent']]['individual_id']:raise ValueError('V1022_CULTURAL_PARENT_BINDING')
    return s
def _fresh(d,s):
    if len(s['runtimes'])>=bounds(s)[1]:raise ValueError('V1022_RUNTIME_LIMIT')
    rid=f"R{len(s['runtimes']):06d}";ident=whole._live_identity(d)['individual_id']+'-metabolic-'+rid
    if rid in s['runtimes']:raise ValueError('V1022_FRESH_REGISTERED_SLOT')
    p=child(d,rid)
    if p.exists() or p.is_symlink():
        # A late synchronized, unregistered future is not a fresh child. Keep
        # every old byte (including keys) in a private signed archive, then
        # create the new runtime without importing its identity or caches.
        import os,uuid
        from tukuyo_v1019.transaction import _reject_symlinks
        from tukuyo_common.atomic_fs import _fsync_dir
        if p.is_symlink() or not p.is_dir():raise ValueError('V1022_FRESH_SLOT_NOT_DIRECTORY')
        _reject_symlinks(p)
        files=sorted(q for q in p.rglob('*') if q.is_file())
        if len(files)>4096:raise ValueError('V1022_FRESH_COLLISION_BOUND')
        hashes={q.relative_to(p).as_posix():hashlib.sha256(q.read_bytes()).hexdigest() for q in files}
        bucket=root(d)/'private'/'newborn_collision_archive'/(rid+'-'+uuid.uuid4().hex)
        bucket.mkdir(parents=True,exist_ok=False)
        os.replace(p,bucket/'runtime');_fsync_dir(p.parent);_fsync_dir(bucket)
        receipt={'schema':'tukuyo.v1022_7_4.newborn_collision/1','runtime_id':rid,
                 'registered_runtime_replaced':False,'file_sha256':hashes,'old_keys_reused':False}
        atomic_write_bytes(bucket/'RECEIPT.json',whole.canon(whole._sign(d,receipt))+b'\n')
    _cli(d,rid,'init','--individual-id',ident,'--blank-learning');_cli(d,rid,'organism2-init')
    heart_loop.load(child(d,rid));heart_loop.audit(child(d,rid));whole.sync(child(d,rid));return rid,ident
def _culture(source,target,tag):
    # Public skills only. No private facts, autobiography, keys or dialogue
    # transcripts are copied to the next individual.
    parent=cognition.state(source);s=cognition.state(target);s['event_rules']=copy.deepcopy(parent['event_rules']);s['aliases']=dict(parent['aliases'])
    payload={'source_individual_id':whole._live_identity(source)['individual_id'],'target_individual_id':whole._live_identity(target)['individual_id'],
             'tag':tag,'rules_sha256':whole.sha_obj(s['event_rules']),'aliases_sha256':whole.sha_obj(s['aliases'])}
    proof=whole._sign(source,payload);s['inherited_public_learning'].append(proof);store.save(target,cognition.NS,cognition.COMPONENT,s);return whole.sha_obj(proof)
def _performance():return {k:0 for k in ('attempts','correct','wrong','abstained','hard_attempts','hard_correct','simple_attempts','simple_correct')}
@transactional()
def init(d,trust_file,families=4,seed='v1022',reservoir=20000,regeneration=0,max_age=32,learning=True,actions=True,research_world=False,
         max_ticks=512,max_runtimes=64,sharing=False,stagger=False,reproduction=False,explore=False,wild_regeneration=WILD_REGENERATION,wild_cap=WILD_CAP,
         bequest=False,developmental_goals=False,adaptive_goals=False,world_change_interval=0,research_culture=True,resilient_goals=False,calibrated_goals=False):
    if root(d).exists():raise ValueError('V1022_METABOLISM_REINITIALIZATION')
    if type(families) is not int or not 2<=families<=8:raise ValueError('V1022_FAMILY_BOUND')
    if type(reservoir) is not int or not 0<=reservoir<=1000000 or type(regeneration) is not int or not 0<=regeneration<=100000:raise ValueError('V1022_RESOURCE_BOUND')
    if type(max_age) is not int or not 4<=max_age<=128:raise ValueError('V1022_AGE_BOUND')
    if type(max_ticks) is not int or type(max_runtimes) is not int or not 32<=max_ticks<=TICK_BOUND or not 8<=max_runtimes<=RUNTIME_BOUND:raise ValueError('V1022_METABOLISM_BOUND_CONFIG')
    if sum(bool(x) for x in (adaptive_goals,developmental_goals,resilient_goals,calibrated_goals))>1:raise ValueError('ADAPTIVE_SELECT_ONE_POLICY')
    if resilient_goals or calibrated_goals:adaptive_goals=True
    if (research_world or developmental_goals or adaptive_goals) and (stagger or reproduction or explore or bequest):raise ValueError('V1022_OPTION_COMBINATION')
    if explore and (type(wild_regeneration) is not int or type(wild_cap) is not int or not 0<=wild_regeneration<=100000 or not 0<=wild_cap<=1000000):raise ValueError('V1022_WILD_BOUND')
    # the adaptive line's lengths are 512..4096 in powers of two; a world that changes needs the adaptive goals
    if (type(world_change_interval) is not int or (world_change_interval!=0 and not 8<=world_change_interval<=512)
        or (adaptive_goals and max_ticks not in (512,1024,2048,4096)) or (world_change_interval and not adaptive_goals)):raise ValueError('ADAPTIVE_CONFIGURATION')
    if trust_file is None:raise ValueError('V1022_EXTERNAL_RUNTIME_TRUST_REQUIRED')
    from tukuyo_v977.startup_guard import verify_distribution
    verify_distribution(Path(__file__).resolve().parents[2],trust_file)
    atomic_write_bytes(root(d)/'RUNTIME_TRUST.txt',Path(trust_file).read_bytes());atomic_write_text(root(d)/'private/delegation.token',secrets.token_hex(32),mode=0o600)
    s={'schema':SCHEMA,'tick':0,'seed':hashlib.sha256(str(seed).encode()).hexdigest(),'reservoir':reservoir,'burned':0,
       'initial_total':reservoir+6500*families,'regenerated':0,'config':{'regeneration':regeneration,'max_age':max_age,'learning':bool(learning),'actions':bool(actions),
                                                                        **({'max_ticks':max_ticks,'max_runtimes':max_runtimes} if (max_ticks,max_runtimes)!=(512,64) else {}),
                                                                        **({'sharing':True} if sharing else {}),**({'stagger':True} if stagger else {}),
                                                                        **({'reproduction':True} if reproduction else {}),**({'bequest':True} if bequest else {}),
                                                                        **({'explore':{'wild_regeneration':wild_regeneration,'wild_cap':wild_cap}} if explore else {})},
       'runtimes':{},'active':[],'performance':{},'deaths':[],'successions':[],'last_tick':None}
    s['claim_boundary']=_claims(s['config'])
    # v1022.8.2 r10 options: founders born at different ticks (their seed energy waits in the nursery); births by living
    # parents; a wild place to explore, outside the ecology until found, with its own growth
    if stagger:s['unborn']=[max(1,round(i*max_age/families)) for i in range(1,families)];s['nursery']=6500*len(s['unborn'])
    if reproduction:s['births']=[]
    if explore:s['wild']=s['wild_grown']=wild_cap;s['found']=0
    # v1022.8.1/8.2 adaptive-life line: goals from needs and prediction errors, or a world whose hidden laws change
    if developmental_goals:
        research_world=True;s['config']['developmental_goals']=True
    if adaptive_goals:
        research_world=True;s['config'].update({'adaptive_goals':True,'world_change_interval':world_change_interval,
                                              'max_ticks':max_ticks,'research_culture':bool(research_culture)})
        if calibrated_goals:s['config']['calibrated_goals']=True
        if resilient_goals:s['config']['resilient_goals']=True
    if research_world:
        from tukuyo_v1023r import niche
        schema='tukuyo.v1023r.niche/1'
        if adaptive_goals:
            from tukuyo_v1023r import changing_niche as niche
            schema=niche.SCHEMA
        s['config']['research_world']=True;s['research']={'schema':schema,'claim_boundary':niche.CLAIMS,'runtimes':{},'econ':dict(niche.ECON)}
    for i in range(1 if stagger else families):
        rid=_founder(d,s)
        if research_world:s['research']['runtimes'][rid]=niche.new_record(s['seed'],s['runtimes'][rid]['family'],f'N{i}',world_change_interval if adaptive_goals else None)
    _validate(s);store.save(d,NS,COMPONENT,s);return summary(s)
def _founder(d,s):
    rid,ident=_fresh(d,s);_cli(d,rid,'succession-founder-init')
    if s['config']['learning']:_culture(d,child(d,rid),'owner-to-founder-public-skills')
    s['runtimes'][rid]=_snapshot(d,rid);s['active'].append(rid);s['performance'][rid]=_performance();return rid
def _task(s,rid,tick,hard):
    b=hashlib.sha256(f"{s['seed']}|{rid}|{tick}".encode()).digest();per=5+b[0]%9;count=3+b[1]%6;used=1+b[2]%5
    if hard:
        cs=[f'{used}個売った',f'{used}個を仕入先へ返品した',f'{used}個を紛失した',f'{used}個を借り入れた'];kind=b[3]%4
        query=f'1箱に{per}個入りが{count}箱、今の在庫としてあります。{cs[kind]}。今の在庫の残りは何個？';answer=per*count+(used if kind==3 else -used)
    else:query=f'({per} * {count}) - {used}';answer=per*count-used
    return query,str(answer)
def _successor(d,s,parent,tick,bequest=0):
    # v1022.8.2 r10: bequest is what the parent set aside for its successor in its last tick (0 without --bequest).
    # When no successor is born, it goes to the commons.
    if len(s['runtimes'])>=bounds(s)[1] or s['performance'][parent]['correct']<2:s['reservoir']+=bequest;return None
    pledges={};left=6500-bequest;smaller=0
    if s['reservoir']<left:
        # v1022.8.2: the commons cannot fund the child. With sharing on, the living are asked, each by its own heart,
        # whether to give of its energy to raise the child of the one that died (its bond with that one weighs)
        if s['config'].get('sharing'):pledges=_pledges(d,s,parent,tick,left-s['reservoir'])
        short=left-s['reservoir']-sum(pledges.values())
        if short>0:
            # v1022.8.2 r10: in hard times a successor its parent provided for is born smaller, with what there is (at
            # least SMALLEST_SEED). Measured: lines fed by the wild through a drought ended at their parents' deaths,
            # each leaving 2,000 or so where a successor needed 6,500
            if not bequest or 6500-short<SMALLEST_SEED:s['reservoir']+=bequest;return None
            smaller=short
    rid,pkg_sha,cultural=_make_child(d,s,parent,'mortality-gated-public-skills')
    from_commons=left-sum(pledges.values())-smaller;s['reservoir']-=from_commons
    if smaller:organism2.resource_gift(child(d,rid),smaller,hashlib.sha256(whole.canon({'tick':tick,'born_smaller':rid,'by':smaller})).hexdigest())
    if bequest:heart_loop.process_experience(child(d,rid),'support',.8,.5,'provisioned-by','runtime:'+parent,origin='simulated');whole.sync(child(d,rid))
    for giver,amount in pledges.items():_give(d,s,giver,rid,amount,{'tick':tick,'raised':rid,'for':parent},'raised-a-child',newborn=True)
    s['runtimes'][rid]=_snapshot(d,rid);s['active'].append(rid);s['performance'][rid]=_performance()
    s['successions'].append({'tick':tick,'parent':parent,'child':rid,'package_sha256':pkg_sha,
        'public_learning_commitment':cultural,'actual_inherited_profile':s['runtimes'][rid]['profile'],'funded_seed_energy':6500-smaller,
        **({'born_smaller_by':smaller} if smaller else {}),
        **({'funded_by':{'commons':from_commons,'runtimes':pledges,**({'parent_bequest':bequest} if bequest else {})}} if pledges or bequest else {})})
    if 'research' in s:
      if s['config'].get('adaptive_goals'):
        from tukuyo_v1023r import changing_niche
        adaptive_life=_adaptive_life(s)
        parent_rec=s['research']['runtimes'][parent]
        rec=changing_niche.new_record(s['seed'],s['runtimes'][rid]['family'],parent_rec['niche'],s['config']['world_change_interval'],born_at=tick)
        if s['config']['learning'] and s['config']['research_culture']:
            envelope=adaptive_life.export_seed(child(d,parent),s['runtimes'][rid]['individual_id'],rec['world_commitment'])
            if envelope:
                rec['public_observations_commitment']=adaptive_life.import_seed(child(d,rid),envelope,rec['world_commitment'])
                rec['agent']=adaptive_life.initial_agent(child(d,rid)).to_compact()
                s['runtimes'][rid]=_snapshot(d,rid)
        s['research']['runtimes'][rid]=rec
        s['successions'][-1]['public_observations_commitment']=rec['public_observations_commitment']
      else:
        # Science is culture too: only a CONFIRMED law of the parent, and only when learning is on.
        from tukuyo_v1023r import niche
        pa=s['research']['runtimes'][parent]['agent'];law=pa['claim'] if (s['config']['learning'] and pa['status']=='CONFIRMED' and pa['claim']) else None
        law={k:v for k,v in law.items() if k!='inherited'} if law else None
        s['research']['runtimes'][rid]=niche.new_record(s['seed'],s['runtimes'][rid]['family'],s['research']['runtimes'][parent]['niche'],law);s['successions'][-1]['inherited_law']=law['law'] if law else None
    maybe_crash('metabolism:after_successor');return rid
def _make_child(d,s,parent,tag):
    """a new runtime, the parent's successor in its family line (its own keys; the parent's public skills if learning)"""
    rid,ident=_fresh(d,s);pp=root(d)/'packages'/f'{parent}.pub';cp=root(d)/'packages'/f'{rid}.pub';pkg=root(d)/'packages'/f'{parent}-{rid}.json'
    _cli(d,parent,'succession-pubkey-export','--out',pp);_cli(d,rid,'succession-pubkey-export','--out',cp)
    _cli(d,parent,'evolution-export',ident,'--out',pkg,'--child-public-key-file',cp);s['runtimes'][parent]=_snapshot(d,parent)
    _cli(d,rid,'evolution-import',pkg,'--parent-trust-file',pp)
    cultural=_culture(child(d,parent),child(d,rid),tag) if s['config']['learning'] else None
    return rid,hashlib.sha256(pkg.read_bytes()).hexdigest(),cultural

@transactional()
def step(d,ticks=1):
    if type(ticks) is not int or not 1<=ticks<=32:raise ValueError('V1022_STEP_BOUND')
    s=copy.deepcopy(preflight(d))
    if s['tick']+ticks>bounds(s)[0]:raise ValueError('V1022_TOTAL_TICK_BOUND')
    for _ in range(ticks):
        tick=s['tick']+1;regen=s['config']['regeneration'];s['reservoir']+=regen;s['regenerated']+=regen;rows=[]
        explore=s['config'].get('explore')
        if explore:
            # the wild grows back on its own (a drought of the commons does not reach it), up to what it can hold
            grow=min(explore['wild_regeneration'],explore['wild_cap']-s['wild']);s['wild']+=grow;s['wild_grown']+=grow
        joined=_join_founders(d,s,tick) if s.get('unborn') else []
        order=list(s['active'])
        # v1022.8.2 r10 (with --explore): who goes first to the wild and the commons turns each tick (it was always the oldest)
        if explore and order:k=tick%len(order);order=order[k:]+order[:k]
        for rid in order:
            p=child(d,rid);perf=s['performance'][rid];energy=s['runtimes'][rid]['energy']
            query=answer=expected=None;correct=uncertain=False;credit=0;cost=300;niche_row=None
            if 'research' in s:
                # claude-patch5 research niche: the runtime's research agent proposes, its Heart accepts or rests.
                from tukuyo_v1023r import niche
                rec=s['research']['runtimes'][rid];age0=organism2.load(p).get('metabolic_age',0);hc={}
                def _heart(opts):
                    r=heart_loop.choose(p,opts,context=f'niche-tick-{tick}') if s['config']['actions'] else {'chosen':'rest'};hc['id']=r['chosen'];return r['chosen']
                if s['config'].get('adaptive_goals'):
                    from tukuyo_v1023r import changing_niche
                    chosen,credit,extra,niche_row=changing_niche.tick(p,s['seed'],rec,rid,energy,s['config']['max_age']-age0,
                        s['reservoir'],tick,s['config']['world_change_interval'],s['config']['actions'],life=_adaptive_life(s))
                else:
                    chosen,credit,extra,niche_row=niche.tick(s['seed'],rec,rid,energy,s['config']['max_age']-age0,_heart,s['reservoir'],
                        development_data=p if s['config'].get('developmental_goals') else None,actions=s['config']['actions'])
                cost+=extra;s['reservoir']-=credit;correct=credit>0
                if chosen=='work':perf['attempts']+=1;perf['correct']+=int(correct)
                if hc.get('id') and hc['id']==chosen and chosen!='rest':
                    heart_loop.feedback(p,hc['id'],max(-1.,min(1.,(credit-(cost-300))/600)),.2,'niche-energy-outcome',origin='simulated')
            else:
              # claude-patch1: homeostatic choice. Options carry EXPECTED NET ENERGY from the last few
              # paid outcomes; energy above the satiety set-point is worth nothing, so a fed individual
              # rests instead of burning the commons, and a hungry one works where it pays most.
              def p_paid(kind):
                r=perf.get('recent_'+kind,[]);p=(sum(r)+1)/(len(r)+2)
                if explore and r:
                  # v1022.8.2 r10: what it has not tried for a while it is less sure of (the wild grows back, the commons
                  # refills): its estimate goes back toward the even prior, half way in 8 ticks untried. Measured: without
                  # this, the last two of a famine kept to an empty commons and starved while the wild grew back
                  w=.5**((tick-perf.get('last_'+kind,tick))/8);p=w*p+(1-w)*.5
                return p
              # v1022.8.2 r10: with reproduction on, an adult stores energy for a child (its satiety set-point rises to the full)
              # and with --bequest, one in the second half of its life stores energy for its successor
              m_age=s['config']['max_age'];a0=organism2.load(p).get('metabolic_age',0)
              store_up=(s['config'].get('reproduction') and m_age//4<=a0<=m_age-4) or (s['config'].get('bequest') and a0>=m_age//2)
              need=max(0,(10000 if store_up else 8000)-energy);room=10000-energy;er=energy/10000
              ev_hard=p_paid('hard')*min(1100,need,room)-200;ev_simple=p_paid('simple')*min(600,need,room)-100
              # v1022.8.2 r10: exploring the wild, judged like the others by what it paid the last few times
              ev_explore=p_paid('explore')*min(FIND,need,room)-EXPLORE_COST if explore else None
              opts=[{'id':'hard','signals':{'curiosity':1.2*er*(1 if ev_hard>=0 else .25),'survival':ev_hard/300,'truthfulness':.1}},
                  {'id':'simple','signals':{'curiosity':.05*er,'survival':ev_simple/300,'truthfulness':.3}},
                  *([{'id':'explore','signals':{'curiosity':.6*er*(1 if ev_explore>=0 else .25),'survival':ev_explore/300,'truthfulness':.1}}] if explore else []),
                  {'id':'rest','signals':{'survival':.3 if max(ev_hard,ev_simple,*([ev_explore] if explore else []))<0 else 0.,'integrity':.1}}]
              chosen=heart_loop.choose(p,opts,context=f'metabolic-tick-{tick}')['chosen'] if s['config']['actions'] else 'rest'
              # Cheap periodic probe so a resting individual can notice that resources returned.
              probe=False
              if chosen=='rest' and s['config']['actions'] and energy>1500 and (tick+int(rid[1:]))%6==0:chosen='simple';probe=True
              if chosen!='rest':
                hard=chosen=='hard';query,expected=_clue(s,rid,tick) if chosen=='explore' else _task(s,rid,tick,hard)
                result=cognition.solve(p,query);answer=result['answer'];uncertain=result['uncertain'];correct=not uncertain and answer==expected
                perf['attempts']+=1;perf['correct']+=int(correct);perf['abstained']+=int(uncertain);perf['wrong']+=int(not uncertain and not correct)
                perf[chosen+'_attempts']=perf.get(chosen+'_attempts',0)+1;perf[chosen+'_correct']=perf.get(chosen+'_correct',0)+int(correct)
                if explore:perf['last_'+chosen]=tick
                cost+={'hard':200,'simple':100,'explore':EXPLORE_COST}[chosen]
                if correct and chosen=='explore':
                    # it read the clue right and found the place: what it takes enters the ecology from the wild
                    credit=min(FIND,s['wild'],10000-energy);s['wild']-=credit;s['found']+=credit
                elif correct:credit=min(1100 if hard else 600,s['reservoir'],10000-energy);s['reservoir']-=credit
                perf[chosen+'_paid']=perf.get(chosen+'_paid',perf[chosen+'_correct']-int(correct))+int(credit>0)
                perf['recent_'+chosen]=(perf.get('recent_'+chosen,[])+[int(credit>0)])[-6:]
                # Valence = net energy relative to resting (rest burns the base 300 only).
                net=credit-(cost-300)
                # A probe overrides the heart's own choice, so it is not fed back as that choice's outcome.
                if not probe:heart_loop.feedback(p,chosen,max(-1.,min(1.,net/600)),.2,'grounded-energy-outcome',origin='simulated')
            age=organism2.load(p).get('metabolic_age',0);bequest=0
            if s['config'].get('bequest') and age+1>=s['config']['max_age'] and energy+credit-cost>1:
                # v1022.8.2 r10: its last tick. What it has left (after this tick's cost) it sets aside for its successor
                bequest=min(energy+credit-cost-1,energy-1,6500)
                for i,part in enumerate((min(bequest,5000),bequest-min(bequest,5000))):
                    if part:organism2.resource_gift(p,part,hashlib.sha256(whole.canon({'tick':tick,'bequest':rid,'part':i,'amount':part})).hexdigest())
            if energy+credit<=cost or age+1>=s['config']['max_age']:evolution.select(p,'resource',seed=f"{s['seed']}|{rid}|{tick}")
            m=organism2.metabolic_tick(p,credit,cost,s['config']['max_age']);s['burned']+=m['burn'];whole.sync(p);s['runtimes'][rid]=_snapshot(d,rid)
            rows.append({'runtime':rid,'action':chosen,'question':query,'answer':answer,'expected':expected,'correct':correct,'uncertain':uncertain,'credit':credit,'burn':m['burn'],'energy_after':s['runtimes'][rid]['energy'],**({'niche':niche_row} if niche_row else {}),**({'bequest':bequest} if bequest else {})})
            if m['death_cause']:
                s['active'].remove(rid);s['deaths'].append({'runtime':rid,'tick':tick,'cause':m['death_cause']});maybe_crash('metabolism:after_death');_successor(d,s,rid,tick,bequest)
        shared=_share(d,s,tick) if s['config'].get('sharing') else []
        born=_births(d,s,tick) if s['config'].get('reproduction') else []
        s['tick']=tick;s['last_tick']={'tick':tick,'regenerated':regen,'actions':rows,**({'shared':shared} if shared else {}),
                                       **({'joined':joined} if joined else {}),**({'births':born} if born else {}),
                                       **({'wild':s['wild'],'found':s['found']} if explore else {})};_validate(s)
        atomic_write_bytes(root(d)/'ticks'/f'{tick:06d}.json',whole.canon(s['last_tick'])+b'\n');store.save(d,NS,COMPONENT,s)
    return summary(s)

# v1022.8.2 r10: the wild. A clue tells how much is left at a hidden place; reading it right is finding the place. The
# clue uses everyday event words: three a runtime knows on its own (cognition's bounded built-in words: 食べ, 使, もら),
# three only the public skills teach (盗まれ, 補充, 落として失い) and one no one was taught (拾い). So a runtime that
# learned reads 6 of the 7 kinds, one that did not reads 3: what it learned decides how well exploring feeds it.
FIND,EXPLORE_COST=1200,250
SMALLEST_SEED=2000   # with --bequest: the least a successor born in hard times starts with
CLUE_EVENTS=(('を落として失いました',-1),('もらいました',1),('盗まれました',-1),('使いました',-1),('補充しました',1),('食べました',-1),('拾いました',1))
def _clue(s,rid,tick):
    b=hashlib.sha256(f"{s['seed']}|explore|{rid}|{tick}".encode()).digest();per=6+b[0]%8;count=4+b[1]%6;used=1+b[2]%5
    words,sign=CLUE_EVENTS[b[3]%len(CLUE_EVENTS)]
    return f'隠し場所の手がかり：1袋に{per}個入りが{count}袋、ここにあります。{used}個{words}。ここに残っているのは何個？',str(per*count+sign*used)

# v1022.8.2 r10: founders born at different ticks, so the families do not all age and die together
def _join_founders(d,s,tick):
    out=[]
    while s['unborn'] and s['unborn'][0]<=tick and len(s['active'])<8:
        s['unborn'].pop(0);s['nursery']-=6500
        if len(s['runtimes'])>=bounds(s)[1]:s['reservoir']+=6500;continue   # it cannot be made: its seed goes to the commons
        out.append(_founder(d,s))
    return out

# v1022.8.2 r10: a living parent bears a child with its own energy, when its heart chooses to. The succession layer lets
# the heritable trait line pass only through a parent's irreversible death (V1018_PARENT_NOT_IRREVERSIBLY_DEAD), and
# that stays. So the child is a new individual (its own family line from here on), born of the parent's energy, taught
# its public skills (when learning is on), bound to it as kin in the ecology and in both hearts. No value profile passes.
BEAR_READY,BIRTH_ENDOWMENT,MAX_ACTIVE=9000,6500,8
def _births(d,s,tick):
    out=[];m=s['config']['max_age']
    for rid in sorted(s['active'],key=lambda r:(-s['runtimes'][r]['energy'],r)):
        if len(s['active'])>=MAX_ACTIVE or len(s['runtimes'])>=bounds(s)[1]:break
        perf=s['performance'][rid];p=child(d,rid)
        if s['runtimes'][rid]['energy']<BEAR_READY or perf['correct']<2:continue
        age=organism2.load(p).get('metabolic_age',0)
        last=max((b['tick'] for b in s['births'] if b['parent']==rid),default=None)
        if not m//4<=age<=m-4 or (last is not None and tick-last<m//4):continue
        # what pulls: a child to care for, and, when the living are few and the commons is full, its line going on (a
        # survival concern too: lines that selection made value survival over relationship still bear when few are left).
        # What holds back: how badly its work has paid lately, and how little the commons (all can see it) holds for one more
        paid=[x for k in ('recent_hard','recent_simple','recent_explore') for x in perf.get(k,[])]
        thriving=(sum(paid)+1)/(len(paid)+2);room=(MAX_ACTIVE-len(s['active']))/MAX_ACTIVE
        plenty=min(1.,s['reservoir']/(BIRTH_ENDOWMENT*len(s['active'])))
        opts=[{'id':'bear','signals':{'relationship':round(.6+.6*room,6),'survival':round(.5*room*plenty-.5*(1-thriving)-.5*(1-plenty),6)}},
              {'id':'not-now','signals':{'survival':.25}}]
        chosen=heart_loop.choose(p,opts,context=f'bear-tick-{tick}')['chosen'];whole.sync(p);s['runtimes'][rid]=_snapshot(d,rid)
        if chosen!='bear':out.append({'parent':rid,'child':None,'thriving':round(thriving,4),'plenty':round(plenty,4)});continue
        kid,_=_fresh(d,s);_cli(d,kid,'succession-founder-init');receipts=[]
        cultural=_culture(child(d,rid),child(d,kid),'living-parent-public-skills') if s['config']['learning'] else None
        for part in (5000,BIRTH_ENDOWMENT-5000):   # the child's seed energy, all of it from the parent
            r=hashlib.sha256(whole.canon({'tick':tick,'parent':rid,'child':kid,'part':part,'n':len(receipts)})).hexdigest()
            organism2.resource_gift(p,part,r);receipts.append(r)
        heart_loop.process_experience(child(d,kid),'support',.8,.5,'born-of','runtime:'+rid,origin='simulated')
        heart_loop.process_experience(p,'care',.5,.5,'bore-a-child','runtime:'+kid,origin='simulated')
        whole.sync(p);whole.sync(child(d,kid));s['runtimes'][rid]=_snapshot(d,rid);s['runtimes'][kid]=_snapshot(d,kid)
        s['active'].append(kid);s['performance'][kid]=_performance()
        s['births'].append({'tick':tick,'parent':rid,'child':kid,'public_learning_commitment':cultural,'trait_inheritance':False,
                            'funded_seed_energy':BIRTH_ENDOWMENT,'funded_by':{'parent':BIRTH_ENDOWMENT},'gift_receipts':receipts})
        out.append({'parent':rid,'child':kid,'thriving':round(thriving,4),'plenty':round(plenty,4)})
    return out

# v1022.8.2 relations: energy given between runtimes, decided by the giver's heart, its bond with the other weighing
HUNGRY,SATED,GIFT,KEEP_FLOOR=3000,7000,1000,4000
def _bond(d,giver,other):
    """what the giver's soul holds of the other runtime (its attachment, -1..1; 0 for one never met)"""
    try:return float(whole.load_soul(child(d,giver)).get('attachments',{}).get('runtime:'+other,0.0))
    except Exception:  # noqa: BLE001 - an unreadable soul gives no bond; the audits report it
        return 0.0
def _ask_heart(d,s,giver,other,context,cost,need):
    """the giver's heart chooses: give (the other's need and its bond with the other pull; what it costs itself, less when
    it has plenty, holds back) or keep. Its own values (inherited and lived) weigh both"""
    b=_bond(d,giver,other);surplus=max(0.,min(1.,(s['runtimes'][giver]['energy']-SATED)/(10000-SATED)))
    # what giving costs it weighs less the less of its own life is left (its energy will not serve it long)
    left=_life_left(d,s,giver)
    opts=[{'id':'give','signals':{'relationship':round(.3+.7*max(-1.,min(1.,b))+.6*need,6),'survival':round(-cost*(1-surplus)*left,6)}},
          {'id':'keep','signals':{'survival':.25}}]
    ok=heart_loop.choose(child(d,giver),opts,context=context)['chosen']=='give';whole.sync(child(d,giver))
    return ok,b
def _give(d,s,giver,taker,amount,what,theme,newborn=False):
    """move energy from one runtime to another (the total stays), and each lives it: the taker was helped by the giver"""
    receipt=hashlib.sha256(whole.canon({**what,'giver':giver,'taker':taker,'amount':amount})).hexdigest()
    pg,pt=child(d,giver),child(d,taker)
    organism2.resource_gift(pg,amount,receipt)
    if not newborn:organism2.resource_credit(pt,amount,receipt)
    heart_loop.process_experience(pt,'support',.8,.5,theme,'runtime:'+giver,origin='simulated')
    heart_loop.process_experience(pg,'care',.3,.3,theme,'runtime:'+taker,origin='simulated')
    whole.sync(pg);whole.sync(pt);s['runtimes'][giver]=_snapshot(d,giver)
    if not newborn:s['runtimes'][taker]=_snapshot(d,taker)
    rel=s.setdefault('relations',{'gifts':0,'energy_given':0,'returned':0,'refused':0,'raised':0,'pairs':{}})
    pair=f'{giver}>{taker}';back=f'{taker}>{giver}'
    rel['gifts']+=1;rel['energy_given']+=amount;rel['raised']+=int(newborn)
    if back in rel['pairs']:rel['returned']+=1          # it gives back to one that gave to it
    rel['pairs'][pair]=rel['pairs'].get(pair,0)+1
    return receipt
def _share(d,s,tick):
    out=[];rel=s.setdefault('relations',{'gifts':0,'energy_given':0,'returned':0,'refused':0,'raised':0,'pairs':{}})
    for taker in sorted([r for r in s['active'] if s['runtimes'][r]['energy']<HUNGRY],key=lambda r:s['runtimes'][r]['energy']):
        givers=sorted([r for r in s['active'] if r!=taker and s['runtimes'][r]['energy']>=SATED],key=lambda r:(-s['runtimes'][r]['energy'],r))
        if not givers:break
        giver=givers[0];ok,b=_ask_heart(d,s,giver,taker,f'share-tick-{tick}',.1,1-s['runtimes'][taker]['energy']/HUNGRY)
        if ok:_give(d,s,giver,taker,GIFT,{'tick':tick},'shared-energy');out.append({'giver':giver,'taker':taker,'amount':GIFT,'bond':round(b,4)})
        else:
            rel['refused']+=1;out.append({'giver':giver,'taker':taker,'amount':0,'bond':round(b,4)})
            s['runtimes'][giver]=_snapshot(d,giver)
    return out
def _life_left(d,s,rid):
    """the share of its life still ahead (1 newborn .. 0 at its last tick)"""
    age=organism2.load(child(d,rid)).get('metabolic_age',0);m=s['config']['max_age']
    return max(0.,min(1.,(m-age)/m))
def _pledges(d,s,parent,tick,need):
    out={}
    for r in sorted([r for r in s['active'] if r!=parent],key=lambda r:(-s['runtimes'][r]['energy'],r)):
        spare=s['runtimes'][r]['energy']-max(300,int(KEEP_FLOOR*_life_left(d,s,r)))
        if spare<=0:continue
        ok,_=_ask_heart(d,s,r,parent,f'raise-{parent}-tick-{tick}',.15,.5);s['runtimes'][r]=_snapshot(d,r)
        if ok:out[r]=min(spare,2500,need-sum(out.values()))
        if sum(out.values())>=need:break
    return {k:v for k,v in out.items() if v>0}

@transactional()
def environment(d,regeneration):
    """v1022.7.9: the environment changes from the next tick on (the regeneration of the shared reservoir), e.g. a
    drought. The runtimes are not told; they meet it. Every change is kept with its tick."""
    if type(regeneration) is not int or not 0<=regeneration<=100000:raise ValueError('V1022_RESOURCE_BOUND')
    s=copy.deepcopy(preflight(d));before=s['config']['regeneration']
    s.setdefault('environment_changes',[]).append({'tick':s['tick'],'from':before,'regeneration':regeneration})
    s['config']['regeneration']=regeneration;_validate(s);store.save(d,NS,COMPONENT,s)
    return {**summary(s),'environment_change':s['environment_changes'][-1]}

@transactional()
def grounded_reward(d,runtime_id,credit,receipt_sha256):
    """Transfer a verifier-bound finite reward into one actual runtime.

    The reward comes from the existing reservoir, so conservation is retained.
    The measured action must already be committed in the enclosing transaction.
    Receipt transfer does not advance age; metabolism.step owns elapsed ticks.
    """
    if not re.fullmatch(r'R\d{6}',runtime_id):raise ValueError('V1022_GROUNDED_RUNTIME_ID')
    if type(credit) is not int or not 1<=credit<=1000:raise ValueError('V1022_GROUNDED_CREDIT')
    if not re.fullmatch(r'[0-9a-f]{64}',receipt_sha256):raise ValueError('V1022_GROUNDED_RECEIPT')
    from . import grounded_sensor,sensor_action
    try:
        evidence=grounded_sensor.load(d)
        source=next(r for r in evidence['outcomes'] if whole.sha_obj(r['receipt_envelope'])==receipt_sha256)
        if (not source['success'] or source['runtime_id']!=runtime_id or source['resource_credit']!=credit
                or source['receipt_envelope']['payload']['schema']!=sensor_action.RECEIPT_SCHEMA):
            raise ValueError('authorization')
        intent=sensor_action.authorize(evidence,source['receipt_envelope']['payload'])
    except (ValueError,KeyError,StopIteration) as exc:
        raise ValueError('V1022_GROUNDED_AUTHORIZATION_REQUIRED') from exc
    s=copy.deepcopy(preflight(d));rewards=s.setdefault('grounded_rewards',[])
    if runtime_id not in s['active']:raise ValueError('V1022_GROUNDED_RUNTIME_INACTIVE')
    if s['runtimes'][runtime_id]['whole_sha256']!=intent['runtime_head_sha256']:
        raise ValueError('V1022_GROUNDED_RUNTIME_HEAD_CHANGED')
    if any(row['receipt_sha256']==receipt_sha256 for row in rewards):raise ValueError('V1022_GROUNDED_RECEIPT_REPLAY')
    p=child(d,runtime_id);before=s['runtimes'][runtime_id]['energy'];room=max(0,10000-before)
    paid=min(credit,s['reservoir'],room)
    if paid<=0:raise ValueError('V1022_GROUNDED_NO_RESOURCE_OR_CAPACITY')
    s['reservoir']-=paid
    m=organism2.resource_credit(p,paid,receipt_sha256);whole.sync(p)
    s['runtimes'][runtime_id]=_snapshot(d,runtime_id)
    row={'seq':len(rewards)+1,'runtime':runtime_id,'receipt_sha256':receipt_sha256,
         'runtime_head_before_sha256':intent['runtime_head_sha256'],
         'requested':credit,'paid':paid,'energy_before':before,
         'energy_after':s['runtimes'][runtime_id]['energy'],'burn':m['burn'],'death_cause':m['death_cause']}
    rewards.append(row)
    if m['death_cause']:
        s['active'].remove(runtime_id);s['deaths'].append({'runtime':runtime_id,'tick':s['tick'],'cause':m['death_cause'],'source':'grounded_reward'})
        _successor(d,s,runtime_id,s['tick'])
    _validate(s);store.save(d,NS,COMPONENT,s)
    return {'ok':True,'version':'v1022.7.3','runtime':runtime_id,'requested':credit,'paid':paid,
            'energy_before':before,'energy_after':s['runtimes'][runtime_id]['energy'],
            'reservoir_after':s['reservoir'],'resource_conservation':True,'death_cause':m['death_cause']}

def summary(s):
    total=lambda k:sum(p[k] for p in s['performance'].values())
    return {'ok':True,'version':'v1022','tick':s['tick'],'active_runtime_count':len(s['active']),'total_runtime_count':len(s['runtimes']),
        'actual_successions':len(s['successions']),'max_generation':max((r['generation'] for r in s['runtimes'].values()),default=0),
        'reservoir':s['reservoir'],'burned':s['burned'],'initial_total':s['initial_total'],'regenerated':s['regenerated'],
        'living_energy':sum(s['runtimes'][r]['energy'] for r in s['active']),**{k:total(k) for k in ('attempts','correct','wrong','abstained','hard_attempts','hard_correct')},
        'deaths':s['deaths'],'successions':s['successions'],'grounded_rewards':s.get('grounded_rewards',[]),'last_tick':s['last_tick'],'claim_boundary':s['claim_boundary'],
        'bounds':dict(zip(('max_ticks','max_runtimes'),bounds(s))),
        'alive':[{'runtime':r,'family':s['runtimes'][r]['family'],'generation':s['runtimes'][r]['generation'],'energy':s['runtimes'][r]['energy']} for r in s['active']],
        'sharing':bool(s['config'].get('sharing')),'relations':{k:v for k,v in s.get('relations',{}).items() if k!='pairs'},'regeneration':s['config']['regeneration'],'environment_changes':s.get('environment_changes',[]),
        **({'stagger':True,'unborn':s['unborn'],'nursery':s['nursery']} if 'nursery' in s else {}),
        **({'reproduction':True,'births':s['births']} if 'births' in s else {}),**({'bequest':True} if s['config'].get('bequest') else {}),
        **({'explore':s['config']['explore'],'wild':s['wild'],'found':s['found'],
            **{k:sum(p.get(k,0) for p in s['performance'].values()) for k in ('explore_attempts','explore_correct','explore_paid')}} if 'wild' in s else {}),
        **({'research_niche':(__import__('tukuyo_v1023r.changing_niche',fromlist=['summary']).summary(s['research'],s['seed'],s['tick'],s['config']['world_change_interval'])
             if s['config'].get('adaptive_goals') else __import__('tukuyo_v1023r.niche',fromlist=['summary']).summary(s['research'],s['seed'])),
            'research_claim_boundary':s['research']['claim_boundary']} if 'research' in s else {})}
def status(d):return summary(preflight(d))
def audit(d):
    try:return {**status(d),'resource_conservation':True,'errors':[]}
    except Exception as e:return {'ok':False,'version':'v1022','errors':[str(e)]}
