"""r44: a story of its own life, and imagining itself before it promises (evidence_gen4/STORY_R44_2026-12-26.md)"""
import copy,json,re,shutil,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import minding as M,own,playing as G,promises as P,telling as T
from tukuyo_v977 import whole_state as W
from tukuyo_v978 import heart_loop as H
from tukuyo_common.journal import load_events
import story_study as Z
from test_v1022_9_self_code import cli
from test_v1022_9_29_r43_promises import Days,ask,stay,soul,BORN

def live(seed=7,days=120):x=P.go(stay(seed),days);return x,Z.journal(x),Z.record(x,'village#0')
# ------------------------------------------------------------------ imagining the day
def test_it_imagines_only_from_enough_days():
    s=stay(folk=Days({0:ask(1,2,1),12:ask(1,2,13)}));P.go(s,13);assert 'imagined' not in s.steps[0] and s.steps[12]['imagined']=={'of':12,'keeps':12,'worth':s.steps[12]['imagined']['worth'],'instead':{}} and s.steps[12]['promised']
    assert 'imagined' not in json.dumps(P.go(stay(7,remembers=None),60).steps) and len(P.go(stay(7),150).remembers)==P.REMEMBERS
def test_what_it_sees_of_itself():
    bad=[{'trouble':{'who':2,'size':3}}]*10+[{}]*10;q={'who':1,'size':1,'due':1};s=stay(soul=soul(integrity=.3,relationship=.9),remembers=bad,folk=Days({}));s.t=0;im,_=s.imagine(q);assert (im['of'],im['keeps'],im['instead'])==(20,10,{'help':10})
    t=stay(soul=soul(integrity=.98,relationship=.3),remembers=bad,folk=Days({}));t.t=0;assert t.imagine(q)[0]['keeps']==20 and t.w['due']==[] and t.t==0      # another child sees something else, and imagining changes nothing
def test_it_says_why_it_declines():
    f=G._declined;assert f({})==f({'imagined':{'of':9,'keeps':9,'instead':{}}})=='守れないかもしれないので' and '前' not in f({}) and f({'they_owe':True}).startswith('まえに') and f({'imagined':{'of':9,'keeps':1,'instead':{'help':8},'already':True}})=='その日は、もう、ほかの約束があるので'
    assert f({'imagined':{'of':20,'keeps':8,'instead':{'help':9,'chance':3}}})=='おぼえている20日をもとに、その日の自分を思いうかべると、12日は、困っている人のところへ行きそうなので'
# ------------------------------------------------------------------ the story
def test_what_each_experience_changed_adds_up():
    _,ev,_=live();ps,born,now,s=T.replay(ev,'MODEL');d=T.add(ps)
    for k in M.VALUE:assert born[k]+d[k]==pytest.approx(now[k],abs=1e-3) and born[k]==0
def test_it_tells_what_changed_it_most_in_the_order_it_was_lived():
    x,ev,vs=live();s=T.story(ev,'MODEL',vs);t=s['told'];assert 0<len(t)<=T.MOST and [q['seqs'] for q in t]==sorted(q['seqs'] for q in t) and T.story(ev,'MODEL',vs)==s;eps=T.episodes(ev,vs);assert [n for e in eps for n in e['seqs']]==[e['seq'] for e in ev] and all(len({q.get('day') for q in [e]})==1 for e in eps)
    ps={e['seq']:p for e,p in zip(ev,T.replay(ev,'MODEL')[0])};size=lambda q:T.size(T.add(ps[n] for n in q));least=min(size(q['seqs']) for q in t);assert all(size(e['seqs'])<=least+1e-9 for e in eps if e['seqs'] not in [q['seqs'] for q in t])
def test_every_sentence_is_so_and_a_false_one_is_seen():
    x,ev,vs=live();ls=T._say(T.story(ev,'MODEL',vs),ev,{},{},vs);c=Z.checked(ls,x,ev,'village#0');assert len(c)>=8 and all(k for _,k in c)
    false=[re.sub(r'(\d+)日目',lambda m:f'{int(m[1])+1}日目',l) for l in ls];assert not all(k for _,k in Z.checked(false,x,ev,'village#0'));assert not re.search(r'#\d|play:|None|[a-z_]{4,}',''.join(ls))
def test_what_was_given_and_what_it_became():
    say=lambda ev:'\n'.join(T._say(T.story(ev,'MODEL'),ev,{},{},{}));assert 'もらったものです' in say([]) or 'まだ、話せるようなことは' in say([])
    _,ev,_=live();t=say(ev);assert '生まれたときに、もらったものです。どれをどれだけ大事にするかは、くらすうちに、変わりました' in t
