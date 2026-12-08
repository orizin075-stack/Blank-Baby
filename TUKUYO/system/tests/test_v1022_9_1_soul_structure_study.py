"""v1022.9.1: the tool of the soul structure study (tools/soul_structure_study.py) measures what it says.

Its small linear algebra, its negative control (a signed tally: what it finds, it finds), the code it reads for where
the soul acts back, and twins lived through the real soul law."""
import json,os,shutil,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'src'))
import soul_structure_study as S

def test_the_linear_algebra():
    X=[[i,(i*7)%5] for i in range(20)];y=[3*a-2*b+1 for a,b in X]
    assert S.loo_r2(X,y,lam=1e-6)>0.999 and S.loo_r2(X,[1.0]*20) is None
    ev=S._eigenvalues([[2,1,0],[1,2,0],[0,0,5]])
    assert [round(x,6) for x in ev]==[5,3,1]
    rows=[{'a':float(i),'b':float(2*i),'c':float((i*13)%7)} for i in range(30)]
    d=S.dimensionality(rows,['a','b','c'])                                     # a and b are one direction
    assert d['numbers']==3 and 1.0<d['participation_ratio']<2.0

def test_the_tally_finds_what_it_finds(tmp_path):
    t=S.Tally(tmp_path/'t').init('T')
    for ex in ([['parent_help',0.4,0.2,'g4:reading','parent:claude']],[['parent_error',-0.3,0.2,'g4:reading','parent:gemini'],['honesty',0.5,0.3,'g4:withheld','']]):t.record(ex)
    assert t.audit()==[] and t.counts()=={'parent_help|parent:claude':1,'parent_error|parent:gemini':1,'honesty|-':1}
    assert t.order()==['claude','chatgpt','gemini'] and t.tells()=={'parent_help':1,'parent_error':1,'honesty':1}
    # an episode written ahead and not appended is finished at the next start, once
    (t.d/'pending.json').write_text(json.dumps({'seq':3,'experiences':[['learning',0.5,0.4,'g4:x','']]}));t.start();t.start()
    assert len(t.lines()[0])==3 and t.audit()==[] and not (t.d/'pending.json').exists()
    # a torn last line is cut
    with t.j.open('a') as h:h.write('{"body": {"torn')
    assert 'TORN' in t.audit();t.start();assert t.audit()==[]
    # an edited line, and a journal cut back, are found
    c=S.Tally(tmp_path/'c');shutil.copytree(t.d,c.d);ls,_=c.lines();x=json.loads(ls[0]);x['body']['experiences'][0][0]='honesty'
    c.j.write_text('\n'.join([json.dumps(x,sort_keys=True)]+ls[1:])+'\n');assert any(e.startswith('SIGNATURE') for e in c.audit())
    k=S.Tally(tmp_path/'k');shutil.copytree(t.d,k.d);ls,_=k.lines();k.j.write_text('\n'.join(ls[:-1])+'\n');assert 'HEAD' in k.audit()

def test_where_the_soul_acts_back_and_the_numbers_a_person_set():
    reach=S.m8_reach();found={(x['file'],x['function']):set(x['reads']) for x in reach}
    assert 'self_doubted' in found[('tukuyo_g4/api.py','solve')]
    assert any(f=='run_tukuyo.py' and 'trust_order' in r for (f,_),r in found.items())
    assert any('voice' in r for r in found.values())
    c=S.m9_constants();assert c['law']['TEMPERAMENT']==5 and c['law_total']>=10 and c['experience_kinds_in_the_table']>=10

def test_twins_through_the_real_soul_law(tmp_path):
    nb=S.newborn(tmp_path,os.environ.get('TUKUYO_TEST_RUNTIME_ANCHOR'))
    f=S.upbringing(3);ev=S.events(f,3,25)
    a=S.live(nb,tmp_path,'a',ev);b=S.live(nb,tmp_path,'b',S.events(f,3,25));c=S.live(nb,tmp_path,'c',S.events(S.upbringing(4),4,25))
    assert a==b and a[0]!=c[0]
    assert set(a[0])>={'value:curiosity','trust:claude','bond:gemini'} and a[0]['value:survival']==0.8   # gen-4 experiences do not move survival
