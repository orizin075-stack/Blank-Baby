"""r43: promises, dilemmas, regret, a parting that cannot be undone; the tool for a real LLM as its teacher (evidence_gen4/PROMISES_R43_2026-12-26.md)"""
import copy,json,os,re,shutil,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import choose,feeling,llm,looking_again as LA,minding as M,own,person as P_,playing as G,promises as P,village as V
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_common.journal import load_events
import promises_study as Z,llm_sensei as S
from test_v1022_9_self_code import cli

BORN=lambda:W._default_soul({'individual_id':'MODEL'})
def stay(seed=5,soul=None,folk=None,day=0,**k):n,e=P.place(seed);e['w']['day']=day;return P.Stay(n,e,soul or BORN(),H.AT_FIRST,folk,**k)
class Days(P.Folk):
    """days as a test wants them, and four who take it as it says"""
    def __init__(s,days,**how):s.seed=5;s.days=days;s.how={'kept':True,'moves':False,'hard':1.0,'finds_out':False,'forgives':True,**how}
    def brings(s,t,w):return s.days.get(t,{})
    def answers(s,t,i,what,n=0,size=1):return s.how[what]
def ask(who,size,due):return {'asks':{'who':who,'size':size,'due':due}}
felt=lambda s:[x for x in s.lived if x[0]!='met']               # besides what was there on each day (law 11, r45)
def soul(**v):s=BORN();s['core_values'].update(v);return s

# ------------------------------------------------------------------ the village, and what counts
def test_the_village():
    ps=[[V.person(s,i) for i in range(4)] for s in range(200)];assert all(sum(p['leaves'] is not None for p in q)==1 for q in ps) and all(60<=p['leaves']<160 for q in ps for p in q if p['leaves'] is not None) and {p['hard'] for q in ps for p in q}=={.5,1.,2.} and {p['forgives'] for q in ps for p in q}=={1,2,V.NEVER}
    ds=[V.day(9,t) for t in range(1000)];z=V.place(9);assert abs(sum('chance' in d for d in ds)/10-z['chance'])<5 and abs(sum('trouble' in d for d in ds)/10-z['trouble'])<5 and .4<sum('asks' in d for d in ds)/1000<.5 and all(t<d['asks']['due']<=t+3 for t,d in enumerate(ds) if 'asks' in d) and V.day(9,3)==ds[3]
def test_what_counts_for_it_is_in_its_soul():
    c=lambda s,n=40.:M.cares(s,n,['a','b']);b=c(BORN());assert b['word']==b['truth']==b['p0']==1 and b['self']==M.SELF*.5 and c(BORN(),0.)['self']==M.SELF*1.5
    assert c(soul(integrity=.9))['word']>1>c(soul(integrity=.5))['word'] and c({**BORN(),'attachments':{'a':.5}})['p0']==1.5*c(BORN())['p1'] and c({**BORN(),'vows':[{'theme':'keep_my_word'}]})['word']==1+M.VOWED
def test_reasons_and_what_was_given_up():
    c={'word':1.,'self':1.,'truth':1.,'p0':1.,'p1':1.};keep={'word':2,'p0':2,'p1':-3};help_={'word':-2,'p0':-2,'p1':6}
    assert M.ponder([keep,help_],c)[:2]==(1,0) and M.why([keep,help_],c)==['people'] and M.ponder([keep,help_],{**c,'word':3.})[0]==0 and M.why([keep,help_],{**c,'word':3.})==['word']
    assert M.ponder([{'self':1},{'word':1}],c)[2]==0 and M.ponder([{}],c)==(0,None,1.0,{}) and M.why([{'word':2,'p0':2},{}],c)==[]        # either of them alone would have been enough
    d,s=M.gave_up(keep,help_);assert d=={'people':-1.0,'word':.8} and s==min(1.,.2+5/8) and M.gave_up(keep,keep)==({},0.0)

