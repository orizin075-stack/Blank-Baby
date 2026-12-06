"""TUKUYO external school. Python 3.10+, standard library. The runtime is a separate signed v1022.8.6 installation."""
import argparse, hashlib, http.client, json, os, re, secrets, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlsplit
LEX=(('sale','販売しました',-1),('loss','なくしてしまいました',-1),('supplier_return','を問屋に返品しました',-1),('stock','仕入れました',1),('transfer','譲りました',-1),('donation','寄付しました',-1),('liquidate','売り払いました',-1),('ship','を出荷しました',-1),('arrival','を入荷しました',1),('refill','を補充しました',1),('breakage','落として失いました',-1),('theft','盗まれました',-1))
SKILLS={k:(v,d) for k,v,d in LEX}
LIMIT=128*1024
class SchoolError(ValueError):pass
def require(b,msg):
 if not b:raise SchoolError(msg)
def encoded(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
def digest(x):return hashlib.sha256(encoded(x)).hexdigest()
def parse(s):
 def unique(pairs):
  d={}
  for k,v in pairs:
   require(k not in d,'duplicate JSON field');d[k]=v
  return d
 require(len(s)<=LIMIT,'JSON too large')
 return json.loads(s,object_pairs_hook=unique)
def load(p):
 with open(p,'rb') as f:return parse(f.read(LIMIT+1))
def save(p,d):
 with open(p,'x',encoding='utf8') as f:json.dump(d,f,indent=2,ensure_ascii=False)
def question(k,per,n,amount,container='箱',unit='個'):
 return f'1{container}に{per}{unit}入りが{n}{container}あります。{amount}{unit}{SKILLS[k][0]}。残りは何{unit}？'
def item(k,per,n,a,**kw):return question(k,per,n,a,**kw),str(per*n+SKILLS[k][1]*a)
def tasks(nonce,skills):
 require(type(nonce)==str and re.fullmatch(r'[a-f0-9]{24}',nonce),'invalid session')
 require(type(skills)==list and all(type(k)==str and k in SKILLS for k in skills) and len(set(skills))==len(skills),'invalid skills')
 rows=[]
 for k in skills:
  for i in range(2):
   b=hashlib.sha256(f'{nonce}:{k}:{i}'.encode()).digest()
   per=6+i*6+b[0]%5;n=3+b[1]%5;a=2+i*5+b[2]%5
   q,w=item(k,per,n,a)
   rows.append((f'{k}-{i+1}',q,int(w)))
 return rows
def make(nonce,skills):
 rows=tasks(nonce,skills);public=[{'id':i,'question':q} for i,q,_ in rows]
 body=dict(schema='tukuyo.school.tasks/1',session=nonce,skills=skills,questions=public)
 return {**body,'lesson_id':digest(body),'instructions':'全問を計算し、JSONオブジェクトだけで回答。形式: {"lesson_id":"<与えられたlesson_id>","answers":[{"id":"<問題ID>","answer":整数}]}。余分な説明・項目は入れない。'}
def validate(lesson):
 require(isinstance(lesson,dict),'invalid lesson');expected=make(lesson.get('session'),lesson.get('skills'))
 require(lesson==expected,'lesson content changed');return tasks(lesson['session'],lesson['skills'])
def check(lesson,answer):
 rows=validate(lesson);require(type(answer)==dict and set(answer)=={'lesson_id','answers'} and answer['lesson_id']==lesson['lesson_id'],'different lesson or unexpected fields')
 a=answer['answers'];require(type(a)==list and len(a)==len(rows),'incomplete answer set')
 by={}
 for r in a:
  require(type(r)==dict and set(r)=={'id','answer'} and type(r['id'])==str and type(r['answer'])==int and r['id'] not in by,'invalid answer row')
  by[r['id']]=r['answer']
 missed=[i for i,q,w in rows if by.get(i)!=w]
 require(not missed,'missing or wrong: '+','.join(missed))
 return rows
def fetch(lesson,model,endpoint,timeout):
 validate(lesson)
 require(type(model)==str and bool(re.fullmatch(r'[\w./:-]{1,120}',model)),'invalid model')
 u=urlsplit(endpoint);require(u.hostname and not u.username and not u.password and not u.query and not u.fragment and u.path.rstrip('/') in ('','/api/chat'),'use service origin or /api/chat')
 require(u.scheme=='https' or (u.scheme=='http' and u.hostname in {'127.0.0.1','localhost','::1'}),'use HTTPS or local loopback')
 cls=http.client.HTTPSConnection if u.scheme=='https' else http.client.HTTPConnection
 c=cls(u.hostname,u.port,timeout=timeout)
 body=dict(model=model,stream=False,format='json',messages=[dict(role='user',content=encoded(lesson).decode())])
 try:
  c.request('POST','/api/chat',encoded(body),{'Content-Type':'application/json'});r=c.getresponse()
  require(r.status==200,f'teacher HTTP {r.status}');j=parse(r.read(LIMIT+1))
  require(type(j)==dict and j.get('done') is True and isinstance(j.get('message'),dict) and j['message'].get('role')=='assistant','incomplete teacher response')
  content=j['message'].get('content');require(type(content)==str,'missing teacher text')
  answer=parse(content.encode());check(lesson,answer);return answer
 finally:c.close()
class Individual:
 def __init__(self,root,key,data):
  self.root=Path(root).resolve();self.key=Path(key).resolve();self.data=Path(data).resolve()
  require((self.root/'run_tukuyo.py').is_file() and self.key.is_file() and self.data.is_dir(),'supply an installed release, its public key, and an initialized data directory')
 def cli(self,*args):
  env={k:v for k,v in os.environ.items() if not k.startswith(('TUKUYO_LLM','TUKUYO_OPENAI','TUKUYO_ANTHROPIC','TUKUYO_GEMINI','OPENAI_','ANTHROPIC_','GEMINI_'))}
  r=subprocess.run([sys.executable,'-B',str(self.root/'run_tukuyo.py'),'--runtime-trust-file',str(self.key),'--data',str(self.data),*map(str,args)],env=env,capture_output=True,timeout=150)
  require(r.returncode==0,'TUKUYO command failed: '+args[0]);d=json.loads(r.stdout);require(d.get('ok') is True,'TUKUYO rejected '+args[0]);return d
 def assess(self,skills,variant):
  out=[]
  for k in skills:
   # Diagnostic, practice and transfer examples have disjoint per-container quantities.
   per,n,a,cap,unit={'diagnose':(17,4,6,'箱','個'),'transfer':(23,3,7,'袋','枚'),'followup':(31,5,9,'箱','本')}[variant]
   q,w=item(k,per,n,a,container=cap,unit=unit);j=self.cli('think',q,'--llm','off','--no-soul')
   actual=None if j.get('uncertain') else j.get('answer')
   out.append(dict(skill=k,expected=w,actual=actual,verdict='correct' if actual==w else 'abstain' if actual is None else 'wrong'))
  return out
 def apply(self,lesson,answers):
  require(1<=len(answers)<=4,'supply 1-4 answer files')
  # Reject the entire batch before touching the learner, including extra fields/facts.
  for a in answers:rows=check(lesson,a)
  before=self.assess(lesson['skills'],'diagnose');needed={r['skill'] for r in before if r['verdict']!='correct'}
  ex=[dict(question=q,expected_answer=str(w)) for i,q,w in rows if i.rsplit('-',1)[0] in needed]
  summary=None
  if ex:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'validated.json';save(p,dict(teacher='external-school:'+lesson['lesson_id'][:24],examples=ex))
    r=self.cli('dialogue-learn',p);summary={k:r.get(k) for k in ('new_rounds','active_event_rules')}
  after=self.assess(lesson['skills'],'transfer')
  return dict(ok=True,lesson_id=lesson['lesson_id'],distinct_answer_files=len({digest(a) for a in answers}),independent_teachers_verified=False,accepted_examples=len(ex),training=summary,before=before,transfer=after,learning_audit=self.cli('learning-audit')['ok'],whole_audit=self.cli('whole-audit')['ok'])
def main():
 p=argparse.ArgumentParser(description='TUKUYO: external teachers and verified local learning');p.add_argument('--root');p.add_argument('--key');p.add_argument('--data')
 subs=p.add_subparsers(dest='cmd',required=True)
 e=subs.add_parser('export');e.add_argument('out');e.add_argument('--limit',default=len(LEX),choices=range(1,len(LEX)+1),type=int)
 l=subs.add_parser('learn');l.add_argument('lesson');l.add_argument('answers',nargs='+')
 o=subs.add_parser('ollama');o.add_argument('lesson');o.add_argument('out');o.add_argument('--model',required=True);o.add_argument('--endpoint',default='http://localhost:11434');o.add_argument('--timeout',type=int,default=90,choices=range(1,301),metavar='SECONDS')
 t=subs.add_parser('assess');t.add_argument('--set',choices=('diagnose','transfer','followup'),default='followup')
 args=p.parse_args()
 if args.cmd=='ollama':
  lesson=load(args.lesson);a=fetch(lesson,args.model,args.endpoint,args.timeout);save(args.out,a);return dict(ok=True,answers=len(a['answers']),learned=False)
 require(all((args.root,args.key,args.data)),'--root, --key and --data are required')
 person=Individual(args.root,args.key,args.data)
 if args.cmd=='learn':return person.apply(load(args.lesson),[load(n) for n in args.answers])
 person.cli('whole-audit')
 if args.cmd=='assess':return person.assess(list(SKILLS),args.set)
 results=person.assess(list(SKILLS),'diagnose');missing=[r['skill'] for r in results if r['verdict']!='correct'][:args.limit]
 lesson=make(secrets.token_hex(12),missing);save(args.out,lesson);return dict(ok=True,questions=len(lesson['questions']),skills=missing)
if __name__=='__main__':
 try:print(json.dumps(main(),ensure_ascii=False,indent=2))
 except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError,http.client.HTTPException,RecursionError) as e:
  print(json.dumps({'ok':False,'error':str(e)[:250]},ensure_ascii=False),file=sys.stderr);sys.exit(2)
