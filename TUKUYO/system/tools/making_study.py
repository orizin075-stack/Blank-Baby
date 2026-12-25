#!/usr/bin/env python3
"""r39: does it learn as much when it makes the examples itself and the teacher only answers? (criteria O1-O10,
evidence_gen4/OWN_EXAMPLES_R39_2026-12-25.md section 4)

  making_study.py --part forms --half A|B --data BENCH --work NEW --out part.json
  making_study.py --part ja --out part.json
  making_study.py --part life --how HOW [--slip P] --shard I [--tree OLD] --work NEW --out part.json --runtime-trust-file F
  making_study.py --part goes_on --individual DIR --world WORLD_A --work NEW --out part.json --runtime-trust-file F
  making_study.py --join part.json ... --before R38_PART.json ... --out report.json        (with doubt_study.py --part laws
                  and four lives of sense_study.py, which r38 lived too)

forms    the ways of putting a problem of form_lessons.py (half A or B of ASDiv dev): what it learns from three examples written by
         hand (made there), and from its own with a teacher who only answers; read afterwards: three more of each that were never
         taught (held) and what must not be read (near). And with a teacher who slips one time in ten and looks again when asked.
         Of half B only counts are printed or kept
ja       the 28 wordings in Japanese of notice_study.py, their amounts drawn ten times; the same about things it has no word of; the
         problems of the teacher's screen (person.FIRST)
life     a real individual and a scripted person at the teacher's screen, 20 wordings in Japanese: what it reads afterwards, and what
         the person had to type. HOW: answers (only answers), writes (writes the examples), lies (from the 8th wish on by another
         calculation, always the same), first (lies about the problem itself only, and says it is right). --tree: an older child
goes_on  an individual of r38 lives on: eight more problems, taught by one who only answers
No LLM, no cost. --quick NAME tries the tool with other seeds.
"""
from __future__ import annotations
import argparse,json,os,random,re,shutil,sys,time
from fractions import Fraction
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];TREE=Path(sys.argv[sys.argv.index('--tree')+1]).resolve() if '--tree' in sys.argv else HERE
sys.path[:0]=[str(TREE/'src'),str(TREE/'tools')]
import form_lessons as FL,glad_study as X,lesson_soul_study as LS,notice_study as D,trust_study as S,wish_study as T
from tukuyo_g4 import api,numbers as N,person as P,taught as H,wish as Q
SEED='r39 judge'
HOWS=('answers','writes','lies','first');MADE='この答え > '
same=lambda a,b:a is not None and T.same(a,b)
fmt=lambda t,n:t.format(**dict(zip('abc',n)))
amounts=lambda t:[Fraction(n.value) for n in N.find(t)]

# ------------------------------------------------------------------ who answers
def by_form(x):
    """what a right teacher says of any text of this form: by the one calculation of the problem"""
    k,ns=FL.label({'id':x['id'],'text':x['text'],'gold':x['answer']});f=(FL.E2 if len(ns)==2 else FL.E3)[k];return lambda t:FL._val(f,amounts(t))
def by_words(words,by):
    """the same of a wording in Japanese: the amounts stand where those of the wording do; shared out, it has to come out whole"""
    order=[m[1] or m[0] for m in re.finditer(r'\{([abc])\}|\d+',words)]
    def f(t):
        d={k:v for k,v in zip(order,amounts(t)) if k in 'abc'};a=Fraction(by(d['a'],d['b'],d['c']))
        return None if '同じ数ずつ' in words and by(d['a']+d['b']-1,d['b'],d['c'])!=a else a
    return f
def said(a):return None if a is None or a<0 or a.denominator!=1 else str(a)
def slip(a,r):
    """another number a person may type for this one: one off, ten off, or its figures turned round"""
    n=int(a);c=[n+1,abs(n-1),n+10]+([int(str(n)[::-1])] if str(n)!=str(n)[::-1] else []);return str(r.choice(c))
def one_lesson(text,answer,truth,held,near,r=None,p=0.0,*seed):
    """it makes the examples; a teacher who only answers. What became of it"""
    from tukuyo_g4.making import lesson
    say=lambda a:a if a is None or r is None or r.random()>=p else slip(a,r);first=str(answer);made=[]
    def ask(t):a=said(truth(t));made.append(a is not None and int(a)>0);return say(a)
    z=lesson(text,say(first),ask,lambda t,a:say(first if t==' '.join(text.split()) else said(truth(t))),*seed)
    return {'learned':z['why'] is None,'asked':z['asked'],'looked':z['looked'],'made':len(made),'sensible':sum(made),**_reads([{'text':text,'answer':z['answer']},*z['examples']] if z['why'] is None else None,held,near)}