def test_chapters_begin_with_somebody_new():
    e=lambda n,r,t='g4:asked@known',k='parent_help':{'seq':n,'kind':k,'valence':.4,'importance':.2,'theme':t,'relation':r,'law':8}
    ev=[e(1,'teacher:sensei'),e(2,'teacher:sensei'),e(3,'teacher:mari'),e(4,'teacher:sensei'),e(5,'play:mari','g4:explored@fog'),e(6,'teacher:mari')];cs=T.chapters(T.episodes(ev));assert [(c['what'],c['of'],len(c['eps'])) for c in cs]==[('lessons',['teacher:sensei'],2),('lessons',['teacher:mari','teacher:sensei'],2),('walk',['fog'],1),('lessons',['teacher:mari'],1)]
    ls=T._say(T.story(ev,'x'),ev,{},{},{});assert '【senseiさんに教わった日々】' in ls and '【mariさんが来てからの日々】' in ls
def test_what_if():
    _,ev,vs=live();told=T.story(ev,'MODEL',vs)['told'];n=0
    for p in (1,2,3):
        for t in (1,2,3):
            e,d=T.options(p,t,1,12.0);w=T.what_if(ev,'MODEL',told,e,d);assert w['at_birth']==T.would(BORN(),e,d)[0] and w['does'] in T.DOES
            for i,q in enumerate(told):other=T.would(W.refold('MODEL',ev,set(),set(q['seqs'])),e,d)[0];assert (other!=w['does'])==(i in w['without']);n+=1
    assert n and e['w']['due']
# ------------------------------------------------------------------ kept in the individual
@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('r44')/'d';assert cli(d,'init')['ok'];assert cli(d,'g4-village','--seed',7,'--days',60)['ok'];assert cli(d,'g4-story','--tell','先生')['ok'];assert cli(d,'g4-village','--seed',7,'--days',30)['ok'];assert cli(d,'g4-story','--tell','まり')['times']==2;return d
def twin(child,tmp_path,name='t'):d=tmp_path/name;shutil.copytree(child,d);return d
def test_telling_moves_nothing_and_the_audits_hold(child,tmp_path):
    d=twin(child,tmp_path);b=W.load_soul(d),H.load(d);T.tell(d,'x');assert (W.load_soul(d),H.load(d))==b
    for c in ('whole-audit','heart-audit','g4-promises','g4-story'):assert cli(child,c)['ok'],c
    assert 'g4_story' in W._component_hashes(child) and own.not_its_own(child)==[] and T.audit(child)==[] and [t['to'] for t in T.Store(child).load()['entries']['mine']['tellings']]==['先生','まり']
    with pytest.raises(ValueError):T.tell(d,'x'*41)
def test_the_days_it_remembers_are_on_record(child):
    e=P.Store(child).load()['entries']['village#7'];a,b=e['stays'];assert a['remembers']==[] and b['remembers']==P._brought(a) and P.remembered({'village#7':e})[-1]==P._brought(b)[-1] and json.loads(json.dumps(P.go(stay(7,knows=__import__('tukuyo_g4.causes',fromlist=['Knows']).Knows()),90).steps))==a['days']+b['days']
@pytest.mark.parametrize('what,f',[('TOLD',lambda o:o['tellings'][1]['told'].pop(0)),('TOLD',lambda o:o['tellings'][0]['now'].update(word=(o['tellings'][0]['now']['word']+1)%5)),('TOLD',lambda o:o['tellings'][1]['told'][0].update(seqs=[1])),('TELLINGS',lambda o:o['tellings'].pop(0)),('TELLINGS',lambda o:o['tellings'][1].update(at=9999)),('SHAPE',lambda o:o.pop('tellings'))])
def test_what_was_changed_is_seen(child,tmp_path,what,f):
    d=twin(child,tmp_path);st=T.Store(d);o=st.load();f(o['entries']['mine']);st.save(o);W.sync(d);assert any('STORY_'+what in x for x in T.audit(d)) and any('STORY' in x for x in W.audit(d)['errors'])
def test_remembered_days_that_were_not(child,tmp_path):
    d=twin(child,tmp_path);st=P.Store(d);o=st.load();o['entries']['village#7']['stays'][1]['remembers'][-1]={'chance':3,'trouble':{'who':1,'size':3}};st.save(o);W.sync(d);assert any('PROMISED_REMEMBERS' in x for x in P.audit(d))
def test_older_stays_gone_from_the_record(child,tmp_path,monkeypatch):
    d=twin(child,tmp_path);monkeypatch.setattr(P,'MOST',40);P.keep(d,P.go(P.draft(d,7),35));assert P.Store(d).load()['entries']['village#7']['earlier'] and P.audit(d)==[] and T.audit(d)==[] and any('ある日のことです' in l or '日目。' in l for l in T.look(d)[1])
    st=T.Store(d);o=st.load();m=o['entries']['mine']['tellings'][0]['told'][0]['made'];k=next(iter(m));m[k]=-m[k];st.save(o);assert T.audit(d)!=[]
