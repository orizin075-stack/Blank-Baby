import sys,json,random,time
import os
sys.path.insert(0, os.environ.get('TUKUYO_SRC', '/mnt/data/tukuyo_autocode/system/src'))
from tukuyo_v977 import whole_state as w
from tukuyo_g4 import life,choose,self_code,numbers

def fresh():return w._default_soul({'individual_id':'AUDIT'})
def exp(s,k,v,imp,theme='',rel=''):return w._apply_experience_mutation(s,k,v,imp,theme,rel,law=5)
def emit(k,d):print(json.dumps({'id':k,'result':d},ensure_ascii=False),flush=True)
s=fresh();s=exp(s,'self_confirmed',0,0,'g4:self_knowledge','self:calc');emit('G01',{'self_trust':w.self_trust_record(s,'calc'),'temper':w.temper(s)})
s=fresh()
for i in range(20):s=exp(s,'parent_help',.5,.5,'g4:reading@calc','parent:claude')
b=w.trust_record(s,'parent:claude');s=exp(s,'parent_error',0,0,'g4:reading@calc','parent:claude');emit('G02',{'before':b,'after':w.trust_record(s,'parent:claude'),'scars':s['scars']})
s=fresh();s=exp(s,'parent_help',-1,1,'g4:reading@calc','parent:claude');emit('G03',{'trust':w.trust_record(s,'parent:claude'),'relationship':s['core_values']['relationship'],'attachment':s['attachments']})
s=fresh();s=exp(s,'harm',0,1,'neutral','peer:x');emit('G04',{'scars':s['scars']})
rs={'answer':None,'reason':'NO_VERIFIED_READING','readings':[{'parent':'claude','route':'llm_story','ok':False,'reason':'CHECK:INTERNAL:KeyError'},{'parent':'claude','route':'llm_goal','ok':False,'reason':'CHECK:INTERNAL:KeyError'}]};emit('G05',life.experiences(rs))
rs={'answer':'0','value':'0','readings':[{'parent':'claude','route':'llm_story','ok':True,'value':'0'}]};emit('G06',life.experiences(rs))
rs={'kind':'question','remembered':True,'answers':[{'ok':True,'parent':'claude'},{'ok':True,'parent':'gemini'}]};emit('G07',life.experiences(rs))
# Bounded deterministic numeric corpus: comma-grouped integers and decimals, percentages.
r=random.Random(1907); counts={}; examples={}
for category in ('integer','decimal','percent','signed'):
 total=100;ok=0;bad=[]
 for _ in range(total):
  n=r.randrange(1000,999999);d=r.randrange(1,100);s={'integer':f'{n:,}','decimal':f'{n:,}.{d:02d}','percent':f'{n:,}.{d:02d}%','signed':f'-{n:,}'}[category]
  from fractions import Fraction
  want=Fraction(s.replace(',','').replace('%',''));out=numbers.find(s);correct=len(out)==1 and out[0].value==want and out[0].raw==s
  ok+=correct
  if not correct and len(bad)<3:bad.append([s,[(x.raw,str(x.value)) for x in out]])
 counts[category]=[ok,total];examples[category]=bad
emit('N01',{'counts':counts,'examples':examples})