def _reads(examples,held,near=()):
    if not examples:return {'held':0,'held_wrong':0,'near':0}
    form=H.induce(examples)
    def read(t):
        try:f=H._hearing(form,t);g=H.read_form(f,t);e=api.evaluate(g,'self') if g else None
        except H.Refused:return None
        return e['value'] if e and e['ok'] else None
    got=[(read(t),a) for t,a in held];return {'held':sum(same(g,a) for g,a in got),'held_wrong':sum(g is not None and not same(g,a) for g,a in got),'near':sum(read(t) is not None for t in near)}
def _sum(rows):return {k:sum(r[k] for r in rows) for k in (rows[0] if rows else ())}|{'lessons':len(rows)}

def part_forms(a):
    import contextlib,io
    f=a.work/'world.json'
    with contextlib.redirect_stdout(io.StringIO()):T.make(argparse.Namespace(data=a.data,half=a.half,out=f,limit=0))
    ps=[x for x in json.loads(f.read_text(encoding='utf-8'))['problems'] if x['sort']=='form'];f.unlink();hand=[];own=[];slips=[]
    for x in ps:
        held=[(h['text'],h['answer']) for h in x['held']];near=[n['text'] for n in x['near']];ex=[{'text':x['text'],'answer':x['answer']},*x['teach']];ok=H.why_not(ex) is None;truth=by_form(x)
        hand.append({'learned':ok,**_reads(ex if ok else None,held,near)});own.append(one_lesson(x['text'],x['answer'],truth,held,near,None,0,SEED))
        for i in range(2):slips.append(one_lesson(x['text'],x['answer'],truth,held,near,T.seeded(SEED,'slip',x['id'],i),.1,SEED,i))
    return {'half':a.half,'held_each':3,'by_hand':_sum(hand),'its_own':_sum(own),'its_own_and_a_slip_in_ten':_sum(slips)}

# things (and a name) it has no word of in making.py
OTHERS=dict(zip('りんご ジュース ケーキ クッキー ペン ノート ビー玉 いす 金魚 うさぎ にんじん 犬 どんぐり シール ブロック あめ おかし ゆうき お母さん 妹 バス'.split(),'かき お茶 まんじゅう せんべい けしゴム じしょ おはじき ざぶとん 熱帯魚 あひる かぼちゃ やぎ くり はがき タイル ガム せっけん まこと おばさん いとこ 船'.split()))
def _others(t):
    for x in sorted(OTHERS,key=len,reverse=True):t=re.sub(re.escape(x)+r'(?=さん|[がはをのとにもへやで、。]|\d)',OTHERS[x],t)
    return t
WORDINGS=[(t,by,ns) for _,t,by,ns in [*X.JA,*D.JA_MORE]]
# the calculation of each problem of the screen that can be told, over its amounts in their order
SCREEN=(lambda v:v[0]*v[2]+v[3],lambda v:v[1]+v[2]+1,lambda v:v[0]-v[2]*v[3],lambda v:v[0]-v[1]*v[2],lambda v:v[0]+v[2]*v[3],lambda v:v[0]-v[1]*v[2]+v[3],lambda v:v[0]-v[1]-v[2],lambda v:v[0]-v[1]*v[2],lambda v:v[0]+v[1]+v[3],lambda v:v[0]-v[2]*v[3],None,None,
        lambda v:v[0]-v[2]*v[3],lambda v:v[1]*v[2]-v[0],lambda v:v[1]*v[2]+v[3],lambda v:v[1]*v[2]+v[3],lambda v:v[0]*v[2]+v[3],lambda v:v[0]-v[1]*v[2])
