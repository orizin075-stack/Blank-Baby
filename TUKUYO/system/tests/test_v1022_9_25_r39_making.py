"""r39: the child makes the examples, a person only answers (evidence_gen4/OWN_EXAMPLES_R39_2026-12-25.md)"""
import os,re,shutil,sys
from fractions import Fraction as F
from pathlib import Path
import pytest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'),str(Path(__file__).resolve().parent)]
from tukuyo_g4 import api,growth,making as M,numbers as N,taught as T,wish as Q
from test_v1022_9_self_code import cli
from trust_study import formula

posix=pytest.mark.skipif(os.name!='posix',reason='POSIX sandbox')
DISH='さらが4まいあります。1まいにりんごを3こずつのせると、2こあまりました。りんごは何こありますか。'
AGE='お父さんは42才です。兄はお父さんより28才年下で、妹は兄より5才年下です。妹は何才ですか。'
WALK='たろうさんは、おととい15分、きのうは10分さんぽをしました。きょうは、2日ぶんをあわせた時間より5分長くさんぽするつもりです。きょうは何分さんぽしますか。'
KITES='Zoe had 31 kites. Yesterday Zoe tore 9 kites at the park. How many kites can Zoe fly?'
v=lambda t:[F(n.value) for n in N.find(t)]
dish=lambda t:str((lambda x:x[0]*x[2]+x[3])(v(t)))
def reads(ex,t):
    f=T._hearing(T.induce(ex),t);r=T.read_form(f,t);e=api.evaluate(r,'self') if r else None;return e['value'] if e and e['ok'] else None

def test_what_it_changes():
    p=M.Problem(DISH);assert p.free==[0,2,3] and M.Problem(DISH.replace('2こあまり','1こあまり')).free==[0,2,3]      # the 1 of 1まいに stays; 1こあまりました does not
    assert M.Problem('1個80円のあめを3個買いました。代金は何円ですか。').free==[1,2] and M.Problem('He spent $12.46 on 3 bags.').free==[1]
    ws=lambda t:[dict(M.words(M.Problem(t),s,k)) for s in range(M.STYLES-1) for k in (0,1)]
    assert all(set(w)=={'りんご'} and w['りんご'] in M.JA_THINGS[0] for w in ws(DISH)) and M.words(M.Problem(DISH),M.STYLES-1,0)==[]
    assert all('兄はお父' not in w and set(w)=={'妹'} for w in ws(AGE)) and all(set(w)=={'たろう'} for w in ws(WALK))      # '分長く' of 5分長くさんぽ is nobody's name
    assert all(set(w)=={'kites','Zoe'} and w['Zoe'] in M.HE+M.SHE for w in ws(KITES)) and M.words(M.Problem(KITES),0,0)!=M.words(M.Problem(KITES),0,1)
    w=ws('Mrs. Hilt had 12 students. She sent 5 students home. How many students does Mrs. Hilt have left?');assert all(x['Hilt'] in M.SURNAMES and x['students'] in M.PEOPLE and 'Mrs' not in x for x in w)
    x=M.write(M.Problem('Tom has 5 cherries. He ate 1 cherry and 2 cherries. How many cherries are left?'),[F(9),F(1),F(4)],[('cherries','boxes')]);assert x=='Tom has 9 boxes. He ate 1 box and 4 boxes. How many boxes are left?'
def test_amounts_that_tell_the_calculations_apart():
    p=M.Problem(DISH);ways=M.meanings(p,[(p.values,F(14))]);assert len(ways)>1                                      # 4x3+2, and (4+3)x2
    z=M.one_more(p,[(p.values,F(14))],0,0,'a');got=[M.sensible(t,[z[1][i] for i in u]) for u,t in ways];assert None not in got and len(set(got))==len(got) and z==M.one_more(p,[(p.values,F(14))],0,0,'a') and z[1][1]==1
    assert M.sensible(('-',0,1),[F(3),F(5)]) is None and M.sensible(('/',0,1),[F(7),F(2)]) is None and M.sensible(('-',0,('*',1,2)),[F(20),F(3),F(4)])==8
    for k in range(12):assert v(M.one_more(M.Problem('花たばを6つ作りました。1つに花を5本ずつ入れて、2本あまりました。花は何本ありましたか。'),[(v('6つ1 5 2'),F(32))],0,k,'b')[0])[0]<=9      # 9つ, never 11つ
def test_two_answers_are_enough():
    asked=[];z=M.lesson(DISH,'14',lambda t:(asked.append(t),dish(t))[1],lambda t,a:pytest.fail('nothing to look at'));assert z['why'] is None and z['asked']==len(asked)==2 and len(z['examples'])==2
    ex=[{'text':DISH,'answer':'14'},*z['examples']];assert reads(ex,DISH.replace('りんご','かき').replace('3こ','7こ'))=='30' and reads(ex,DISH.replace('2こあまりました','いくつかあまりました')) is None      # another thing, that it has no word of
    by_amounts=[{'text':DISH.replace('4ま',f'{a}ま').replace('3こ',f'{b}こ').replace('2こ',f'{c}こ'),'answer':str(a*b+c)} for a,b,c in ((4,3,2),(6,5,3),(7,4,5))];assert reads(by_amounts,DISH.replace('りんご','かき')) is None
    z=M.lesson(WALK,'30',lambda t:str((lambda x:x[0]+x[1]+x[3])(v(t))),lambda t,a:a);assert z['why'] is None and all('2日ぶん' in e['text'] for e in z['examples'])      # an amount that says nothing stays, once that is known
