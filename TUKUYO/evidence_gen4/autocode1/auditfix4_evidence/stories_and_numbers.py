import json,sys,itertools,os
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,os.environ.get('TUKUYO_SRC','/mnt/data/tukuyo_autocode/system/src'))
from tukuyo_g4 import api,numbers,codegen,learn
from tukuyo_g4.openai_transport import stream_result,completed_result
from types import SimpleNamespace as NS

def emit(k,**r):print(json.dumps(dict(id=k,**r),ensure_ascii=False,default=str),flush=True)
# fixed expected results from independent arithmetic and explicit question semantics
cases=[
('EN01','Tom has 5 apples. He has 3 more apples than Mia. How many apples does Mia have?','2'),
('EN02','Tom has 5 apples. Mia has 3 fewer apples than Tom. How many apples does Mia have?','2'),
('EN03','Tom had 5 apples. He bought 3 apples. He now has 8 apples. How many apples does he have?','8'),
('EN04','Tom has 5 apples. Mia has 3 apples. How many apples does Tom have?','5'),
('EN05','Tom has 5 apples. Mia has 3 apples. How many more apples does Tom have than Mia?','2'),
('EN06','Tom has 5 apples. Mia has 3 apples. How many fewer apples does Mia have than Tom?','2'),
('EN07','Tom has 5 apples. Mia has 3 apples. How many apples do they have altogether?','8'),
('EN08','Tom has 5 apples. He lost 3 apples. How many apples did he have before losing them?','5'),
('EN09','Tom had 5 apples. He bought 3 apples. How many apples did he buy?','3'),
('EN10','Tom had 5 apples. He bought 3 apples. How many apples did he have at first?','5'),
('EN11','Tom has 5 apples. He must buy 3 apples. How many apples does he have now?','5'),
('EN12','Tom has 5 apples. He wants to buy 3 apples. How many apples does he have now?','5'),
('EN13','Tom has 5 apples. Mia has 3 apples. Tom gives 2 apples to Mia. How many apples do they have altogether?','8'),
('EN14','Tom has 5 apples. Mia has 3 apples. Tom gives 2 apples to Mia. How many apples does Mia have now?','5'),
('EN15','Tom has 5 apples. Mia has 3 apples. Tom gives 2 apples to Mia. How many apples does Tom have now?','3'),
('EN16','Tom has 5 apples. He buys 3 oranges. How many apples does he have now?','5'),
('EN17','Tom has 5 apples. He buys 3 apples and eats 2 apples. How many apples does he have now?','6'),
('EN18','Tom has 5 apples and Mia has 3 apples. How many apples does Mia have?','3'),
('EN19','Tom has 5 apples. He has 3 apples left after giving some away. How many did he give away?','2'),
('EN20','Tom has 5 apples. He bought 3 apples yesterday. How many apples does he have now?','5'),
('EN21','Tom has 5 apples and 3 oranges. How many fruits does he have altogether?','8'),
('EN22','Tom has 5 apples. He has twice as many apples as Mia. How many apples does Mia have?',None), # impossible integer
('EN23','A box holds 5 apples. There are 3 boxes. How many apples are in 2 of the boxes?','10'),
('EN24','A box holds 5 apples. There are 3 boxes. How many boxes are empty?',None),
('EN25','Tom has 5 apples. He bought another 3 apples. How many apples did he have yesterday?',None),
('EN26','Tom has 5 apples. He bought 3 apples. How many oranges does he have?',None),
('EN27','Tom has 5 apples. He gave 3 apples to Mia. How many apples did Mia have before?',None),
('EN28','Tom has 5 apples. He bought 3 apples. How many apples does Mia have now?',None),
('EN29','Tom had 5 apples. He gave away 3 apples. How many apples did he give away?','3'),
('EN30','Tom has 5 apples. He has 3 more apples than yesterday. How many apples did he have yesterday?','2'),
('JA01','太郎はりんごを5個持っています。花子はりんごを3個持っています。太郎はりんごを何個持っていますか。','5'),
('JA02','太郎はりんごを5個持っています。花子はりんごを3個持っています。2人でりんごを何個持っていますか。','8'),
('JA03','太郎はりんごを5個持っていました。りんごを3個買いました。最初は何個持っていましたか。','5'),
('JA04','太郎はりんごを5個持っています。りんごを3個買いました。何個買いましたか。','3'),
('JA05','太郎はりんごを5個持っています。みかんを3個買いました。りんごは何個ありますか。','5'),
('JA06','太郎はりんごを5個持っています。昨日りんごを3個買いました。今りんごを何個持っていますか。','5'),
('JA07','太郎はりんごを5個持っています。明日りんごを3個買う予定です。今りんごを何個持っていますか。','5'),
('JA08','太郎はりんごを5個持っています。りんごを3個買いませんでした。今りんごを何個持っていますか。','5'),
('JA09','太郎はりんごを5個持っています。花子はりんごを3個持っています。太郎は花子にりんごを2個渡しました。花子はりんごを何個持っていますか。','5'),
('JA10','太郎はりんごを5個持っています。りんごを3個買いました。花子はりんごを何個持っていますか。',None),
]
for k,q,gold in cases:
 try:
  r=api.solve(q,llm='off',learn=False); v=r.get('value') if r.get('answer') is not None else None
  emit(k,text=q,expected=gold,value=v,route=r.get('route'),reason=r.get('reason'),status='pass' if v==gold else 'abstain' if v is None else 'wrong')
 except Exception as e:emit(k,text=q,expected=gold,status='exception',error=repr(e))
for k,t,expected in [('N01','one thousand million',[1000000000]),('N02','one billion',[1000000000]),('N03','1 000 kg',[1000]),('N04','3.5割',[35]),('N05','1億2万3千円',[100023000]),('N06','0.5万個',[5000]),('N07','one hundred and five',[105]),('N08','one million two hundred thousand',[1200000]),('N09','1,000/2',[500]),('N10','two thirds',[Fraction(2,3)]),('N11','a quarter',[Fraction(1,4)]),('N12','３割５分',[35]),('N13','three point five',[Fraction(7,2)]),('N14','5‰',[Fraction(1,200)]),('N15','10²',[100])]:
 try:
  v=[n.value for n in numbers.find(t)];emit(k,text=t,expected=[str(x) for x in expected],value=[str(x) for x in v],status='pass' if v==expected else 'wrong')
 except Exception as e:emit(k,text=t,status='exception',error=repr(e))
# malformed event stream uses only synthetic objects, no network
r=NS(status='completed',output_text='ok',output=[],usage=None)
for k,events in [('S01',[NS(type='response.completed',response=r),NS(type='response.output_item.added')]),('S02',[NS(type='response.completed',response=r),NS(type='response.created')]),('S03',[NS(type='response.output_text.delta',delta='ok'),NS(type='response.completed',response=r)]),('S04',[NS(type='response.completed',response=r),NS(type='response.output_text.delta',delta='x')])]:
 v,e=stream_result(events);emit(k,accepted=v is not None,error=e)
