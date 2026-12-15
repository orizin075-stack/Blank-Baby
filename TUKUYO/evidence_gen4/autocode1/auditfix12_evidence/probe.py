"""Run once per version from system/, using synthetic training examples."""
import json,sys,tempfile,hashlib
from pathlib import Path
sys.path.insert(0,str(Path('tests').resolve()))
from test_v1022_9_self_code import cli
from test_g4_learn import T,READING
from tukuyo_g4 import api, learn, life, own
from tukuyo_v977 import whole_state as w
def out(**x):print(json.dumps(x,ensure_ascii=False),flush=True)
def spec(n,sign):
    facts=[dict(eq=f['eq'].replace('30',str(n)).replace(' - ',f' {sign} '),span=f['span'].replace('30',str(n))) for f in READING['facts']]
    return dict(schema='tukuyo.g4.fpl/1',lang='en',text=T.replace('30',str(n)),quantities=READING['quantities'],ask='number',unused=[],facts=facts)
prov={'parents':['claude','gemini'],'route':'simulated'}
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    d=base/'learn'
    init=cli(d,'init','--individual-id','CONFLICT')
    assert init['ok']
    out(revision=init['release_revision'])
    store=learn.Store(d/'g4')
    test=T.replace('30','45')
    for n,sign in [(30,'+'),(33,'-'),(36,'-'),(36,'-'),(39,'-')]:
        tid=store.add(spec(n,sign),prov)
        a=store.audit()
        out(input=n,method=sign,accepted=bool(tid),available=bool(store.find(test)),audit=a,answer=api.solve(test,data=d,llm='off',learn=False)['answer'])
        if n==33:out(conflicted_cli=cli(d,'g4-audit')['ok'],whole_intact=cli(d,'whole-audit')['ok'])
    out(transfer=cli(d,'g4-solve','--llm','off','--',test)['answer'],audits={k:cli(d,k)['ok'] for k in ('g4-audit','whole-audit','soul-identity-audit')})
    d=base/'legacy'
    assert cli(d,'init','--individual-id','LEGACY')['ok']
    p=d/'g4/life.json';p.parent.mkdir(exist_ok=True);p.write_text('{"first_alone_broken":["old"]}')
    before=p.read_bytes()
    r=cli(d,'g4-adopt-legacy','--yes')
    out(legacy_ok=r['ok'],error=r.get('error'),unchanged=before==p.read_bytes(),adopted=r.get('adopted'))
    d=base/'law'
    assert cli(d,'init','--individual-id','LAW')['ok']
    p=life._episode_path(d);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(dict(schema=life.EPISODE,individual_id=own.individual(d),law='bad',soul_seq_before=life._soul_seq(d),experiences=[['honesty',0.5,0.3,'g4:withheld','']],life_after={'first_alone':[]})))
    before=p.read_bytes()
    r=cli(d,'g4-audit')
    out(startup_error=r.get('error'),aside=r.get('episode_set_aside'),pending=p.exists(),preserved=any(f.read_bytes()==before for f in p.parent.glob('EPISODE.abandoned*.json')),whole=cli(d,'whole-audit')['ok'])
