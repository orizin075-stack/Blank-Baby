"""Bounded empirical rules in the *individual's* signed private facts. No new persistence backend."""
import argparse,json,re,sys,tempfile
from fractions import Fraction
from pathlib import Path
from school import Individual,SchoolError,require,load,save,digest
REL='external-school-affine-v1'
def key(name):
 require(type(name)==str and bool(re.fullmatch(r'[a-z][a-z_-]{0,39}',name)),'choose a lowercase rule name');return 'school-rule:'+name
def points(obj,limit):
 require(type(obj)==dict and set(obj)=={'source','points'} and type(obj['source'])==str and bool(re.fullmatch(r'[\w.:-]{1,50}',obj['source'])),'invalid observation document')
 arr=obj['points'];require(type(arr)==list and 2<=len(arr)<=limit,'need at least two points')
 require(all(type(row)==list and len(row)==2 and all(type(n)==int and abs(n)<=100000 for n in row) for row in arr),'points must be bounded integer pairs')
 require(len({x for x,y in arr})==len(arr),'repeated input');return sorted(map(tuple,arr))
def fit(training,validation):
 a,b=points(training,12),points(validation,8);require(training['source']!=validation['source'],'source labels must differ')
 require(not ({x for x,y in a}&{x for x,y in b}),'validation inputs must be separate')
 lo,hi=a[0][0],a[-1][0]
 require(all(lo<x<hi for x,y in b),'checks must be inside observed interval')
 k=Fraction(a[-1][1]-a[0][1],hi-lo);m=a[0][1]-k*lo
 require(all(k*x+m==y for x,y in a+b),'observations contradict the affine hypothesis')
 return dict(schema=1,slope=str(k),offset=str(m),lo=lo,hi=hi,training=digest(training)[:32],validation=digest(validation)[:32])
def previous(person,name):
 person.cli('whole-audit');person.cli('learning-audit')
 sys.path.insert(0,str(person.root/'src'))
 from tukuyo_v1022 import cognition
 records=[r for r in cognition.state(person.data)['facts'] if r['entity']==key(name) and r['relation']==REL]
 if not records:return None
 require(len({r['value'] for r in records})==1,'conflicting stored rule')
 return json.loads(records[0]['value'])
def learn(person,name,train,validation):
 k=key(name);coef=fit(train,validation);val=json.dumps(coef,separators=(',',':'),sort_keys=True)
 require(len(val)<=200,'rule exceeds runtime limit');old=previous(person,name)
 if old is not None:
  require(old==coef,'name already records a different experiment; use a new name')
  return dict(accepted=True,new_rounds=0,rule=coef)
 bundle=dict(teacher='external-school:affine',examples=[dict(id=digest([train,validation]),question='有界な数値規則を記録する',expected_answer=None,explanation=json.dumps({'training':train,'validation':validation},ensure_ascii=False),facts=[dict(entity=k,relation=REL,value=val)])])
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'rule.json';save(p,bundle);j=person.cli('dialogue-learn',p)
 require(previous(person,name)==coef,'stored rule mismatch')
 return dict(accepted=True,new_rounds=j['new_rounds'],rule=coef)
def predict(person,name,x):
 r=previous(person,name)
 if not r:return dict(answer=None,reason='NOT_LEARNED')
 require(type(x)==int,'integer input required')
 if not r['lo']<=x<=r['hi']:return dict(answer=None,reason='OUTSIDE_OBSERVED_INTERVAL')
 return dict(answer=str(Fraction(r['slope'])*x+Fraction(r['offset'])),kind='bounded_affine_prediction',verified_as_external_truth=False,support=r)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--key',required=True);p.add_argument('--data',required=True);s=p.add_subparsers(dest='cmd',required=True)
 l=s.add_parser('learn');l.add_argument('name');l.add_argument('training');l.add_argument('validation')
 t=s.add_parser('predict');t.add_argument('name');t.add_argument('x',type=int)
 a=p.parse_args();person=Individual(a.root,a.key,a.data)
 return learn(person,a.name,load(a.training),load(a.validation)) if a.cmd=='learn' else predict(person,a.name,a.x)
if __name__=='__main__':
 try:print(json.dumps(main(),ensure_ascii=False,indent=2))
 except (ValueError,OSError,KeyError,TypeError) as e:print(json.dumps({'ok':False,'error':str(e)[:250]}),file=sys.stderr);sys.exit(2)
