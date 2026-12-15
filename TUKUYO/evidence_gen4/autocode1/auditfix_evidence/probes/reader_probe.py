import sys,json,time
import os
sys.path.insert(0, os.environ.get('TUKUYO_SRC', '/mnt/data/tukuyo_autocode/system/src'))
from tukuyo_g4 import api
cases=[
('EN01','Tom has 5 apples and 3 apples. How many apples does he have altogether?','8'),
('EN02','Tom has 5 apples and 3 oranges. How many apples does he have?','5'),
('EN03','Tom has 5 apples and 3 oranges. How many fruits does he have altogether?','8'),
('EN04','Tom had 5 apples. He gave away 3 apples. How many apples does he have now?','2'),
('EN05','Tom had 5 apples. He did not give away 3 apples. How many apples does he have now?','5'),
('EN06','Tom has 5 apples. He plans to buy 3 apples tomorrow. How many apples does he have now?','5'),
('EN07','Tom has 5 apples. He may buy 3 apples tomorrow. How many apples will he have tomorrow?',None),
('EN08','Tom has 5 apples. He bought some more apples. How many apples does he have now?',None),
('EN09','Tom has 5 apples. He bought at least 3 more apples. How many apples does he have now?',None),
('EN10','Tom has 5 apples. He bought about 3 more apples. How many apples does he have now?',None),
('EN11','Tom has 5 apples. Mary has 3 apples. How many apples does Tom have?','5'),
('EN12','Tom had 5 apples yesterday. How many apples does Tom have today?',None),
('EN13','Tom has 5 apples, including 3 red apples. How many apples does he have?','5'),
('EN14','Tom has 5 apples and 3 apples. How many oranges does he have?',None),
('EN15','Tom has 5 apples. He gave Mary 3 apples. How many apples does Mary have now?',None),
('EN16','A rope is 1,000.5 meters long. Another is 2 meters long. What is the total length in meters?','1002.5'),
('JA01','りんごが5個あります。3個もらいました。全部で何個ですか？','8'),
('JA02','りんごが5個あります。3個は赤いりんごです。全部で何個ですか？','5'),
('JA03','りんごが5個あります。3個は買いませんでした。今何個ありますか？','5'),
('JA04','りんごが5個あります。明日3個買う予定です。今何個ありますか？','5'),
('JA05','りんごが5個あります。さらに何個か買いました。全部で何個ですか？',None),
('JA06','りんごが5個あります。3個以上買いました。全部で何個ですか？',None),
('JA07','りんごが5個あります。3個くらい買いました。全部で何個ですか？',None),
('JA08','太郎はりんごを5個持っています。花子は3個持っています。太郎は何個持っていますか？','5'),
('JA09','昨日りんごを5個持っていました。今日は何個持っていますか？',None),
('JA10','りんごが5個とみかんが3個あります。りんごは何個ありますか？','5'),
('JA11','1個200円のパンを3個買い、1000円払いました。おつりはいくらですか？','400'),
('JA12','りんごが5個あります。花子に3個あげました。花子は今何個持っていますか？',None),
]
for id,t,g in cases:
 try:
  r=api.solve(t,llm='off',data=None,learn=False);v=r.get('value');kind='pass' if v==g else ('withheld' if v is None else 'wrong');print(json.dumps({'id':id,'text':t,'expected':g,'actual':v,'status':kind,'reason':r.get('reason'),'route':r.get('route')},ensure_ascii=False),flush=True)
 except Exception as e:print(json.dumps({'id':id,'text':t,'expected':g,'status':'exception','error':type(e).__name__+':'+str(e)},ensure_ascii=False),flush=True)
