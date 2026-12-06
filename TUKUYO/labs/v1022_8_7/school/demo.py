"""Independent scripted teacher + fresh real individual. No model calls. Outputs a public evidence summary."""
import json,sys,subprocess,re,os,tempfile
from pathlib import Path
from school import Individual,make,check,save,SKILLS
src,pin,out=map(lambda s:Path(s).resolve(),sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
def score(rows):return {k:sum(x['verdict']==k for x in rows) for k in ('correct','abstain','wrong')}
def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(Path(__file__).with_name('school.py')),*map(str,args)]))
with tempfile.TemporaryDirectory() as td:
 d=Path(td)/'learner';p=subprocess.run([sys.executable,'-B',str(src/'run_tukuyo.py'),'--runtime-trust-file',str(pin),'--data',str(d),'init','--individual-id','SCHOOL-EXPERIMENT'],check=True,capture_output=True)
 peer=Individual(src,pin,d);opts=['--root',src,'--key',pin,'--data',d];pre=cli(*opts,'assess');qfile=Path(td)/'lesson.json';plan=cli(*opts,'export',qfile);lesson=json.loads(qfile.read_bytes());rows=[]
 for q in lesson['questions']:
  # Only the printed question is used; no import of the verification function/oracle for these labels.
  _,per,n,a=map(int,re.findall(r'\d+',q['question']));gain=any(w in q['question'] for w in ('仕入れ','入荷','補充'))
  rows.append(dict(id=q['id'],answer=per*n+(a if gain else -a)))
 ans=dict(lesson_id=lesson['lesson_id'],answers=rows);ap=Path(td)/'answers.json';save(ap,ans)
 bad={**ans,'answers':[dict(r) for r in rows]};bad['answers'][0]['answer']+=1
 badfile=Path(td)/'bad.json';save(badfile,bad);prebad=peer.cli('learning-audit')
 badrun=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('school.py')),*map(str,opts),'learn',str(qfile),str(badfile)],capture_output=True)
 assert badrun.returncode!=0 and prebad==peer.cli('learning-audit')
 learning=cli(*opts,'learn',qfile,ap);post=cli(*opts,'assess');repeat=cli(*opts,'learn',qfile,ap)
 audit=peer.cli('learning-audit');assert learning['whole_audit'] and repeat['whole_audit'] and audit['ok']
 report=dict(teacher='scripted, offline; not an actual LLM',plan=plan,before=pre,after=post,before_score=score(pre),after_score=score(post),bad_batch_no_learning_change=True,learn=learning,repeated_new_rounds=repeat['accepted_examples'],rounds_before=prebad['rounds'],rounds_after=audit['rounds'])
 save(out/'lesson.json',lesson);save(out/'teacher_fixture.json',ans);save(out/'experiment.json',report)
 print(json.dumps({k:report[k] for k in ('before_score','after_score','repeated_new_rounds','rounds_before','rounds_after')}))