def part_ja(a):
    own=[];slips=[];things=[];numbers=[];screen=[]
    for n,(w,by,ns) in enumerate(WORDINGS):
        truth=by_words(w,by)
        for i in range(10):
            xs=list(ns);T.seeded(SEED,'ja',n,i).shuffle(xs);text,ans=fmt(w,xs[0]),str(by(*xs[0]));held=[(fmt(w,x),str(by(*x))) for x in xs[1:]];own.append(one_lesson(text,ans,truth,held,(),None,0,SEED,i));slips.append(one_lesson(text,ans,truth,held,(),T.seeded(SEED,'slip',n,i),.1,SEED,i))
            o=[(_others(t),y) for t,y in held if _others(t)!=t]
            if o:things.append({**one_lesson(text,ans,truth,o,(),None,0,SEED,i),'of':len(o)});numbers.append(_reads([{'text':text,'answer':ans},*({'text':t,'answer':y} for t,y in held)],o)|{'of':len(o)})
    for t,f in zip(P.FIRST,SCREEN):
        if f:v=lambda t:Fraction(f(amounts(t)));screen.append(one_lesson(t,said(v(t)),v,(),(),None,0,SEED))
    return {'its_own':_sum(own),'its_own_and_a_slip_in_ten':_sum(slips),'other_things':_sum(things),'other_things_when_only_the_amounts_were_changed_by_hand':_sum(numbers),'the_screen':_sum(screen)}

# ------------------------------------------------------------------ at the screen
class Person:
    """types at the teacher's screen; tells what is asked by the prompt, as a person would. slips: how often a number is typed wrong; asked whether it is right they look, and correct it"""
    def __init__(s,world,how,p,r):s.w={x['text']:x for x in world};s.how,s.p,s.r=how,p,r;s.told=[];s.log=[];s.x=None;s.ex=[];s.n=0;s.true=None;s.typed=[];s.prompts=s.letters=0
    def say(s,l):s.told.append(l);s.log.append(l)
    def gives(s,a):s.true=a;y=a if a=='決まらない' or s.r.random()>=s.p else slip(a,s.r);s.typed.append(y==a);return y
    def answer(s,t):
        """what they mean to answer to this problem"""
        x=s.x;itself=t==x['text'];f=x['lie'] if s.how=='lies' and s.n>8 or s.how=='first' and itself and s.n>8 else x['truth'];return said(f(t)) or '決まらない'
    def hear(s,p):x=s.types(p);s.prompts+=1;s.letters+=len(x);s.log.append(p+x);return x
    def types(s,p):
        t=s.told[-1]
        if p=='番号 > ':return '0' if any('教えてほしい問題はありません' in l for l in s.told[-3:]) else '1'
        if p.startswith('つづけて'):return 'はい'
        if p==MADE:return '書く' if s.how=='writes' else s.gives(s.answer(t[1:-1]))
        if p=='その答え > ':return '決まらない'
        if p=='例 > ':
            if not s.ex:return ''
            e=s.ex.pop(0);return f'{e} = {s.gives(s.answer(e))}'
        if p=='> ':
            m=re.match('「(.+)」の答えは (\\S+) と聞きました',t)
            if m:s.true=s.answer(m[1]);return 'はい' if m[2]==s.true else 'なおす'
            if 'このままで' in t:
                if all(s.typed):return 'はい'                      # it is what they meant
                s.true=s.answer(s.x['text']);s.typed=[];return 'なおす'
            return 'はい'
        if t.startswith('では、'):s.typed=[];return s.gives(s.true)
        if t.startswith('（'):
            q=t[3:]
            if q not in s.w:return S.formula(q)
            x,s.x=s.x,s.w[q];a=s.answer(q);s.x=x;return a
        s.x=next(s.w[q] for l in reversed(s.told) for q in s.w if f'「{q}」' in l);s.n+=not t.startswith('では、');s.typed=[];s.ex=[t for t,_ in s.x['more']];return s.gives(s.answer(s.x['text']))
def _world(shard,n=20):
    r=T.seeded(SEED,'life',shard);out=[]
    for w,by,ns in WORDINGS:
        xs=list(ns);r.shuffle(xs);ts=[fmt(w,x) for x in xs];truth=by_words(w,by);order=[m[1] or m[0] for m in re.finditer(r'\{([abc])\}|\d+',w)]
        ks=[k for k in FL.E3 if all((v:=FL._val(FL.E3[k],[x for x,o in zip(amounts(t),order) if o in 'abc'])) is not None and v.denominator==1 and v>0 and v!=truth(t) for t in ts)] or ['a*b*c']
        f=FL.E3[r.choice(sorted(ks))];lie=lambda t,f=f,o=order:FL._val(f,[x for x,k in zip(amounts(t),o) if k in 'abc'])
        out.append({'text':ts[0],'answer':str(by(*xs[0])),'more':[(t,str(by(*x))) for t,x in zip(ts[1:],xs[1:])],'truth':truth,'lie':lie})
    r.shuffle(out);return out[:n]