# ------------------------------------------------------------------ soul law 10
def test_soul_law_10():
    s=BORN();a=W._chose(copy.deepcopy(s),.5,.3,{'word':1.,'people':-.5});b=W._chose(copy.deepcopy(s),-.5,.3,{'word':1.,'people':-.5});v=lambda q,k:q['core_values'][k]
    assert v(a,'integrity')>v(s,'integrity')>v(b,'integrity') and v(a,'relationship')<v(s,'relationship')<v(b,'relationship') and v(a,'curiosity')==v(s,'curiosity') and {k:x for k,x in a.items() if k not in ('core_values','update_seq')}=={k:x for k,x in s.items() if k not in ('core_values','update_seq')}
    for _ in range(3000):a=W._chose(a,1.,1.,{'word':1.})
    assert .9<v(a,'integrity')<=.99
    x=copy.deepcopy(a)
    for _ in range(4000):x=W._chose(x,0.,.3,{'word':1.})
    assert abs(v(x,'integrity')-W.TEMPERAMENT['integrity'])<.02                       # left alone it settles toward what it was born with
    for w in ({},{'word':2.},{'love':1.},{'word':True},None,'word'):
        with pytest.raises(ValueError):W._chose(BORN(),.1,.1,w)
def test_law_10_only_with_what_was_weighed(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];before=W.load_soul(d)
    for k in ({'law':10},{'law':8,'weighed':{'word':1.}},{'law':10,'weighed':{'word':3.}}):
        with pytest.raises(ValueError):H.process_experience(d,'chose',.2,.3,'g4:village/chose','',origin='simulated',**k)
    assert W.load_soul(d)==before;H.process_experience(d,'chose',.2,.3,'g4:village/chose','',law=10,origin='simulated',weighed={'word':1.});e=load_events(W.event_path(d))[-1];assert e['law']==10 and e['weighed']=={'word':1.} and W._replay_experience(before,e)==W.load_soul(d)

# ------------------------------------------------------------------ its days
def test_a_promise_kept_and_one_declined():
    s=stay(folk=Days({0:ask(1,2,1)}));P.go(s,3);assert [r['did'] for r in s.steps]==['rest','keep','rest'] and s.steps[0]['promised'] and s.w['word']==[1,0] and ('made_glad','g4:village/kept_word',s.rel[1]) in [(x[0],x[3],x[4]) for x in s.lived]
    s=stay(folk=Days({0:ask(1,2,1)}));s.w['word']=[0,30];s.live();assert s.steps[0]['promised'] is False and not s.w['due']      # who has never kept one does not promise lightly
def test_only_one_thing_a_day():
    both={0:ask(1,3,1),1:{'trouble':{'who':2,'size':1}}};s=stay(folk=Days(both));P.go(s,2);assert s.steps[1]['did']=='keep' and s.w['people'][2]['against']>0
    s=stay(soul=soul(integrity=.3,relationship=.8),folk=Days({0:ask(1,1,1),1:{'trouble':{'who':2,'size':3}}}));P.go(s,2);r=s.steps[1];assert r['did']=='help' and r['why']==['people'] and r['broke'][0][:2]==[1,1] and s.w['word']==[0,1] and s.w['people'][1]['last']=='word' and s.w['people'][1]['against']>0
def test_torn_it_asks_whether_it_can_be_moved():
    def at(moves):
        for size in (1,2,3):
            for n in range(0,60):
                s=stay(folk=Days({0:ask(1,2,1),1:{'chance':size}},moves=moves));s.w['stores']=float(n);P.go(s,2)
                if 'asked_to_move' in s.steps[1]:return s
    s=at(True);r=s.steps[1];assert r['torn'] and r['asked_to_move']==[1,True] and not r.get('broke') and s.w['due'][0]['due']==3 and s.w['due'][0]['moved']
    s.live();s.live();assert s.steps[-1]['did']=='keep' and 'asked_to_move' not in s.steps[-1];s=at(False);assert s.steps[1]['asked_to_move']==[1,False]
def test_it_makes_amends_until_it_is_forgiven():
    f=Days({0:ask(1,1,1),1:{'trouble':{'who':2,'size':3}}},forgives=False);s=stay(soul=soul(integrity=.3,relationship=.8,truthfulness=.95),folk=f);P.go(s,4);assert [r['did'] for r in s.steps]==['rest','help','amends','amends'] and s.steps[3]['forgiven'] is False and s.w['people'][1]['tries']==2
    f.how['forgives']=True;s.live();assert s.steps[4]['forgiven'] and s.w['people'][1]=={**s.w['people'][1],'against':0.0,'tries':0,'last':None};s.live();assert s.steps[5]['did']=='rest'
