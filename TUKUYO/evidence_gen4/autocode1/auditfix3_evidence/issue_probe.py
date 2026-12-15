import json,sys,tempfile,copy
sys.path.insert(0,sys.argv[1])
from tukuyo_g4 import api,scoped_stock,memory
cases={}
for id,text in [('owner','小林は梨を6個持っています。佐藤は6個持っています。佐藤は何個持っていますか？'),('item','梨が6個と桃が6個あります。桃は何個ありますか？'),('subset','梨が6個あります。6個は小さい梨です。全部で何個ですか？')]:
 spec=scoped_stock.read(text)['spec'];good=api.evaluate(spec,'test')['ok'];spec['ask']='a' if spec['ask']=='b' else 'b';bad=api.evaluate(spec,'test')
 cases[id]={'original_accepted':good,'wrong_role_accepted':bad['ok'],'reason':bad.get('reason')}
q='1個60円のパンを3個買い、360円払いました。おつりはいくらですか？'
s=scoped_stock.read(q)['spec']
s['facts'][-1]['eq']='change = a * b'
r=api.evaluate(s,'test')
cases['cost_instead_of_change']={'wrong_role_accepted':r['ok'],'reason':r.get('reason')}
with tempfile.TemporaryDirectory() as td:
 m=memory.Memory(td)
 for i,parents in enumerate([['Claude',' claude '],[' ','p'],['p','q']]):
    r=m.remember('key '+str(i),[{'parent':p,'answer':'Paris'} for p in parents])
    cases['memory'+str(i)]={'stored':bool(r),'why':m.why}
print(json.dumps(cases,indent=1))
