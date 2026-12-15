from pathlib import Path
import sys,json,ast
sys.path.insert(0,sys.argv[1])
from tukuyo_g4 import api
out={}
for path in (Path(sys.argv[1]).resolve().parent/'tests').glob('test_g4*.py'):
 for n in ast.walk(ast.parse(path.read_bytes())):
  if not isinstance(n,(ast.Tuple,ast.List)) or len(n.elts)!=2:continue
  try:q,v=ast.literal_eval(n)
  except (ValueError,SyntaxError):continue
  if not isinstance(q,str) or len(q)<20 or ('?' not in q and '？' not in q) or not (v is None or isinstance(v,str) and v.replace('.','').replace('-','').isdigit()):continue
  if q not in out:
   a=api.solve(q,llm='off',data=None,learn=False);out[q]=[v,a.get('value'),(a.get('readings') or [{}])[-1].get('reason')]
print(json.dumps(out,ensure_ascii=False))
