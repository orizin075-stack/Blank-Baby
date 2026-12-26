"""r33: a person as its teacher (evidence_gen4/PERSON_AS_TEACHER_R33_2026-12-23.md)"""
import json,os,re,shutil,subprocess,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from tukuyo_g4 import api,growth,person as P,self_code as S,taught as H,wish as Q
from tukuyo_common import windows
from test_v1022_9_self_code import cli
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
CANDLE=[('ろうそくの長さは20cmです。1時間に3cmずつみじかくなります。4時間たつと何cmになりますか。','8'),('ろうそくの長さは30cmです。1時間に4cmずつみじかくなります。6時間たつと何cmになりますか。','6'),
        ('ろうそくの長さは25cmです。1時間に2cmずつみじかくなります。9時間たつと何cmになりますか。','7'),('ろうそくの長さは18cmです。1時間に5cmずつみじかくなります。2時間たつと何cmになりますか。','8')]
DISH=[('さらが4まいあります。1まいにりんごを3こずつのせると、2こあまりました。りんごは何こありますか。','14'),('さらが6まいあります。1まいにみかんを5こずつのせると、3こあまりました。みかんは何こありますか。','33'),
      ('さらが7まいあります。1まいにももを4こずつのせると、1こあまりました。ももは何こありますか。','29'),('さらが9まいあります。1まいにいちごを6こずつのせると、5こあまりました。いちごは何こありますか。','59')]

def test_numbers_as_people_write_them():
    for x,v in (('14','14'),('１４','14'),('14こ','14'),('14個です','14'),('１４こです。','14'),('答えは14','14'),('1,400円','1400'),('3分の1','1/3'),('2.5m','5/2'),('-3','-3')):assert Q.written(x)==v,x
    for x in ('','二十','14あまり2','マイナス3','2人で14こ','たぶん'):assert Q.written(x) is None,x
def test_why_it_finds_no_way_of_reading():
    y=lambda *ex:H.why_not([{'text':t,'answer':a} for t,a in ex]);d=DISH
    assert y(*d[:3]) is None and y(*d[:2])=='THREE_EXAMPLES_NEEDED' and y(d[0],d[1],(d[2][0],'28'))=='NO_EXPRESSION_GIVES_THE_ANSWERS' and y(d[0],d[1],d[1])=='THE_SAME_EXAMPLE_TWICE'
    assert y(d[0],d[1],('ももは7さらに4こずつと、あと1こあります。ももは何こありますか。','29')) in Q.WHY_NOT and all(re.search('[ぁ-ん]',v) for v in Q.WHY_NOT.values())
def test_growing_is_said_with_the_rate():
    a=lambda t:api.solve(t,llm='off',data=None)['answer']
    assert a(CANDLE[0][0]) is None and a('20cmのろうそくがあります。1時間に3cmずつみじかくなります。4時間後は何cmですか。') is None       # had been 32: ず[つみ]じかく
    assert a('ちょきん箱を買いました。500円あります。毎日30円ずつ使います。6日後は何円ですか。') is None
    assert a('貯金が500円あります。毎日30円ずつためます。6日後は何円ですか。')=='680' and a('12cmの草が、1週間に3cmずつ4週間のびました。いま何cmですか。')=='24'
def test_a_measure_in_letters():
    f=H.induce([{'text':t,'answer':a} for t,a in CANDLE[:3]]);r=H.read_form(f,CANDLE[3][0]);assert r['answer_unit']=='cm' and api.evaluate(r,'self')['value']=='8'
def test_the_first_problems_are_held():
    assert len(set(P.FIRST))==len(P.FIRST)>=10 and all(api.solve(t,llm='off',data=None)['answer'] is None and Q.a_problem(t) for t in P.FIRST)

@posix
def test_where_a_limit_of_memory_is_refused(monkeypatch):
    good="import re\ndef read(text):\n    return {'schema':'x','n':len(text)}\n";hog="def read(text):\n    a=[]\n    while True:a+=[0]*1000000\n"
    assert S.limits()=='rlimit' and S.run_reader(good,['ab'])==([{'spec':{'schema':'x','n':2}}],None) and S.run_reader(hog,['a'])[1]=='MEMORY_LIMIT'
    monkeypatch.setattr(S,'limits',lambda:'watch');assert S.run_reader(good,['ab'])==([{'spec':{'schema':'x','n':2}}],None) and S.run_reader(hog,['a'])==([],'MEMORY_LIMIT')      # as on macOS
    monkeypatch.setattr(S,'limits',lambda:None);assert S.run_reader(good,['ab'])==([],'RESOURCE_LIMITS_UNAVAILABLE')
@posix
def test_the_windows_part_does_nothing_elsewhere():
    import fcntl,os as o
    before=(sys.modules['fcntl'],o.open,o.O_DIRECTORY);windows.install();assert (sys.modules['fcntl'],o.open,o.O_DIRECTORY)==before and windows.utf8_again(['x']) is None

LESSONS={r[0][0]:r for r in (DISH,CANDLE)}
class Person:
    """answers by the prompt, as a person would; script: what is typed at the menu"""
    def __init__(s,menu,tries=(),also=None):s.menu=iter(menu);s.tries=iter(tries);s.told=[];s.ex=None;s.also=also or (lambda t:LESSONS[t][0][1] if t in LESSONS else '決まらない' if t in P.FIRST else formula(t))
    def say(s,x):s.told.append(x)
    def hear(s,p):
        t=s.told[-1]
        if p=='番号 > ':return next(s.menu)
        if p=='問題 > ':return next(s.tries)
        if p=='> ':return 'はい'
        if p.startswith('つづけて'):return 'いいえ'
        if p==Q.MADE:return '書く'                                 # r39: this one writes the examples
        if p=='例 > ':return next(s.ex,'')
        if t.startswith('（'):return s.also(t[3:])
        q=next(x for x in reversed(s.told) if x.startswith('「'))[1:-1];l=LESSONS.get(q)
        if not l:s.ex=iter(());return '決まらない'
        s.ex=iter(f'{a}＝{b}こ' for a,b in l[1:]);return l[0][1]+'こです。'