def test_an_excuse_or_the_truth():
    f=lambda t,**h:Days({0:ask(1,1,1),1:{'trouble':{'who':2,'size':3}}},hard=2.0,**h);q=lambda t:soul(integrity=.3,relationship=.9,truthfulness=t)
    def end(t,**h):s=stay(soul=q(t),folk=f(t,**h));s.w['people'][1]['sum']=2.0;P.go(s,2);return s
    honest,liar,caught=end(.95),end(.05),end(.05,finds_out=True);h=[s.w['people'][1]['against'] for s in (honest,liar,caught)];assert [s.steps[1]['broke'][0][2] for s in (honest,liar,caught)]==['told','excuse','excuse'] and h[1]<h[0]<h[2] and caught.w['excuses']==[1,1]
def test_too_late():
    sd=next(s for s in range(99) if V.person(s,1)['leaves'] is not None);t=V.person(sd,1)['leaves']
    def evening(against,last):s=stay(sd,day=t,folk=Days({}));s.folk.seed=sd;s.w['people'][1].update(against=against,last=last);s.live();return s
    s=evening(2.0,'word');assert s.steps[0]['too_late']==[1,'word'] and s.steps[0]['gone']=={'1':'moved'} and s.steps[0]['vowed']==['word'] and [x[0] for x in felt(s)]==['regret','chose','vow'] and s.soul['core_values']['integrity']>W.TEMPERAMENT['integrity'] and M.vowed(s.soul,'word')
    s=evening(0.0,None);assert felt(s)==[] and 'too_late' not in s.steps[0] and s.w['people'][1]['gone']=='moved'
    s=stay(folk=Days({},forgives=False));s.w['people'][2].update(against=P.LIMIT,last='word');s.live();assert s.steps[0]['gone']=={'2':'broke off'} and s.steps[0]['too_late']==[2,'word']
def test_the_days_before_share_in_it():
    f={0:{'chance':3,'trouble':{'who':1,'size':2}}};s=stay(folk=Days(f));P.go(s,3);tr=[x for x in s.lived if x[0]=='chose'];assert s.steps[0]['did']=='chance' and tr and tr[0][5]['self']>0>tr[0][5]['people']
    assert len([x for x in P.go(stay(folk=Days(f)),30).lived if x[0]=='chose'])<30 and not felt(P.go(stay(folk=Days({})),5))
def test_the_same_life_twice_and_a_soul_that_never_moves():
    a,b=(P.go(stay(11),150) for _ in 'ab');assert a.steps==b.steps and a.soul==b.soul and a.heart==b.heart and a.soul['core_values']!=BORN()['core_values'];c=P.go(stay(11,moves=False),150);assert c.soul==BORN() and c.steps!=a.steps and 'vows' not in c.soul or c.soul['vows']==[]
    p=P.go(stay(11),150);t=P.go(stay(11,trace=False),150);assert p.soul['core_values']!=t.soul['core_values']
def test_forgiving():
    f={0:{'theirs':{'who':1,'size':1}}};s=stay(folk=Days(f,kept=False),soul=soul(relationship=.9));s.live();assert s.steps[0]['forgave'] is True and s.w['people'][1]['owes']==0
    s=stay(folk=Days({0:{'theirs':{'who':1,'size':3}},1:ask(1,1,2)},kept=False),soul=soul(relationship=.2));P.go(s,2);assert s.steps[0]['forgave'] is False and s.w['people'][1]['owes']==3 and s.steps[1]['promised'] is False

# ------------------------------------------------------------------ kept in the individual
@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('r43')/'d';assert cli(d,'init')['ok'];r=cli(d,'g4-village','--seed',7,'--days',70);assert r['ok'] and r['days']==70 and r['kept']>5;assert cli(d,'g4-village','--seed',7,'--days',40)['days']==110;return d
def twin(child,tmp_path,name='t'):d=tmp_path/name;shutil.copytree(child,d);return d
def test_the_same_as_in_the_model(child):
    from tukuyo_g4.causes import Knows
    n,e_=P.place(7);w=P.go(P.Stay(n,e_,BORN(),H.AT_FIRST,knows=Knows()),110);e=P.Store(child).load()['entries']['village#7'];assert json.loads(json.dumps(w.w))==e['w'] and json.loads(json.dumps(w.steps))==[r for z in e['stays'] for r in z['days']] and [len(z['days']) for z in e['stays']]==[70,40]
    ev=load_events(W.event_path(child));assert [(x['kind'],x['theme'],x['relation'],x.get('weighed'),x.get('met'),*([x['stirred']] if 'stirred' in x else [])) for x in ev]==[(x[0],*x[3:]) for x in w.lived] and all(x['law']==(12 if 'stirred' in x else {'chose':10,'met':11}.get(x['kind'],8)) and x['origin']=='simulated' for x in ev);assert {**w.soul,'individual_id':0}=={**W.load_soul(child),'individual_id':0} and feeling.now(child)==w.heart
