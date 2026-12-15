import sys,json,random
sys.path.insert(0,sys.argv[1])
from tukuyo_g4.api import solve
out=[];rng=random.Random(19123)
for i in range(10):
    n=rng.randint(8,60);k=rng.randint(1,n-1);price=rng.randint(7,40);pay=price*k+n
    fruit,other=rng.sample(['梨','桃','パン','レモン'],2);x,y=rng.sample(['葵','遥','小林','佐藤'],2)
    for q,w in [
        (f'{fruit}は合計{n}個です。そのうち青いものは{k}個です。{fruit}は全部で何個ですか？',n),
        (f'{fruit}は合計{k}個です。そのうち青いものは{n}個です。{fruit}は全部で何個ですか？',None),
        (f'{fruit}は合計{n}個です。そのうち青いものは{k}個です。{other}は合計何個ですか？',None),
        (f'{x}の{fruit}は{n}個、{y}の{fruit}は{k}個です。{y}はいくつ持っていますか？',k),
        (f'{x}の{fruit}は{n}個、{y}の{fruit}は{k}個です。{x}はいくつ持っていますか？',n),
        (f'{x}の{fruit}は{n}個、{y}の{fruit}は{k}個です。太郎はいくつ持っていますか？',None),
        (f'{fruit}が{n}個あります。あす{k}個買い足す予定です。今は何個ですか？',n),
        (f'{fruit}が{n}個あります。あす{k}個買い足す予定です。明日は何個ですか？',None),
        (f'{fruit}を{k}個、1個につき{price}円で買いました。{pay}円を出すとおつりは何円ですか？',n),
        (f'{fruit}を{k}個、1個につき{price}円で買いました。{price*k-1}円を出すとおつりは何円ですか？',None),
        (f'Rita has {n} pens. {k} of them are blue. How many pens does Rita have?',n),
        (f'Rita has {k} pens. {n} of them are blue. How many pens does Rita have?',None)
    ]:
        result=solve(q,llm='off',learn=False);out.append(dict(text=q,expected=None if w is None else str(w),actual=result['value']))
print(json.dumps(out,ensure_ascii=False,indent=1))
