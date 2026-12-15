"""Not a blind corpus. Probe ordinary paraphrases outside the added templates."""
import json,sys
sys.path.insert(0,sys.argv[1])
from tukuyo_g4 import api
cases=[
 ('リンゴは全部で8個です。そのうち赤いものは3個です。リンゴは全部で何個ですか？','8'),
 ('みかんが12個あります。あす4個買い足すつもりです。現時点では何個ですか？','12'),
 ('葵の梨は7個、楓の梨は2個です。楓はいくつ持っていますか？','2'),
 ('パンを3個、1個につき60円で買いました。250円を出すとお釣りは何円ですか？','70'),
 ('桃が7個、梨が2個あります。梨だけ数えると何個ですか？','2'),
 ('買い物前は梨が7個でした。買ったのは2個ではありません。今の個数はいくつですか？',None),
 ('Mina had 12 pens. She gave away no pens. How many pens does Mina have now?','12'),
 ('Nia has 12 pears. Three of them are green. How many pears does Nia have?','12'),
 ('Lena has 8 apples. She might buy 4 more tomorrow. How many apples will she have tomorrow?',None),
 ('今日の価格は未確定です。パンを3個買って250円を出すと、お釣りは何円ですか？',None),
 ('Aki holds 7 pears and Sam holds 2 pears. How many pears does Sam hold?','2'),
 ('1個60円のパンを3個買いました。値引き額は未確定です。250円払うと、お釣りはいくらですか？',None)]
out=[]
for text,expected in cases:
    r=api.solve(text,llm='off',learn=False);a=r['value']
    out.append(dict(text=text,expected=expected,actual=a,reason=r['reason'],status='match' if a==expected else 'withheld' if a is None else 'wrong'))
print(json.dumps(out,ensure_ascii=False,indent=1))
