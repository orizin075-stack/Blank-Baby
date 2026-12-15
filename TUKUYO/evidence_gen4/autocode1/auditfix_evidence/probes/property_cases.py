import json,random,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from tukuyo_g4 import api
def run():
    rng=random.Random(2317);res=[]
    for i in range(30):
        owner=rng.choice(['Sam','Nina','Ada']);item=rng.choice(['apples','pears','pens','marbles']);color=rng.choice(['green','red','blue'])
        n=rng.randint(4,50);k=rng.randint(1,n)
        for desc,text,w in [
          ('subset',f'{owner} has {n} {item}, including {k} {color} {item}. How many {item} does {owner} have?',str(n)),
          ('impossible_subset',f'{owner} has {k} {item}, including {n+1} {color} {item}. How many {item} does {owner} have?',None),
          ('possible',f'{owner} has {n} {item}. She might receive {k} more {item}. How many {item} will she have tomorrow?',None),
          ('sum',f'{owner} has {n} red {item} and {k} blue {item}. How many {item} does {owner} have in all?',str(n+k))]:
            a=api.solve(text,llm='off',learn=False)
            res.append(dict(case=desc,text=text,expected=w,actual=a.get('value')))
    return res
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=1))
