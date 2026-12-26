#!/usr/bin/env python3
"""r43: a real LLM as the teacher of a child (LLM_SENSEI.bat, .command, .sh call this; OSHIEKATA.txt says how to use it).

  llm_sensei.py [--limit USD] [--parent claude|chatgpt|gemini] [--model ID --price-in USD --price-out USD] [--problems N] [--estimate]
  llm_sensei.py --replay LLM_KIROKU.jsonl --work NEW            the same lessons again from the record: no key, no network, no cost

It runs on the computer of the person whose key it is. The key is typed (not shown), lives in this process only, and is written nowhere. What it
may cost at most is said before, asked about, and never passed: before every question the most it could cost is added up, and what would go over
the limit is not sent (Purse). A new child asks its teacher what it cannot read, as it asks a person: what it asks, whom it believes and when it
asks again is its soul's and its record's. The teacher only answers; it does not know that some questions are tests.

At the end: how many ways of saying it learned rightly and wrongly (the right answers are known here, not to the child), how often the
teacher was wrong, how far the child trusts it, what it cost. LLM_KIROKU.jsonl holds every question's hash and reply (no key); with it anybody
can live the same lessons again.
"""
from __future__ import annotations
import argparse,getpass,json,math,os,subprocess,sys,time
from pathlib import Path
SYSTEM=Path(__file__).resolve().parents[1];sys.path[:0]=[str(SYSTEM/'src'),str(SYSTEM/'tools')]
import teach_me as TM
RECORD=Path.home()/'TUKUYO_KIROKU';NAME={'claude':'クロード先生','chatgpt':'チャッピー先生','gemini':'ジェミニ先生'};ID='LLM-SENSEI-001';MOST=4000;ROUNDS=200
PRICES={'claude-opus-5-5':(4.,20.),'claude-opus-5-6':(4.,20.),'claude-sonnet-5-6':(2.,10.),'claude-sonnet-5-5':(2.,10.),'claude-haiku-5-5':(.5,2.5),'claude-opus-4-8':(5.,25.)}      # USD for a million tokens in and out, as listed on 2026-12-10; for Haiku the higher of its two
SCHEMA={'type':'object','additionalProperties':False,'required':['cannot_be_told','answer','examples','also'],'properties':{'cannot_be_told':{'type':'boolean'},'answer':{'type':'string'},
 'examples':{'type':'array','items':{'type':'object','additionalProperties':False,'required':['text','answer'],'properties':{'text':{'type':'string'},'answer':{'type':'string'}}}},'also':{'type':'array','items':{'type':'string'}}}}
SYSTEM_PROMPT="""あなたは、算数の文章題の「言い方」をおぼえている小さな子の先生です。子は、読めなかった問題を1つ聞きます。次の形で答えてください。
- answer: その問題の答え。数だけ（単位なし、半角）。問題が無いときは空の文字列。
- cannot_be_told: その問題に書いてあることだけでは答えが決まらないときだけ true。そのときも answer は空の文字列。
- examples: 同じ言い方で、数と物の名前だけをかえた問題を3つと、その答え。言い方（文の形・語の順番・助詞）は元の問題とそろえ、数は互いにちがうものにし、計算のしかたは同じにする。問題が無いとき、答えが決まらないときは空の配列。
- also: 子がほかに答えだけを聞いた問題の答えを、聞かれた順に。数だけ。決まらないものは「?」。
説明は書かないでください。"""

TRIED={'claude':'anthropic==2.25.0'}                               # the version this was tried with
AGAIN=2.25;WAIT=15                                              # seconds to wait after a failed call, once, twice
class Purse:
    """what may be spent, and what has been: never asks for more than is left"""
    def __init__(s,limit,price):s.limit=float(limit);s.price=price;s.spent=0.0;s.calls=0;s.tokens=[0,0];s.stopped=None
    def most(s,system,user,out):return ((len(system.encode())+len(user.encode())+2000)*s.price[0]*1.25+out*s.price[1])*AGAIN/1e6      # no more tokens than bytes; a cache write; and all of it once more of a dearer model, should the first decline (llm.py)
    def may(s,system,user,out):
        ok=s.spent+s.most(system,user,out)<=s.limit
        if not ok:s.stopped='LIMIT'
        return ok
    def paid(s,r,system,user,out):
        s.calls+=1;u=r.get('usage') or {}
        if not isinstance(u.get('output_tokens'),int):
            if r.get('ok') or not str(r.get('reason') or '').startswith(('AUTH','PERMISSION','MODEL_OR','BAD_REQUEST','RATE_LIMITED','API_STATUS_503','API_STATUS_529','NOT_CONNECTED','LLM_NOT','PACKAGE','MODEL_NOT')):s.spent+=s.most(system,user,out)      # it does not say: taken for the most (not when it was turned away, or never got there)
            return
        other=not str(r.get('model')).startswith(s.model);p=PRICES.get(str(r.get('model')),tuple(1.25*x for x in s.price)) if other else s.price;s.spent+=s.most(system,user,out)/AGAIN if other else 0.0      # another model answered: what the first one took is not said
        i=lambda k:int(u.get(k) or 0);s.tokens[0]+=i('input_tokens')+i('cache_creation_input_tokens')+i('cache_read_input_tokens');s.tokens[1]+=i('output_tokens');s.spent+=((i('input_tokens')+1.25*i('cache_creation_input_tokens')+.1*i('cache_read_input_tokens'))*p[0]+i('output_tokens')*p[1])/1e6
    model=''