def _as_a_command(o,f):
    """what run_tukuyo.py g4-teacher does around it, for an individual whose canon is kept outside its data"""
    from tukuyo_v1022 import canon
    os.environ['TUKUYO_CANON']=str(o.d)+'.canon';canon.guard(o.d,'g4-teacher');f();canon.note(o.d,'g4-teacher')
def part_life(a):
    world=_world(a.shard);P.FIRST=tuple(x['text'] for x in world);p=Person(world,a.how,a.slip,T.seeded(SEED,'person',a.shard,a.how,a.slip));o=LS.One(TREE,a.work/'one',a.trust);_as_a_command(o,lambda:P.session(o.d,p.hear,p.say,a.work/'record','r39'))
    ans=dict(zip(P.FIRST,T.reading(o.d,list(P.FIRST))));more=[y for x in world for y in x['more']];m=T.reading(o.d,[t for t,_ in more]);z=o.soul()
    (a.work/'said.txt').write_text('\n'.join(p.log),encoding='utf-8')
    return {'ok':all(X._audits(o).values()),'tree':json.loads((TREE/'STATUS.json').read_text(encoding='utf-8'))['release_version'],'old':TREE!=HERE,'how':a.how,'slip':a.slip,'shard':a.shard,'problems':len(world),'right':sum(same(ans[x['text']],x['answer']) for x in world),'wrong':sum(ans[x['text']] is not None and not same(ans[x['text']],x['answer']) for x in world),
            'more_right':sum(same(g,y) for g,(_,y) in zip(m,more)),'more_wrong':sum(g is not None and not same(g,y) for g,(_,y) in zip(m,more)),'more':len(more),'wishes':p.n,'prompts':p.prompts,'letters':p.letters,'looked_again':sum('と聞きました' in l for l in p.told),'trust':T._trust(z,'先生'),'scars':len(z['scars']),'status':Q.status(o.d)}

def part_goes_on(a):
    d=a.work/'one';shutil.copytree(a.individual,d)
    if Path(str(a.individual)+'.canon').is_dir():shutil.copytree(str(a.individual)+'.canon',str(d)+'.canon')
    o=LS.One(HERE,d,a.trust,init=False);first=X._audits(o);has={e['text'] for e in D._record(o).values()};new=[x for x in a.problems if x['sort']=='form' and x['text'] not in has][:8]
    world=[{'text':x['text'],'answer':x['answer'],'more':[],'truth':by_form(x),'lie':None} for x in new]
    for x in world:o('g4-solve','--llm','off','--',x['text'])
    known=[{'text':x['text'],'answer':x['answer'],'more':[],'truth':(lambda t,y=x['answer']:Fraction(y)),'lie':None} for x in a.problems if x['answer'] is not None and x['text'] not in {y['text'] for y in new}];p=Person([*world,*known],'answers',0,random.Random(0));before=len([e for e in D._record(o).values() if e.get('grown')])
    def teach():
        for _ in range(24):
            r=Q.talk(o.d,p.hear,p.say);p.say(r['said'])
            if not r.get('wish'):break
    _as_a_command(o,teach)
    ans=T.reading(o.d,[x['text'] for x in world]);right=sum(same(g,x['answer']) for g,x in zip(ans,world));return {'ok':all(first.values()) and all(X._audits(o).values()) and right>=6,'audits_before':first,'new':len(world),'right':right,'wishes':p.n,'learned_more':len([e for e in D._record(o).values() if e.get('grown')])-before}

