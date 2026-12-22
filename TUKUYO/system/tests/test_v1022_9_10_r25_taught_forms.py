"""r25: a wording learned from three examples with answers, as a reader the child writes itself (tukuyo_g4/taught.py)"""
import json,os,sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from tukuyo_g4 import api,taught as H,self_code as S,codegen as C
from test_v1022_9_self_code import cli

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
KITES=[('Tom had 9 kites. Yesterday Tom misplaced 4 kites at the park. How many kites can Tom fly?','5'),
       ('Ann had 12 drums. Yesterday Ann gifted 7 drums at the park. How many drums can Ann fly?','5'),
       ('Bob had 20 flags. Yesterday Bob tore 6 flags at the park. How many flags can Bob fly?','14')]
SARA=[('さらが4まいあります。1まいにりんごを3こずつのせると、2こあまりました。りんごは何こありますか。','14'),
      ('さらが6まいあります。1まいにみかんを5こずつのせると、4こあまりました。みかんは何こありますか。','34'),
      ('さらが7まいあります。1まいにもちを2こずつのせると、1こあまりました。もちは何こありますか。','15')]
ex=lambda l:[{'text':t,'answer':a} for t,a in l]
def answer(form,text):
    r=H.read_form(form,text);e=api.evaluate(r,'self') if r else None
    return e['value'] if e and e['ok'] else None

def test_none_of_the_examples_is_read_before():
    for t,_ in KITES+SARA:assert api.solve(t,llm='off')['answer'] is None

@pytest.mark.parametrize('text,want',[
    ('Kim had 15 kites. Yesterday Kim tore 3 kites at the park. How many kites can Kim fly?','12'),
    ('Kim had forty-two kites. Yesterday Kim tore three kites at the park. How many kites can Kim fly?','39'),
    ('Kim had 1,500 kites. Yesterday Kim tore 3 kites at the park. How many kites can Kim fly?','1497'),
    ('Kim had 15 kites. Yesterday Kim found 3 kites at the park. How many kites can Kim fly?',None),            # a word it was not taught there
    ('Kim had 15 kites. Yesterday Kim tore 3 drums at the park. How many kites can Kim fly?',None),            # another thing
    ('Kim had 15 kites. Yesterday Bob tore 3 kites at the park. How many kites can Kim fly?',None),            # another person
    ('Everyone had 15 kites. Yesterday Everyone tore 3 kites at the park. How many kites can Everyone fly?',None),
    ('Kim had some kites. Yesterday Kim tore 3 kites at the park. How many kites can Kim fly?',None),
    ('Kim had 15 dozens. Yesterday Kim tore 3 dozens at the park. How many dozens can Kim fly?',None),
    ('Kim had 3 kites. Yesterday Kim tore 15 kites at the park. How many kites can Kim fly?',None),            # it cannot be
    ('Kim had 15 kites. Yesterday Kim tore 3 kites at the park. Then Kim got 2 kites. How many kites can Kim fly?',None)])
def test_english_wording(text,want):
    f=H.induce(ex(KITES));assert f['expression']=='n0 - n1' and answer(f,text)==want

@pytest.mark.parametrize('text,want',[
    ('さらが9まいあります。1まいにいちごを6こずつのせると、5こあまりました。いちごは何こありますか。','59'),
    ('さらが9まいあります。1まいにいちごを6こずつのせると、5こあまりました。みかんは何こありますか。',None),
    ('さらが9まいあります。1まいにいちごを6こずつのせると、5こたりませんでした。いちごは何こありますか。',None),
    ('さらが何まいかあります。1まいにいちごを6こずつのせると、5こあまりました。いちごは何こありますか。',None)])
def test_japanese_wording(text,want):
    f=H.induce(ex(SARA));assert f['lang']=='ja' and answer(f,text)==want

@pytest.mark.parametrize('lesson,why',[
    ([KITES[0],(KITES[1][0],'6'),KITES[2]],'NO_EXPRESSION_GIVES_THE_ANSWERS'),                                  # a wrong answer among them
    ([KITES[0],('There were 12 birds on a wire. 7 birds flew off. How many birds stayed?','5'),KITES[2]],'NOT_ONE_WORDING'),
    ([('Mia baked 2 trays of 2 buns. How many buns cooled?','4'),('Ann baked 2 trays of 2 rolls. How many rolls cooled?','4'),
      ('Zoe baked 2 trays of 2 pies. How many pies cooled?','4')],'AMBIGUOUS_MEANING'),                        # 2+2 or 2x2
    ([KITES[0],KITES[0],KITES[1]],'THE_SAME_EXAMPLE_TWICE'),
    ([(t,'many') for t,_ in KITES],'ANSWER_NOT_A_NUMBER')])
def test_what_is_not_learned(lesson,why):
    with pytest.raises(H.Refused) as e:H.induce(ex(lesson))
    assert str(e.value)==why