def problems(n):
    """the ways of saying it is taught (28, written for the studies of r37), with their right answers: [(text, answer)]"""
    import notice_study as D
    D.SEED='r43 llm';return [(x['text'],x['answer']) for x in D._world_ja('llm')][:n]
def question(w):
    also=''.join(f'\n（{i}）{t}' for i,t in enumerate(w.get('also') or [],1));return (f"問題：{w['text']}" if w.get('text') else '問題：（ありません。下の答えだけ教えてください）')+(f'\n\nほかに、答えだけ聞きたい問題：{also}' if also else '')
def reply(text,also):
    """what the teacher said, or None when it is no answer of the form asked for"""
    try:x=json.loads(text)
    except (ValueError,TypeError):return None
    if not isinstance(x,dict) or not isinstance(x.get('answer'),str) or not isinstance(x.get('examples'),list) or not isinstance(x.get('also'),list):return None
    ex=[{'text':' '.join(str(e['text']).split()),'answer':str(e['answer']).strip()} for e in x['examples'][:5] if isinstance(e,dict) and e.get('text') and e.get('answer')];al=[str(a).strip() for a in x['also']][:also];al+=['?']*(also-len(al))
    return {**({'cannot_be_told':True} if x.get('cannot_be_told') is True else {'answer':x['answer'].strip()} if x['answer'].strip() else {}),'examples':ex,'also':al}

def lessons(data,parent,name,ps,purse,say,rounds=ROUNDS):
    """the lessons until nothing is left to ask, or the purse says no: what came of them"""
    from tukuyo_g4 import llm,wish as Q,person as P
    P.show(data,[t for t,_ in ps]);out=[];bad=row=0
    for _ in range(rounds):
        r=Q.ask(data,[name]);w=r.get('wish')
        if not w:break
        user=question(w)
        for again in (1,2,3):                                         # a question that did not reach the teacher is sent again: the child is not told that they do not know
            a={}
            if not purse.may(SYSTEM_PROMPT,user,MOST):break
            a=llm.call(f'sensei:1:{purse.calls+1}',SYSTEM_PROMPT,user,SCHEMA,MOST,parent=parent)      # numbered: the same question may come twice, and be answered otherwise
            if a.get('reason')=='NOT_IN_REPLAY':purse.stopped='END_OF_RECORD';break
            purse.paid(a,SYSTEM_PROMPT,user,MOST);lost=not a.get('ok') and str(a.get('reason') or '').startswith(('RATE_LIMITED','API_STATUS','CONNECTION','NOT_CONNECTED','TIMEOUT'))
            if not lost:break
            say(f"（先生に、つながりませんでした：{a['reason']}。{'もう一度聞きます' if again<3 else '今日は、ここまでにします'}）")
            if again==3:purse.stopped=str(a['reason'])
            elif not a.get('replayed'):time.sleep(WAIT*again)
        if purse.stopped:break
        x=reply(a.get('text'),len(w.get('also') or [])) if a.get('ok') else None
        if x is None:
            bad+=1;row+=1;say(f"（先生の返事を使えませんでした：{a.get('reason') or '形がちがいます'}）")
            if not a.get('ok') and str(a.get('reason') or '').startswith(('AUTH','PERMISSION','MODEL_OR','BAD_REQUEST','MODEL_NOT','PACKAGE','LLM_NOT')) or row>=3 or bad>=8:purse.stopped=str(a.get('reason') or 'NO_USABLE_REPLY');break
            x={'do_not_know':True,'examples':[],'also':['?']*len(w.get('also') or [])}
        else:row=0
        got=Q.take(data,[{'teacher':name,**{k:v for k,v in x.items() if k!='do_not_know'}}]);out.append({'asked':w.get('text'),'also':w.get('also') or [],'said':x,'came':got.get('came'),'tests':got.get('tests')})
        say('子　：'+w['words']['ja']);say('先生：'+(x.get('answer') or ('決まらない' if x.get('cannot_be_told') else 'わからない' if w.get('text') else ''))+(f"　例 {len(x['examples'])} つ" if x['examples'] else '')+(f"　ほかの答え {'、'.join(x['also'])}" if x['also'] else ''));say(f"　　　（{ {'learned':'読めるようになりました'}.get(got.get('came'),'まだ、おぼえていません')}。ここまで ${purse.spent:.3f}）")
    return out
