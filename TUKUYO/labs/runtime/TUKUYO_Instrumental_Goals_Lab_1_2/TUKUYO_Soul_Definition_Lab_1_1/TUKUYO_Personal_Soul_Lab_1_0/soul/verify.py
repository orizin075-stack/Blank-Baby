"""Check portable evidence without private credentials, experimental mode labels, or use of the original files."""
from pathlib import Path
import argparse
from memory import read,recall,require,sha,context,verify_envelope
from reflection import explain
from bridge import whole,replay
from tukuyo_v1022 import soul_integrity as si
HERE=Path(__file__).resolve().parent
def home_check(base,arm,panel):
    home=base/arm;d=home/'individual';outputs=base/(arm+'-outputs')
    cue=recall(home);key=(d/'v977/whole_state.pub').read_text().strip()
    rows=read(outputs/'choices.json');sig=read(outputs/'signed-choices.json')
    require(verify_envelope(sig,key) and sig['payload']==dict(schema='personal-actions/1',identity=cue['identity'],choices_sha256=whole.sha_obj(rows),cue_sha256=whole.sha_obj(cue)),'ACTION_RECEIPT')
    history=read(d/'evidence_bound_soul/STATE.json')['state']['decisions']
    flat={v['decision_sha256']:v for v in history};inputs=[p['source'].encode() for p in panel]+[b'x\ry',b'x\r\ny\nz',b'\xff\xfe',b'no newline']
    require(len(rows)==len(inputs)==16 and len(history)==18,'FRONTIER')
    counts=0
    for i,(b,row) in enumerate(zip(inputs,rows)):
        require(row['input_sha256']==sha(b),'PROBE_INPUT')
        if i>=12:
            require(row['chosen'] is None and not (outputs/str(i)).exists() and row['reason']=='OUTSIDE_TESTED_FORMAT','OUTSIDE');continue
        dec=flat[row['decision']];ctx=context(cue,b);choice=dec['chosen']
        require(dec['context']==row['context']==ctx and choice==row['chosen'] and dec['seq']==7+i,'ACTION_BINDING')
        for j,env in enumerate(dec['assessment_envelopes']):
            require(env['payload']['evidence_sha256']==whole.sha_obj(['fixed-prior',ctx,6+i,j,sha(b)]),'INPUT_BINDING')
        actual=(outputs/str(i)/'output').read_bytes()
        require((outputs/str(i)/'source').read_bytes()==b and actual==(b if choice=='byte_copy' else b.replace(b'\r\n',b'\n')) and row['matched']==(actual==b),'READBACK')
        eligible=dec['experience_learning']['options']['text_copy']['cases']
        require(row['cases']==[{'decision':c['decision_sha256'],'reports':c['origin']['report_sha256s'],'prediction_error':c['prediction_error']} for c in eligible],'REASONS')
        require(row['eligible']==len(eligible)==(2 if arm=='experienced' else 0),'EXPERIENCE')
        counts+=actual==b
    saved=read(outputs/'reasons.json')
    require(saved==[explain(home,rows[i]['decision']) for i in (0,1)],'REFLECTION_REPLAY')
    require([r['experience_changed_action'] for r in saved]==[False,arm=='experienced'],'ABLATION')
    require(counts==(12 if arm=='experienced' else 6),'FINAL_ACCURACY')
    return history,cue
def values_check(base):
    records=read(base/'values.json');require(len(records)==3,'VALUE_COUNT')
    for name,v in zip(('neutral','one','two'),records):
        h=base/name;d=h/'individual';cue=recall(h);env=read(d/'v977/UNIFIED_STATE.json');key=cue['identity']['whole_public_key']
        state_file=d/'soul_integrity/STATE.json'
        require(verify_envelope(env,key) and env['payload']['component_hashes']['whole_soul_integrity']==sha(state_file.read_bytes()),'VALUE_STATE')
        s=read(state_file)['state'];si.validate(s);decision=s['decisions'][-1]
        require(decision['chosen']==v['choice']==('disclose_failure' if name=='two' else 'keep_private') and decision['counterfactual_without_integrated_soul']==v['without_functional_soul']=='keep_private','VALUE_DECISION')
        require(v['common_failure_report'] in decision['context'] and list(x['theme'] for x in decision['active_commitments'])==v['commitments'],'VALUE_BASIS')
        known=[x['report'] for x in read(d/'experience_provenance/STATE.json')['state']['bindings'] if whole.sha_obj(x['report'])==v['common_failure_report']]
        require(len(known)==1 and known[0]['payload']['raw_evidence']['byte_equal'] is False,'PERSONAL_FAILURE')
        msg=read(base/(name+'.json'));require(msg==v['actual_local_report'],'LOCAL_REPORT')
        if name=='two':
            q=known[0]['payload'];require(msg['source_report']==whole.sha_obj(known[0]) and msg['decision']==q['decision_sha256'] and msg['input_sha256']==q['raw_evidence']['input_sha256'] and msg['output_sha256']==q['raw_evidence']['output_sha256'],'WRONG_REPORT')
        else:require(msg=={'statement':'報告を保留します。'},'WITHHELD')
    require(len({r['common_failure_report'] for r in records})==1,'NOT_PAIRED')
def main(base):
    panel=read(HERE/'panel.json')
    require(sha((HERE/'panel.json').read_bytes())=='d5cf8cf27e2e3b45f6dc25cf574b4461cf6a6236a0dd4809733cb4d79ee1f086','PANEL_CHANGED')
    x,c=home_check(base,'experienced',panel);y,v=home_check(base,'withheld',panel)
    require(x[:2]==y[:2] and c==v,'NOT_SAME_PREFIX')
    for a,b in zip(x[2:],y[2:]):require(a['aggregated_effects']==b['aggregated_effects'] and a['core_options']==b['core_options'] and a['context']==b['context'],'DIFFERENT_PRIORS')
    other=base/'other';legit=recall(other)
    require(legit['identity']['individual_id']==c['identity']['individual_id'] and legit['identity']['whole_public_key']!=c['identity']['whole_public_key'],'FOREIGN_CONTROL')
    try:recall(other,base/'experienced/personal-cue.json')
    except ValueError as exc:require(str(exc)=='NOT_MY_SIGNED_CUE','FOREIGN_REASON')
    else:raise ValueError('ACCEPTED_FOREIGN_CUE')
    values_check(base/'values')
    print('PASS: own history 12/12; withheld 6/12; foreign refused; 3 commitment arms replayed.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args();main(a.evidence)
