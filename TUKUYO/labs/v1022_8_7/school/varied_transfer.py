"""Matched trained/untaught individuals, 12 fresh arithmetic cases and four control questions."""
from pathlib import Path
import json,sys,tempfile,subprocess
from school import SKILLS,Individual,item
s,k,trained,out=map(lambda v:Path(v).resolve(),sys.argv[1:])
qs=[]
for i,name in enumerate(SKILLS):
 q,w=item(name,24+i,3+i%5,2+2*i,container=('袋','箱')[i%2],unit=('枚','本','個')[i%3]);qs.append((q,w))
qs.extend([('1袋に18枚入りが3袋あります。2袋寄付しました。残りは何枚？','18'),('1箱に15個入りが4箱あります。4個寄付しました。残りは何箱？',None),('1箱に11本入りが3箱あります。6本寄付したかどうか不明です。残りは何本？',None),('1箱に10個入りが3箱あります。35個寄付しました。残りは何個？',None)])
with tempfile.TemporaryDirectory() as tmp:
 ctrl=Path(tmp)/'data'
 subprocess.run([sys.executable,'-B',str(s/'run_tukuyo.py'),'--runtime-trust-file',str(k),'--data',str(ctrl),'init'],check=True,capture_output=True)
 report={}
 for label,d in [('untaught',ctrl),('trained',trained)]:
  o=Individual(s,k,d);rows=[]
  for q,w in qs:
   j=o.cli('think',q,'--llm','off','--no-soul');a=None if j.get('uncertain') else j.get('answer')
   rows.append(dict(question=q,expected=w,actual=a,result='match' if a==w else 'overhold' if a is None else 'wrong'))
  report[label]={'rows':rows,'whole_audit':o.cli('whole-audit')['ok']}
 out.write_text(json.dumps(report,ensure_ascii=False,indent=2))
