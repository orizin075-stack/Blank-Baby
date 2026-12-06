"""Fresh individual and fresh process per call; three previously unstored affine functions."""
import sys,json,tempfile,subprocess
from pathlib import Path
src,pin,res=[Path(v).resolve() for v in sys.argv[1:]];script=Path(__file__).with_name('rules.py')
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td);data=tmp/'life';opt=['--root',str(src),'--key',str(pin),'--data',str(data)]
 def cli(*a,ok=True):
  p=subprocess.run([sys.executable,'-B',str(script),*opt,*map(str,a)],capture_output=True);assert (p.returncode==0)==ok,(p.stdout,p.stderr);return json.loads(p.stdout if ok else p.stderr)
 def audit():
  return json.loads(subprocess.check_output([sys.executable,'-B',str(src/'run_tukuyo.py'),'--runtime-trust-file',str(pin),'--data',str(data),'learning-audit']))
 subprocess.run([sys.executable,'-B',str(src/'run_tukuyo.py'),'--runtime-trust-file',str(pin),'--data',str(data),'init','--blank-learning'],check=True,capture_output=True)
 results=[];bad=[]
 for nm,k,b in [('cedar',3,7),('willow',-2,45),('pine',5,-7)]:
  train={'source':'simulated_teacher','points':[[x,k*x+b] for x in (0,4,16)]};check={'source':'simulated_reference','points':[[x,k*x+b] for x in (2,11)]}
  a=tmp/'a';c=tmp/'c';a.write_text(json.dumps(train));c.write_text(json.dumps(check));before=cli('predict',nm,9);assert before['answer'] is None
  wrong={**check,'points':[[2,2*k+b+1],[11,11*k+b]]};fake=tmp/'bad';fake.write_text(json.dumps(wrong));state=audit()
  cli('learn',nm,a,fake,ok=False);assert audit()==state;bad.append(nm)
  learn=cli('learn',nm,a,c);repeat=cli('learn',nm,a,c)
  answers=[cli('predict',nm,x)['answer'] for x in (1,5,9,15)];assert answers==[str(k*x+b) for x in (1,5,9,15)]
  outside=cli('predict',nm,17);assert not outside['answer'] and repeat['new_rounds']==0
  results.append(dict(name=nm,training=train,validation=check,before=before,learn=learn,answers=answers,outside=outside,repeat_rounds=repeat['new_rounds']))
 report=dict(synthetic=True,raw_inputs=[1,5,9,15],cases=results,wrong_validation_no_change=bad,audit=audit());res.write_text(json.dumps(report,indent=2))
 print('12/12 unseen in-range predictions; 3/3 outside abstain; 3 wrong reference batches refused')
