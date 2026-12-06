"""A read-only, evidence-linked evaluation of personal forecasts."""
from . import calibrated_life as life
from tukuyo_v977 import whole_state as whole

def summarize(rows):
    work=[r for r in rows if r['action']=='work']
    confident=[r for r in work if r['assurance']['high_assurance']]
    failed=[r for r in work if r['observation']['y']==0]
    over=[r for r in confident if r['observation']['y']==0]
    def refs(records):
        return [dict(seq=r['seq'],entry_sha256=r['sha256'],input=r['input']) for r in records[-8:]]
    proposal=('recheck_overconfident_input' if over else 'investigate_failed_work' if failed else
              'collect_personal_work' if not work else 'repeat_in_changed_conditions')
    return dict(personal_work=len(work),failed_work=len(failed),high_confidence=len(confident),
                high_confidence_failures=len(over),
                work_brier=sum((r['prediction']-r['observation']['y'])**2 for r in work)/len(work) if work else None,
                proposed_check=proposal,support=refs(over or failed or work),proposal_executed=False)

def reflect(data):
    audit=life.audit(data,use_memo=False)
    if not audit.get('ok') or not whole.audit(data).get('ok'):raise ValueError('REFLECTION_REQUIRES_VALID_HISTORY')
    state=life.load(data);rows=life.episodes(data,state);seed=life._seed(data)
    return dict(ok=True,schema='tukuyo.v1022_8_5.reflection/1',individual_id=state['individual_id'],
                journal_head=state['journal_head'],episodes=len(rows),origin='simulation',
                inherited_observations=len(seed['payload']['observations']) if seed else 0,
                **summarize(rows))