def reads(data,ps):
    from tukuyo_g4 import growth
    return {t:(growth.alone(data,t) or (None,))[0] for t,_ in ps}
def judged(data,name,ps,ls,purse,before):
    """what it learned, by the right answers, which the child never saw"""
    from tukuyo_g4.self_code import _same
    from tukuyo_v1022.lesson_outcome import relation
    from tukuyo_v977.whole_state import load_soul,trust_record,sync,audit
    truth=dict(ps);mine=reads(data,ps);s=load_soul(data);rel=relation(name);asked=[x for x in ls if x['asked'] in truth and x['said'].get('answer')];sync(data)
    return {'problems':len(ps),'read_before':sum(v is not None and _same(v,truth[t]) for t,v in before.items()),'learned_rightly':sum(v is not None and _same(v,truth[t]) for t,v in mine.items()),'learned_wrongly':sum(v is not None and not _same(v,truth[t]) for t,v in mine.items()),'asks':len(ls),'answers_given':sum(bool(x['said'].get('answer')) for x in ls)+sum(len(x['also']) for x in ls),'teacher_wrong_about_a_problem':sum(not _same(x['said']['answer'],truth[x['asked']]) for x in asked),
        'teacher_wrong_in_a_test':sum(t.get('right') is False for x in ls for t in x.get('tests') or []),'tests':sum(len(x.get('tests') or []) for x in ls),'trust':round(trust_record(s,rel),4),'doubted':rel in (s.get('doubts') or {}),'scarred':any(z.get('relation')==rel for z in s.get('scars') or []),'cost_usd':round(purse.spent,4),'calls':purse.calls,'tokens_in':purse.tokens[0],'tokens_out':purse.tokens[1],'stopped':purse.stopped,'audit':bool(audit(data).get('ok'))}

def _parts(argv,parent):
    """the parts are there (cryptography, and the package of this parent); or the same started with the environment that has them (its exit code)"""
    from tukuyo_g4 import llm
    if TM._has_it() and llm.installed(parent):return None
    box=TM.HOME.parent/'llm_python';py=box/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if Path(sys.prefix)==box:print('部品が入りませんでした。インターネットにつながっているか、たしかめてください。');return 1
    print(f'はじめてなので、部品を入れます（{llm.PACKAGE[parent]}。1〜2分。インターネットを使います）。',flush=True)
    import venv
    try:
        if not py.is_file():venv.create(box,with_pip=True)
        subprocess.run([str(py),'-m','pip','install','-q','--disable-pip-version-check',f'cryptography>={TM.NEEDS}',TRIED.get(parent,llm.PACKAGE[parent])],check=True)
    except (subprocess.CalledProcessError,OSError):print('部品を入れられませんでした。インターネットにつながっているか、たしかめてください。');return 1
    return subprocess.call([str(py),'-X','utf8','-B',str(Path(__file__).resolve()),*argv])