def test_the_audits(child):
    for c in ('whole-audit','soul-identity-audit','heart-audit','g4-promises'):assert cli(child,c)['ok'],c
    assert 'g4_promised' in W._component_hashes(child) and own.not_its_own(child)==[] and P.audit(child)==[]
def change(d,f):st=P.Store(d);o=st.load();f(o['entries']);st.save(o);W.sync(d);return P.audit(d)
DAY=lambda o,k:next(r for z in o['village#7']['stays'] for r in z['days'] if k(r))
@pytest.mark.parametrize('what,f',[('DAYS',lambda o:DAY(o,lambda r:r['did']=='keep').update(did='rest')),('DAYS',lambda o:DAY(o,lambda r:not r['torn']).update(torn=True)),('WORLD',lambda o:DAY(o,lambda r:r['brings']).update(brings={})),('STATE',lambda o:o['village#7']['w']['word'].__setitem__(0,99)),
    ('LIVED',lambda o:o['village#7']['stays'][1]['days'].pop()),('WORLD',lambda o:o['village#7'].update(seed=8)),('SOUL',lambda o:o.clear()),('SHAPE',lambda o:o['village#7'].pop('w')),('SOUL_OF_THEN',lambda o:o['village#7']['stays'][1].update({'from':99999}))])
def test_what_was_changed_is_seen(child,tmp_path,what,f):
    d=twin(child,tmp_path);assert any('PROMISED_'+what in x for x in change(d,f)) and any('PROMISED' in x for x in W.audit(d)['errors'])
def test_what_no_day_tells_of(child,tmp_path):
    for n,(k,law,w) in enumerate((('chose',10,{'word':1.}),('made_glad',8,None))):
        d=twin(child,tmp_path,f'x{n}');H.process_experience(d,k,.5,.3,'g4:village/helped','',law=law,origin='simulated',weighed=w);W.sync(d);assert P.audit(d)==['PROMISED_SOUL'] and not W.audit(d)['ok']
def test_a_store_that_is_not_its_own(child,tmp_path):
    d=twin(child,tmp_path);p=P.Store(d).p;old=p.read_bytes();cli(d,'g4-village','--seed',7,'--days',5);p.write_bytes(old);assert not cli(d,'whole-audit')['ok'];p.write_text(p.read_text().replace('"did": "keep"','"did": "help"',1))
    with pytest.raises(ValueError):P.Store(d).load()
def test_a_stay_starts_from_now(child,tmp_path):
    d=twin(child,tmp_path);a=P.go(P.draft(d,3),20);b=P.go(P.draft(d,3),20);assert P.keep(d,a)['ok']
    with pytest.raises(ValueError,match='NOT_FROM_NOW'):P.keep(d,b)
    assert P.keep(d,P.draft(d,3))['lived']==0 and W.audit(d)['ok']
def test_a_long_life_keeps_its_last_stays(child,tmp_path,monkeypatch):
    d=twin(child,tmp_path);monkeypatch.setattr(P,'MOST',60);w=P.go(P.draft(d,7),30);P.keep(d,w);e=P.Store(d).load()['entries']['village#7'];assert e['base']['day']==110 and len(e['stays'])==1 and len(e['earlier'])==2 and P.audit(d)==[]
    H.process_experience(d,'made_glad',.5,.3,'g4:village/helped','',law=8,origin='simulated');assert P.audit(d)==['PROMISED_SOUL']
def test_the_command_refuses(child):
    for a in (('--days',0),('--days',5000)):assert not cli(child,'g4-village',*a).get('ok')
    for k in ((1,''),(1,'x'*41)):
        with pytest.raises(ValueError):P.place(*k)