def test_a_slip_is_asked_about():
    looked=[];wrong=iter(['7']);z=M.lesson(DISH,'14',lambda t:next(wrong,None) or dish(t),lambda t,a:(looked.append((t,a)),dish(t))[1]);assert z['why'] is None and looked[0][1]=='7' and z['looked']==len(looked)==1 and z['examples'][0]['answer']!='7'
    looked=[];z=M.lesson(DISH,'15',dish,lambda t,a:(looked.append(t),dish(t))[1]);assert z['why'] is None and z['answer']=='14' and looked[-1]==DISH      # the first answer was the slip
    z=M.lesson(DISH,'20',dish,lambda t,a:a);assert z['why']=='NO_EXPRESSION_GIVES_THE_ANSWERS'                       # a lie about the problem alone, insisted on: nothing is learned
def test_it_spares_them_the_asking():
    no=lambda t:pytest.fail(t);z=M.lesson(DISH,'9999',no,lambda t,a:a);assert z['why']=='NO_EXPRESSION_GIVES_THE_ANSWERS' and (z['asked'],z['looked'])==(0,1)
    z=M.lesson('A waiter had fourteen customers. After some left he still had three customers. How many customers left?','11',no,no);assert z['why'].startswith('READING_REFUSED') and z['asked']==0      # it would not learn it from any it can make
    assert M.lesson('A bag costs $2.50 and a cap costs $3.25. How much do they cost?','5.75',no,no)['why']=='NO_AMOUNT_TO_CHANGE'
    z=M.lesson(DISH,'14',lambda t:None,no);assert z['why']=='NOT_ANSWERED' and z['asked']==2

@pytest.fixture(scope='module')
def child(tmp_path_factory):
    d=tmp_path_factory.mktemp('making')/'data';assert cli(d,'init','--individual-id','R39')['ok'];cli(d,'g4-solve','--llm','off','--',DISH);return d
def talk(d,types):
    told=[]
    def hear(p):
        t=told[-1]
        if t.startswith('（') and not t.startswith('（は'):return formula(t[3:])
        return types(p,t)
    return Q.talk(d,hear,told.append),told
@posix
def test_a_person_only_answers(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child,d);r,told=talk(d,lambda p,t:'14' if p=='答え > ' else dish(t));assert r['took']['came']=='learned' and len(r['typed'][0]['examples'])==2 and sum('にた問題を作ってみます' in t for t in told)==1
    assert growth.alone(d,DISH.replace('りんご','かき').replace('さらが4','さらが9'))[0]=='29' and all(cli(d,c)['ok'] for c in ('whole-audit','soul-identity-audit','heart-audit'))
@posix
def test_a_slip_at_the_screen(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child,d);n=[0]
    def types(p,t):
        if p=='> ':return 'なおす'
        if t.startswith('では、'):return dish(now[0])
        if p=='答え > ':return '14'
        n[0]+=1;now[0]=t[1:-1];return '5' if n[0]==1 else dish(t)
    now=[''];r,told=talk(d,types);ask=next(t for t in told if '合っていますか' in t);assert '計算が合いません' in ask and '5 と聞きました' in ask and dish(now[0]) not in ask.split('答えは')[1] and r['took']['came']=='learned'      # it does not say what it thinks
@posix
def test_the_screen_is_closed_in_between(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child,d);seen=[]
    def stops(p,t):
        if p==Q.MADE:seen.append(t);raise EOFError
        return '14'
    before=None
    for _ in range(2):
        with pytest.raises(EOFError):talk(d,stops)
        e=next(iter(growth.Unread(d).load()['entries'].values()));assert e['wish']['came']==Q.WAITING and not e.get('grown') and (before is None or before==e);before=e
    assert seen[0]==seen[1] and Q.look(d,['先生'])['waiting'] and cli(d,'whole-audit')['ok']                          # nothing learned, and it goes on with the same
    r,_=talk(d,lambda p,t:'14' if p=='答え > ' else dish(t));assert r['took']['came']=='learned'
@posix
def test_who_would_rather_write(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child,d);ex=[DISH.replace('4ま',f'{a}ま').replace('3こ',f'{b}こ').replace('2こ',f'{c}こ')+f' = {a*b+c}' for a,b,c in ((6,5,3),(7,4,5),(9,8,6))]
    r,told=talk(d,lambda p,t:'14' if p=='答え > ' else '書く' if p==Q.MADE else ex.pop(0) if ex else '');assert r['took']['came']=='learned' and len(r['typed'][0]['examples'])==3 and any('1行に1つ' in t for t in told)
@posix
def test_a_calculation_it_does_not_know(child,tmp_path):
    d=tmp_path/'d';shutil.copytree(child,d);r,told=talk(d,lambda p,t:'31' if p=='答え > ' else 'はい' if p=='> ' else pytest.fail(t));assert r['took']['came']=='no_examples' and '計算が、わたしには見つかりません' in ''.join(told) and '答えはわかりました' in r['said'] and '例がないと' not in r['said'] and Q.once_more(d)==1
def test_the_measuring_tool():
    import making_study as Z
    assert all('part_'+k in dir(Z) for k in ('forms','ja','life','goes_on')) and Z.SEED=='r39 judge' and len(Z.WORDINGS)==28 and len(Z.SCREEN)==18
    w,by,ns=Z.WORDINGS[3];f=Z.by_words(w,by);assert f(Z.fmt(w,ns[0]))==by(*ns[0]) and f(Z.fmt(w,(39,7,3))) is None      # shared out, it comes out whole or not at all