def main(argv,hear=input,secret=getpass.getpass,say=print):
    if sys.version_info<(3,12):say(f'Python 3.12 以上がいります（いまは {sys.version.split()[0]}）。https://www.python.org/downloads/ から入れてください。');return 1
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]);ap.add_argument('--parent',choices=tuple(NAME),default='claude');ap.add_argument('--model');ap.add_argument('--price-in',type=float);ap.add_argument('--price-out',type=float);ap.add_argument('--limit',type=float);ap.add_argument('--problems',type=int,default=28);ap.add_argument('--estimate',action='store_true');ap.add_argument('--replay',type=Path);ap.add_argument('--work',type=Path);a=ap.parse_args(argv)
    from tukuyo_g4 import llm
    if a.model:os.environ[llm.MODEL_ENV[a.parent]]=a.model
    model=llm.settings(a.parent)['model'];price=(a.price_in,a.price_out) if a.price_in and a.price_out else PRICES.get(str(model))
    if not a.replay and (not model or not price):say('モデルの名前（--model）と、100万トークンあたりの料金（--price-in と --price-out、ドル）を書いてください。');return 1
    n=max(1,min(28,a.problems))
    if not a.replay:
        guess=n*2.3*((900*price[0]+900*price[1])/1e6);say(f'先生：{NAME[a.parent]}（{model}）。言い方 {n} 個。問いは {round(n*2.3)} 回ほど、費用は ${guess:.2f} くらいの見こみです（多くても上限まで）。')
        if a.estimate:return 0
        code=_parts(argv,a.parent)
        if code is not None:return code
        say('プログラムをたしかめています…');r=TM.run('tools/verify_release.py','.','--trusted-pubkey-file',TM.ANCHOR,quiet=True)      # before a key is typed into it
        if r.returncode:say('ファイルが、配ったときと変わっています。もう一度ダウンロードして、新しいフォルダに展開してください。');return 1
        lim=a.limit
        if lim is None:
            x=hear('費用の上限（ドル。空のままなら 2） > ').strip().translate(str.maketrans('０１２３４５６７８９．','0123456789.'));lim=float(x) if x.replace('.','',1).isdigit() else 2.0 if not x else 0.0
        least=math.ceil(Purse(0,price).most(SYSTEM_PROMPT,'あ'*700,MOST)*12)/10      # below it not one question could be asked safely
        if not least<=lim<=20:say(f'この先生では、上限は {least:.1f} から 20 ドルのあいだで書いてください（1 回の問いで、いちばん高くなったときの分が要ります）。');return 1
        if hear(f'上限 ${lim:.2f} で始めます。よいですか（はい／いいえ） > ').strip().lower() not in ('はい','y','yes'):say('始めませんでした。');return 0
        if not os.environ.get(llm.KEY_ENV[a.parent],'').strip():
            k=secret('API キー（画面には出ません。どこにも残しません） > ').strip()
            if not k:say('キーがないので、おわります。');return 1
            os.environ[llm.KEY_ENV[a.parent]]=k
        folder=RECORD;work=TM.HOME.parent/'llm_sensei'/time.strftime('%Y%m%d_%H%M%S');folder.mkdir(parents=True,exist_ok=True);rec=folder/f'LLM_KIROKU_{work.name}.jsonl';os.environ['TUKUYO_LLM_RECORD']=str(rec);os.environ['TUKUYO_LLM_RETRIES']='0';os.environ.pop('TUKUYO_LLM_REPLAY',None)
    else:
        if not a.work:say('--work に、新しいフォルダを書いてください。');return 1
        lim=1e9;price=price or (0.,0.);work=a.work;folder=a.work;rec=None;os.environ['TUKUYO_LLM_REPLAY']=str(a.replay.resolve());os.environ.pop('TUKUYO_LLM_RECORD',None);work.mkdir(parents=True,exist_ok=False)
    ps=problems(n);data=work/'child';base=('run_tukuyo.py','--runtime-trust-file',TM.ANCHOR,'--data',data);r=TM.run(*base,'init','--individual-id',ID,quiet=True)
    if r.returncode:say('子が生まれませんでした。\n'+(r.stdout+r.stderr)[-600:]);return 1
    lines=[];tell=lambda x:(lines.append(x),say(x));before=reads(data,ps);purse=Purse(lim,price);purse.model=str(model);ls=[]
    try:ls=lessons(data,a.parent,NAME[a.parent],ps,purse,tell)
    except KeyboardInterrupt:purse.stopped='STOPPED_BY_PERSON'
    finally:os.environ.pop(llm.KEY_ENV[a.parent],None) if not a.replay else None
    j={'parent':a.parent,'model':model,'limit_usd':None if a.replay else lim,'price':price,'replayed':bool(a.replay),**judged(data,NAME[a.parent],ps,ls,purse,before)}
    tell(f"おしまいです。正しく読めるようになった言い方 {j['learned_rightly']}／{j['problems']}（はじめから読めたもの {j['read_before']}）、まちがえて覚えたもの {j['learned_wrongly']}。先生のまちがい：問題で {j['teacher_wrong_about_a_problem']}、確かめで {j['teacher_wrong_in_a_test']}／{j['tests']}。先生への信頼 {j['trust']:.2f}。使ったお金 ${j['cost_usd']:.3f}（{j['calls']} 回）。"+({'LIMIT':'上限に近づいたので、とめました。','END_OF_RECORD':'記録は、ここまでです。'}.get(j['stopped']) or (f"とちゅうでとまりました（{j['stopped']}）。" if j['stopped'] else '')))
    (folder/f'LLM_KIROKU_{work.name}.txt').write_text('\n'.join(lines)+'\n---- ここから下は、機械が読むところです ----\n'+json.dumps({'schema':'tukuyo.llm_sensei/1',**j,'lessons':ls},ensure_ascii=False)+'\n',encoding='utf-8');say(f'記録はここにあります：{folder}（LLM_KIROKU_{work.name}。キーは入っていません）');return 0

if __name__=='__main__':
    for x in (sys.stdout,sys.stderr):
        if hasattr(x,'reconfigure'):x.reconfigure(encoding='utf-8',errors='replace')
    try:raise SystemExit(main(sys.argv[1:]))
    except KeyboardInterrupt:print()