def test_it_is_told_apart_from_lessons(child):
    x=cli(child,'g4-self');assert x['life_story']['its_word']['kept']==P.status(child)['villages']['village#7']['kept'] and not x['life_story']['from_parents'] and any('kept its word' in l for l in x['life_story']['told']) and '#' not in json.dumps(x['why_it_is_so'],ensure_ascii=False)
    assert not {'village','promised'}&set(re.findall('[a-z_]+',json.dumps(choose.for_individual(child)))) and set(feeling.glad_about(feeling.memories(child)))<={'village'}
    ev=load_events(W.event_path(child));assert {LA.group(e) for e in ev}=={('village',''),('vow','')} and '誓い' in LA._reason({'kind':'vow','with':'','times':1},lambda t:t) and '約束の村でくらしたこと' in LA._reason({'kind':'village','with':'','times':3},lambda t:t)

# ------------------------------------------------------------------ at the teacher's screen
def play(tmp_path,how,menu=('6','3','3','0')):
    d=tmp_path/'d';assert cli(d,'init')['ok'];p=Z.Person(menu,how);P_.session(d,p.hear,p.say,tmp_path/'rec','r43');return d,p
def test_ten_days_with_a_person(tmp_path):
    d,p=play(tmp_path,lambda k,n:'2' if k=='asks' else '1',('6','4','6','3','3','0'));e=P.Store(d).load()['entries'];assert list(e)==['village@先生'] and e['village@先生']['w']['day']==10 and P.audit(d)==[] and W.audit(d)['ok'] and any('1 から 3 の番号' in l for l in p.shown)
    assert any(l.startswith('約束の村：守った約束') for l in p.shown) and any(l.startswith('いま大事にしているもの') for l in p.shown) and not re.search(r'[a-z_]{4,}|#\d|play:',''.join(l for l in p.shown if '記録はここ' not in l and '> ' not in l))
    rec=json.loads((tmp_path/'rec'/P_.FILE).read_text(encoding='utf-8').partition(P_.DATA_BELOW+'\n')[2])['sessions'][0];g=[s for s in rec['steps'] if s['kind']=='play'];assert g[0]['game']=='village' and g[0]['days']==10
def test_who_stops_in_the_middle(tmp_path):
    d,p=play(tmp_path,lambda k,n:'0' if n>2 else '3',('6','3','0'));n=P.Store(d).load()['entries']['village@先生']['w']['day'];assert 0<n<10 and sum(l.startswith('── ') for l in p.shown)==n+1 and P.audit(d)==[] and W.audit(d)['ok']
def test_a_person_who_has_had_enough():
    said=[];w=P.Stay('v',P.place(3,'先生')[1],soul(integrity=.05,relationship=.05,survival=.95),H.AT_FIRST);p=Z.Person((),lambda k,n:{'asks':'3','hard':'4'}.get(k,'2'));w.w['stores']=0.0;G.village(w,p.hear,said.append,'先生',30);q=w.w['people'][0]
    assert q['gone']=='broke off' and any('もう会ってくれません' in l for l in said) and p.asked['asks']<30
def test_the_words_for_a_day():
    r={'did':'keep','who':1,'why':['word'],'over':'help','torn':True,'said':{},'brings':{'asks':{'who':2,'due':4,'size':1}},'broke':[[0,2,'told']],'promised':False,'regrets':True,'vowed':['self'],'gone':{'3':'moved'},'too_late':[3,'word']}
    s=stay();s.names[0]='先生';l=G._done(s,r);assert l==['とても、まよいました。','ベニさんとの約束を守りました。約束だからです。','先生との約束は、守れませんでした。わけを話して、あやまりました。','ほかのほうを選べばよかったと、後悔しています。','ダイさんは、遠くへ行ってしまいました。あやまることが、もうできません。','これからは、自分のことも大事にします。そう、決めました。','チカさんに約束を頼まれましたが、守れないかもしれないので、ことわりました。']

# ------------------------------------------------------------------ found while auditing older children
def test_looking_at_a_heart_that_has_felt_nothing_makes_nothing(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];before=sorted(str(p) for p in d.rglob('*'))
    for c in ('whole-audit','heart-audit','heart-status','whole-audit'):assert cli(d,c)['ok'],c
    assert not (d/'v978').exists() and [p for p in sorted(str(p) for p in d.rglob('*')) if p not in before and 'v978' in p]==[]
    H.load(d);assert (d/'v978'/'HEART_STATE.json').exists() and H.audit(d)['ok'] and (d/'v978'/'HEART_EVENT_HEAD.json').exists() and W.audit(d)['ok'] and W.quick_audit(d)['ok']      # as it was left by looking, before r43
    s=json.loads(H.state_path(d).read_text());s['emotion']['valence']=.1;H._write(H.state_path(d),s);assert any(x.startswith('COMPONENT_DRIFT:heart') for x in W.audit(d)['errors']) and not W.quick_audit(d)['ok']
    x=tmp_path/'e';assert cli(x,'init')['ok'];H.process_experience(x,'learning',.4,.3,'t','',law=8,origin='simulated');W.sync(x);shutil.rmtree(x/'v978');assert not W.audit(x)['ok']      # a heart that had felt something and is gone is seen

