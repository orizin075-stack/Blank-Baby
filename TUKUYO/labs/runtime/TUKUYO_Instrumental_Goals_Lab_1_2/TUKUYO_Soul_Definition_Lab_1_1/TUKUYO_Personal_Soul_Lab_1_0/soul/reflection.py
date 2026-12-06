"""Reconstruct a functional self-account, including what would have happened without the learned corrections."""
from memory import read,recall,require
def rank(effects,ref):
    weights=ref['profile_used']['perspective_weights'];scores={};conf=0
    for opt,e in effects.items():
        score=sum(weights[k]*e[k] for k in ('self_wellbeing','others_wellbeing','future_self','truth_consistency'))-weights['bodily_cost']*e['bodily_cost']-.15*e['uncertainty']
        scores[opt]=round(ref['heart_base_scores'][opt]+ref['functional_adjustments'][opt]+round(max(-1.5,min(1.5,score)),6),6)
        conf+=min(e[k]*e[j] for k,j in [('self_wellbeing','others_wellbeing'),('self_wellbeing','future_self'),('others_wellbeing','future_self')])<0
    a,b=sorted(scores,key=lambda x:(scores[x],x),reverse=True);threshold=round(min(.3,.1+.08*sum(e['uncertainty'] for e in effects.values())/2+.05*bool(conf)),6)
    return a if round(scores[a]-scores[b],6)>=threshold else None
def explain(home,decision=None):
    cue=recall(home);d=home/'individual';history=read(d/'evidence_bound_soul/STATE.json')['state']['decisions']
    row=history[-1] if decision is None else next((x for x in history if x['decision_sha256']==decision),None)
    require(row is not None,'NOT_IN_MY_HISTORY')
    refs=read(d/'reflective_soul/STATE.json')['state']['decisions'];ref=next(x for x in refs if x['decision_sha256']==row['reflective_decision_sha256'])
    c=row['experience_learning'];actual=rank(c['applied_effects'],ref);counter=rank(row['aggregated_effects'],ref);require(actual==row['chosen'],'SCORE_REPLAY')
    sources=[{'previous_decision':k['decision_sha256'],'outcome_reports':k['origin']['report_sha256s'],'prediction_error':k['prediction_error']} for e in c['options'].values() for k in e['cases']]
    labels={'text_copy':'テキスト方式','byte_copy':'バイト方式',None:'判断保留'}
    where=row['context'];incl=where.startswith('file-copy/personal-cue-v1/')
    text=(f"この判断で参照できた自分の経験は{len(sources)}件。選択は{labels[actual]}。"
          + (f"経験による補正だけを外すと{labels[counter]}になる。" if actual!=counter else '経験による補正を外しても選択は同じ。'))
    return {'individual_id':cue['identity']['individual_id'],'decision':row['decision_sha256'],'context':where,
            'used_personal_cue':incl,'decision_with_experience':actual,'same_state_without_correction':counter,
            'experience_changed_action':actual!=counter,'sources':sources,'explanation_ja':text}