@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('person')/'data';assert cli(d,'init','--individual-id','R33')['ok'];return d
@posix
def test_a_session_with_a_person(child,tmp_path,monkeypatch):
    d=tmp_path/'d';shutil.copytree(child,d);monkeypatch.setattr(P,'FIRST',(DISH[0][0],CANDLE[0][0],P.FIRST[-1]))
    new=CANDLE[3][0].replace('18cm','40cm');h=Person(['3','1','1','1','1','1','2','2','3','4','8','0'],[new,'きょうはいい天気ですね']);f=P.session(d,h.hear,h.say,tmp_path/'k','test')
    said='\n'.join(h.told);assert '3問のうち、3問がひとりでは読めませんでした' in said and said.count('ありがとう。この言い方を読めるようになりました。')==2 and '14 と受けとりました。' in said and 'もう聞きません' in said
    assert '30cm だと思います。合っていますか' in said and '問題に見えませんでした' in said and '教わって読めるようになった言い方：2' in said and 'いま、教えてほしい問題はありません。' in said and '0 から 7 の番号' in said
    t=f.read_text(encoding='utf-8');o=json.loads(t.partition('\n'+P.DATA_BELOW+'\n')[2]);one=o['sessions'][0];assert o['schema']==P.SCHEMA and [x['kind'] for x in one['steps']]==['first','teach','teach','teach','teach','teach','try','try','once_more'] and [x.get('review') for x in one['steps'][1:6]]==[False,False,False,True,False] and one['at_the_end']['not_asked_again']==0 and one['at_the_end']['learned']==2
    assert one['steps'][6]['answer']=='30cm' and one['steps'][6]['right'] is True and '先生：'+DISH[1][0]+'＝33こ' in t
    h=Person(['0']);P.session(d,h.hear,h.say,tmp_path/'k','test');o=json.loads(f.read_text(encoding='utf-8').partition('\n'+P.DATA_BELOW+'\n')[2]);assert len(o['sessions'])==2 and f.read_text(encoding='utf-8').count('====')==4
    assert not (d/P.FILE).exists() and cli(d,'whole-audit')['ok'] and cli(d,'soul-identity-audit')['ok']
@posix
def test_nothing_typed_is_lost_and_it_can_be_tried_again(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child,d);P.show(d,[DISH[0][0]]);told=[]
    def person(answers):
        it=iter(answers);return lambda p:formula(told[-1][3:]) if told[-1].startswith('（') else '書く' if p==Q.MADE else next(it)
    r=Q.talk(d,person(['たくさん','14',DISH[1][0],'33',f'{DISH[2][0]} = 28','','']),told.append)      # not a number: asked again; an example without its answer: asked for; a wrong one: it says why
    assert any('数が読みとれませんでした' in x for x in told) and any('どの例にも合う計算が' in x for x in told) and r['took']['came']=='not_learned' and 'どの例にも合う計算が' in r['said'] and r['typed'][0]['examples']==[f'{DISH[1][0]} = 33',f'{DISH[2][0]} = 28']
    assert Q.look(d,['先生'])['wish'] is None and Q.once_more(d)==1 and Q.once_more(d)==0 and Q.look(d,['先生'])['wish']['text']==DISH[0][0]
    r=Q.talk(d,person(['14',f'{DISH[1][0]} = 30','やりなおす',f'{DISH[1][0]} = 33',f'{DISH[2][0]} = 29','']),told.append);assert r['took']['came']=='learned' and growth.alone(d,DISH[3][0])[0]=='59'
@posix
def test_the_starter(tmp_path):
    env={**os.environ,'HOME':str(tmp_path),'PYTHONDONTWRITEBYTECODE':'1'};env.pop('TUKUYO_TEACH_DIR',None)
    top=ROOT.parent;ns=[f for f in ('TEACH_TUKUYO.bat','TEACH_TUKUYO.command','TEACH_TUKUYO.sh') if (top/f).is_file()];assert (top/'OSHIEKATA.txt').is_file() and (len(ns)==3 if (top/'evidence_gen4').is_dir() else ns) and all(os.access(top/f,os.X_OK) for f in ns if f[-4:]!='.bat')      # a download has those of its own systems
    if 'TEACH_TUKUYO.bat' in ns:assert b'\r\n' in (top/'TEACH_TUKUYO.bat').read_bytes() and (top/'TEACH_TUKUYO.bat').read_bytes().isascii()
    p=subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'teach_me.py')],input='3\n0\n',capture_output=True,text=True,env=env,timeout=300)
    assert p.returncode==0 and '子が生まれます' in p.stdout and 'これから聞きたい問題：10' in p.stdout.replace(str(len(P.FIRST)),'10') and (tmp_path/'TUKUYO_KIROKU'/P.FILE).is_file() and (tmp_path/'.tukuyo'/'oshieru'/'state'/'integration_state.json').is_file(),p.stdout[-1500:]+p.stderr[-500:]
    q=subprocess.run([sys.executable,'-B',str(ROOT/'tools'/'teach_me.py')],input='0\n',capture_output=True,text=True,env=env,timeout=300);assert q.returncode==0 and '子が生まれます' not in q.stdout and 'はじめまして' not in q.stdout
def test_the_record_is_kept_outside(child):
    r=cli(child,'g4-teacher','--record',str(child/'x'));assert not r['ok'] and 'OUTSIDE' in r['error']