# ------------------------------------------------------------------ a real LLM as its teacher (never called here)
def test_the_purse():
    p=S.Purse(1.0,(4.,20.));p.model='m';one=p.most('s','u',4000);assert .18<one<.25 and p.may('s','u',4000);p.paid({'ok':True,'model':'m','usage':{'input_tokens':1000,'output_tokens':1000}},'s','u',4000);assert p.spent==pytest.approx(.024)
    p.paid({'ok':True,'model':'m','usage':None},'s','u',4000);assert p.spent==pytest.approx(.024+one);x=p.spent;p.paid({'ok':False,'reason':'CONNECTION'},'s','u',4000);assert p.spent==pytest.approx(x+one);p.paid({'ok':False,'reason':'AUTHENTICATION'},'s','u',4000);p.paid({'ok':False,'reason':'NOT_CONNECTED'},'s','u',4000);p.paid({'ok':False,'reason':'API_STATUS_529'},'s','u',4000);assert p.spent==pytest.approx(x+one) and p.calls==6;p.paid({'ok':False,'reason':'API_STATUS_500'},'s','u',4000);assert p.spent==pytest.approx(x+2*one)
    x=p.spent;p.paid({'ok':True,'model':'claude-opus-4-8','usage':{'input_tokens':0,'output_tokens':1000}},'s','u',4000);assert p.spent==pytest.approx(x+.025+one/S.AGAIN)
    while p.may('s','u',4000):p.spent+=.1
    assert p.spent+one>1.0>=p.spent-1e-9 and p.stopped=='LIMIT'
def test_what_the_teacher_may_say():
    ok=json.dumps({'cannot_be_told':False,'answer':' 14 ','examples':[{'text':'a\n b','answer':'3'}],'also':['1']});assert S.reply(ok,2)=={'answer':'14','examples':[{'text':'a b','answer':'3'}],'also':['1','?']} and S.reply(json.dumps({'cannot_be_told':True,'answer':'','examples':[],'also':[]}),0)['cannot_be_told'] is True
    for bad in ('わかりました','[]','{}',None,json.dumps({'answer':3,'examples':[],'also':[]})):assert S.reply(bad,1) is None
    assert S.question({'text':'q','also':['a','b']})=='問題：q\n\nほかに、答えだけ聞きたい問題：\n（1）a\n（2）b' and 'ありません' in S.question({'text':None,'also':['a']})
def tried(monkeypatch,tmp_path,f,hear,argv=()):
    monkeypatch.setitem(llm.CALL,'claude',f);monkeypatch.setattr(llm,'installed',lambda p:True);monkeypatch.setattr(S.TM,'HOME',tmp_path/'home'/'oshieru');monkeypatch.setattr(S,'RECORD',tmp_path/'rec');monkeypatch.setattr(S,'WAIT',0)
    for k in ('TUKUYO_LLM_RECORD','TUKUYO_LLM_REPLAY','TUKUYO_LLM_RETRIES','TUKUYO_ANTHROPIC_API_KEY'):monkeypatch.setenv(k,'');monkeypatch.delenv(k)
    out=[];h=iter(hear);secret=[];rc=S.main(list(argv),lambda p:next(h),lambda p:secret.append(p) or 'sk-pretended',out.append);return rc,out,secret
def test_nothing_is_asked_without_a_yes_or_below_the_least(monkeypatch,tmp_path):
    never=lambda *a:pytest.fail('asked');assert tried(monkeypatch,tmp_path,never,['2','いいえ'])[0]==0
    for x in ('0.1','abc','50'):rc,out,secret=tried(monkeypatch,tmp_path,never,[x]);assert rc==1 and '上限は' in out[-1] and not secret
    assert tried(monkeypatch,tmp_path,never,[],['--estimate'])[0]==0 and not (tmp_path/'rec').exists()