def test_three_examples_are_needed(tmp_path):
    assert H.learn(tmp_path,ex(KITES[:2]))['reason']=='THREE_EXAMPLES_NEEDED'
    assert not (tmp_path/'g4').exists()

def test_the_source_is_safe_and_the_skip_agrees_with_it():
    for l in (KITES,SARA):
        f=json.loads(json.dumps(H.induce(ex(l))));src=H.compile_form(f)                                        # as it comes back from the store
        assert S.static_check(src)==[] and 'def read(text)' in src
        assert all(not H.outside(f,src,t) for t,_ in l) and H.outside(f,src,'Another text with 3 kites.')
        assert not H.outside({**f,'use':[0]},src,'Another text with 3 kites.')                                  # not the form of this source: not trusted
        assert not H.outside({'parts':[]},src,'x')

def test_text_in_an_example_is_never_code():
    l=[(t.replace('at the park',"at '''+open(1)+''' {x} \\\\ (?P<h9>.*) park"),a) for t,a in KITES]
    f=H.induce(ex(l));src=H.compile_form(f);assert S.static_check(src)==[]
    assert answer(f,l[0][0])=='5' and answer(f,KITES[0][0]) is None

@posix
def test_an_individual_studies_and_takes_it_back(tmp_path):
    d=tmp_path/'data';assert cli(d,'init','--individual-id','TAUGHT-FORMS')['ok']
    p=tmp_path/'lessons.json';p.write_text(json.dumps({'lessons':[{'examples':ex(KITES)},{'examples':ex(SARA)},{'examples':ex(KITES[:2])}]},ensure_ascii=False),encoding='utf-8')
    r=cli(d,'self-code-study',str(p));assert r['ok'] and r['decisions']=={'adopted':2,'skipped':1}
    assert all(x['measure']['tests_new_wrong']==0 and x['altered_refused']>=6 for x in r['results'][:2])
    new='Kim had 15 kites. Yesterday Kim tore 3 kites at the park. How many kites can Kim fly?'
    nja='さらが9まいあります。1まいにいちごを6こずつのせると、5こあまりました。いちごは何こありますか。'
    x=cli(d,'g4-solve','--llm','off','--',new);assert (x['answer'],x['route'])==('12','self')
    assert cli(d,'g4-solve','--llm','off','--',nja)['answer']=='59'
    assert cli(d,'g4-solve','--llm','off','--',new.replace('3 kites','3 drums'))['answer'] is None
    again=cli(d,'self-code-study',str(p));assert again['decisions']=={'skipped':3} and again['results'][0]['reason']=='ALREADY_READS_IT'
    # it notices on its own that it reads now what it could not, and its soul keeps that
    before=sum(1 for _ in open(d/'v977'/'SOUL_EVENTS.jsonl',encoding='utf-8'))
    look=cli(d,'g4-reflect','--act');assert look['open']['can_read_now']>=1
    ev=[json.loads(l) for l in open(d/'v977'/'SOUL_EVENTS.jsonl',encoding='utf-8')][before:]
    assert ev and all((e['kind'],e['theme'])==('discovery','g4:grew') for e in ev)
    for a in ('whole-audit','soul-identity-audit','identity-canon-audit'):assert cli(d,a)['ok'],a
    name=[x for x in cli(d,'self-code-status')['active']][0]['name'];assert name.startswith('taught-')
    assert cli(d,'self-code-take-back','--name',name)['ok']
    assert cli(d,'g4-solve','--llm','off','--',new)['answer'] is None and cli(d,'whole-audit')['ok']

@posix
def test_lessons_do_not_use_up_the_room_for_its_own_programs(tmp_path):
    st=S.Store(tmp_path);o=st.load();f=H.induce(ex(KITES));src=H.compile_form(f)
    o['entries']['active']=[{'name':'taught-%d'%i,'source':src,'sha256':S.source_sha(src),'form':f} for i in range(C.MAX_ACTIVE+2)];st.save(o)
    assert C.grow(tmp_path)['reason']=='NO_NEW_SUPPORTED_GAP'

def test_the_lesson_maker_is_fixed():
    import form_lessons as F
    it={'id':'x-1','text':'Tom packed 24 shirts. If Tom wore 6 of the shirts, how many shirts were still clean?','gold':'18'}
    a=F.variants(it);assert a==F.variants(it) and a[0]=='a-b' and len(a[1])==9 and len({t for t,_,_ in a[1]})==9
    import random
    kinds=[k for k,_ in F.near(random.Random(1),a[1][6][0],a[1][6][2])];assert kinds[:2]==['some','one more event']
    # what is asked is changed only after 'how many': the story keeps its thing
    t,n=a[1][6][0],dict(F.near(random.Random(1),a[1][6][0],a[1][6][2])).get('another thing asked')
    assert n and n.split('how many')[0]==t.split('how many')[0] and n!=t