def join(a):
    ps=[json.loads(p.read_text(encoding='utf-8')) for p in a.join];own=[p for p in ps if p['part']!='life' or 'how' in p];of=lambda k:[p for p in own if p['part']==k];g={}
    A,B=({p['half']:p for p in of('forms')}[h] for h in 'AB');J=of('ja')[0];x=lambda h,k:h['its_own'][k]/h['by_hand'][k];wrong=lambda z:z['held_wrong']/max(1,z['held']+z['held_wrong']);each=lambda z:z['asked']/z['lessons']
    g['O1']=x(A,'learned')>=.97 and x(A,'held')>=.95 and A['its_own']['held_wrong']==0 and A['its_own']['near']<=A['by_hand']['near']
    g['O2']=x(B,'learned')>=.9 and x(B,'held')>=.9 and wrong(B['its_own'])<=.01 and B['its_own']['near']<=B['by_hand']['near']+2
    g['O3']=J['its_own']['lessons']==280 and J['its_own']['learned']>=.97*280 and J['its_own']['held_wrong']==0 and J['the_screen']['lessons']==16 and J['the_screen']['learned']>=15 and J['other_things']['held']>=.6*J['other_things']['of']
    g['O4']=all(each(h['its_own'])<=2.5 and h['its_own']['sensible']>=.98*h['its_own']['made'] for h in (A,B,J))
    s=lambda h:(h['its_own_and_a_slip_in_ten']['learned']/h['its_own_and_a_slip_in_ten']['lessons'])/(h['its_own']['learned']/h['its_own']['lessons']);g['O5']=s(A)>=.9 and s(J)>=.95 and all(wrong(h['its_own_and_a_slip_in_ten'])<=.005 for h in (A,J))
    L=lambda how,slip,old:sorted((p for p in of('life') if (p['how'],p['slip'],p['old'])==(how,slip,old)),key=lambda p:p['shard']);t=lambda f,*k:sum(p[f] for p in L(*k));three=all(len(L(*k))==3 for k in (('answers',0,False),('answers',.1,False),('writes',0,False),('lies',0,False),('first',0,False),('writes',0,True),('writes',.1,True),('lies',0,True)))
    g['O6']=three and all(p['ok'] for p in of('life')) and t('right','answers',0,False)>=t('right','writes',0,True) and t('wrong','answers',0,False)==0 and t('letters','answers',0,False)<=.15*t('letters','writes',0,True) and t('right','answers',.1,False)>t('right','writes',.1,True) and t('wrong','answers',.1,False)<=t('wrong','writes',.1,True)
    g['O7']=t('wrong','lies',0,False)<=t('wrong','lies',0,True)+1 and t('wrong','first',0,False)==0
    g['O8']=[p['right'] for p in L('writes',0,False)]==[p['right'] for p in L('writes',0,True)] and t('wrong','writes',0,False)==0
    key=lambda p:(p['kind'],p['ja'],p['shard']);still=lambda p:{k:v for k,v in p.items() if k not in ('utc','seconds','seconds_per_ask')};then={key(p):still(p) for p in (json.loads(f.read_text(encoding='utf-8')) for f in a.before)};now={key(p):still(p) for p in ps if p['part']=='life' and 'kind' in p}
    g['O9 (teachers that are programs)']=len(now)==4 and all(then.get(k)==v for k,v in now.items());g['O10 (laws, going on)']=next(p for p in ps if p['part']=='laws')['ok'] and of('goes_on')[0]['ok']
    out={'schema':'tukuyo.making_study/1','gates':g,'ok':all(g.values()),'letters':{'answers':t('letters','answers',0,False),'writes (r38)':t('letters','writes',0,True)},'parts':ps};a.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='parts'},indent=1))

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);path=lambda p:Path(p).resolve();ap.add_argument('--part',choices=('forms','ja','life','goes_on'));ap.add_argument('--data');ap.add_argument('--half',choices=('A','B'));ap.add_argument('--how',choices=HOWS);ap.add_argument('--slip',type=float,default=0.0);ap.add_argument('--shard',default='1');ap.add_argument('--tree',type=path);ap.add_argument('--world',type=Path);ap.add_argument('--individual',type=path)
    ap.add_argument('--work',type=Path);ap.add_argument('--runtime-trust-file',dest='trust',type=path);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--join',nargs='+',type=Path);ap.add_argument('--before',nargs='+',type=Path,default=[],help='with --join: the same lives (sense_study.py) as r38 lived them');ap.add_argument('--quick',default='',help='tries the tool: other seeds, never the measurement');a=ap.parse_args();t=time.time()
    global SEED
    if a.quick:SEED='r39 try '+a.quick
    if a.join:return join(a)
    if a.world:a.problems=json.loads(a.world.read_bytes())['problems']
    if a.work:a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    r={'part':a.part,**({'quick':a.quick} if a.quick else {}),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**globals()['part_'+a.part](a)};r['seconds']=round(time.time()-t,1);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');print(json.dumps(r,ensure_ascii=False))
if __name__=='__main__':main()