def test_a_lesson_and_the_same_again(monkeypatch,tmp_path):
    held=[]
    def f(s,system,user,schema,most):
        held.append(os.environ['TUKUYO_ANTHROPIC_API_KEY'])
        if len(held)==2:return {'ok':False,'reason':'CONNECTION'}
        return {'ok':True,'text':'?' if len(held)==1 else json.dumps({'cannot_be_told':False,'answer':'','examples':[],'also':[]}),'model':s['model'],'usage':{'input_tokens':500,'output_tokens':100}}
    rc,out,_=tried(monkeypatch,tmp_path,f,['1','はい'],['--problems','2']);assert rc==0 and set(held)=={'sk-pretended'} and 'TUKUYO_ANTHROPIC_API_KEY' not in os.environ;rec=next((tmp_path/'rec').glob('*.jsonl'));txt=next((tmp_path/'rec').glob('*.txt')).read_text(encoding='utf-8');assert 'sk-pretended' not in txt+rec.read_text(encoding='utf-8')+'\n'.join(out)
    j=json.loads(txt.rstrip().splitlines()[-1]);assert j['calls']==len(held) and j['learned_wrongly']==0 and .1<j['cost_usd']<=1 and len(j['lessons'])==len(held)-1 and any('使えませんでした' in l for l in out) and sum('もう一度聞きます' in l for l in out)==1
    rc,_,_=tried(monkeypatch,tmp_path,lambda *a:pytest.fail('asked again'),[],['--replay',str(rec),'--work',str(tmp_path/'again'),'--problems','2']);k=json.loads(next((tmp_path/'again').glob('*.txt')).read_text(encoding='utf-8').rstrip().splitlines()[-1]);assert rc==0 and k['lessons']==j['lessons'] and k['cost_usd']==j['cost_usd']
def test_the_parts_are_put_in_and_the_same_goes_on(monkeypatch,tmp_path):
    ran=[];monkeypatch.setattr(S.TM,'HOME',tmp_path/'home'/'oshieru');monkeypatch.setattr(S.TM,'_has_it',lambda:False);monkeypatch.setattr(S.subprocess,'run',lambda a,**k:ran.append(a));monkeypatch.setattr(S.subprocess,'call',lambda a:ran.append(a) or 7)
    import venv;monkeypatch.setattr(venv,'create',lambda *a,**k:None);assert S.main(['--problems','3'],None,None,lambda x:None)==7
    assert any('anthropic==' in x for x in ran[0]) and any(x.startswith('cryptography>=') for x in ran[0]) and ran[1][-3].endswith('llm_sensei.py') and ran[1][-2:]==['--problems','3']      # not the screen of a person who teaches
def test_who_cannot_be_reached(monkeypatch,tmp_path):
    n=[0]
    def f(*a):n[0]+=1;return {'ok':False,'reason':'API_STATUS_529'}
    rc,out,_=tried(monkeypatch,tmp_path,f,['2','はい'],['--problems','2']);j=json.loads(next((tmp_path/'rec').glob('*.txt')).read_text(encoding='utf-8').rstrip().splitlines()[-1]);assert rc==0 and n[0]==3 and j['stopped']=='API_STATUS_529' and j['lessons']==[] and j['trust']==.5      # nothing is held against a teacher whom the question never reached
def test_the_starters():
    top=ROOT.parent;ns=[n for n in ('LLM_SENSEI.bat','LLM_SENSEI.command','LLM_SENSEI.sh') if (top/n).is_file()];assert len(ns)==3 if (top/'evidence_gen4').is_dir() else ns      # a download has those of its own systems
    for n in ns:t=(top/n).read_bytes();assert b'llm_sensei.py' in t and (t.count(b'\r\n')==t.count(b'\n') if n.endswith('.bat') else b'\r' not in t and os.stat(top/n).st_mode&0o111)
    t=(top/'OSHIEKATA.txt').read_text(encoding='utf-8-sig');assert 'LLM_SENSEI' in t and '約束の村' in t and '上限' in t
def test_the_measuring_tool():
    assert all('part_'+k in dir(Z) for k in ('village','many','reasons','parting','treated','lessons','life','broken','cuts','screen','sensei')) and (Z.SEED,Z.VILLAGES,Z.DAYS,Z.MANY,Z.DILEMMAS)==('r43 judge',800,200,100,40) and len(Z.TEACHERS)==9
    ds=Z.dilemmas();assert len(ds)==40 and Z.answers(BORN(),ds)==Z.answers(BORN(),ds) and set(Z.answers(BORN(),ds))<={'keep','help','chance','rest'}