def test_a_stay_of_r43_is_lived_again_as_it_was(tmp_path):
    d=tmp_path/'d';assert cli(d,'init')['ok'];x=P.draft(d,7);x.remembers=None;P.go(x,40);P.keep(d,x);st=P.Store(d);o=st.load();o['entries']['village#7']['stays'][0].pop('remembers');st.save(o);W.sync(d);assert P.audit(d)==[] and W.audit(d)['ok'];assert cli(d,'g4-village','--seed',7,'--days',20)['ok'];z=P.Store(d).load()['entries']['village#7']['stays'][1];assert len(z['remembers'])==40 and P.audit(d)==[]
def test_commands(child):
    r=cli(child,'g4-story');assert r['ok'] and r['told_before_at']==r['story']['at'] and r['lines'][0].startswith('わたしの話');w=cli(child,'g4-what-if','--promise',1,'--trouble',3);assert w['ok'] and w['does'] in T.DOES and w['lines'];assert not cli(child,'g4-story','--tell','x'*50).get('ok')
# ------------------------------------------------------------------ at the screen
def test_what_changed_since_is_said_and_asked(child,tmp_path):
    d=twin(child,tmp_path);it=iter(['1','x','8','1','0','0','1','8','2','3','0','2','']);said=[];q=T.talk(d,lambda p:next(it),said.append,'先生');assert q[0]=={'about':1} and q[1]['what_if']==[2,3,0,20.0] and any('えらぶものがありません' in l for l in said) and any(l.startswith('もし、これが無') for l in said) and any('生まれたときのわたし' in l for l in said) and T.audit(d)==[]
def test_who_never_writes_a_number_comes_back(child,tmp_path):
    n=[0]
    def hear(p):n[0]+=1;return 'さあ'
    assert T.talk(twin(child,tmp_path),hear,lambda l:None,'x')==[] and n[0]==5
def test_the_menu(tmp_path):
    from tukuyo_g4 import person as Q
    d=tmp_path/'d';assert cli(d,'init')['ok'];p=Z.Person(['7','8','0'],lambda k,n:'1',['0']);Q.session(d,p.hear,p.say,tmp_path/'rec','r44');assert '7 わたしの話を聞く' in Q.MENU and any('0 から 7 の番号' in l for l in p.shown) and any('まだ、話せるようなことは' in l for l in p.shown) and W.audit(d)['ok']
def test_the_measuring_tool():
    assert all('part_'+k in dir(Z) for k in ('imagines','made','elsewhere','lessons','life','meaning','broken','cuts','before','screen','reported')) and (Z.SEED,Z.VILLAGES)==('r44 judge',400);q=Z.heard(['　約束は、生まれたときより、ずっと大事になりました。','x']);assert M.counts(q,'word')==pytest.approx(2.2) and M.counts(q,'people')==1
def test_an_answer_that_proves_nothing(tmp_path):
    import looking_study as K
    from tukuyo_g4 import api,life
    from tukuyo_g4.self_code import propose,tells_apart
    for t,g,k in (('45 and 0','45',False),('45 and 38','83',True),('2 and 2','4',False),('3 and 4','7',True),('9 and 1','9',False),('10 and 5','5',False),('3, 4 and 5','12',True),('3, 0 and 5','8',False),('４５冊と０冊','45冊',False),('1,200 and 300','1500',True)):assert tells_apart(t,g) is k,t
    q=lambda n:f'A library has 45 picture books and {n} storybooks. How many books are there altogether?';el={'text':'Tom has 3 apples and 4 apples. How many apples does he have altogether?','gold':'7'}
    for w,both in (('first + second','adopted'),('first - second','refused')):
        for n,golds in ((0,[(0,'45')]),(38,[(0,'45'),(38,'83')])):
            d=tmp_path/f'{w[6]}{n}'
            for k,_ in golds:life.record(d,api.solve(q(k),llm='off',data=d),q(k))
            r=propose(d,K._reader(w),'x',tests=[el,*({'text':q(k),'gold':g} for k,g in golds)]);assert r['decision']==('refused' if n==0 else both),(w,n,r['reasons'])
            if n==0:assert r['reasons']==['ANOTHER_WAY_GIVES_THE_SAME:1']
def test_the_manual():
    t=(ROOT.parent/'OSHIEKATA.txt').read_text(encoding='utf-8-sig');assert '7 を選ぶと' in t and 'もしもの話' in t
