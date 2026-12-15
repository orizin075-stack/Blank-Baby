"""Compare production form filtering with the child process on a finite bilingual corpus."""
import json
from tukuyo_g4 import self_code as S, codegen as C
samples=[C.REGRESSION[-1][0],'1クラス28人のクラスが4クラスあります。全部で何人ですか。','1箱38個の箱が6箱あります。あわせて何個ですか。','Ana has 4 red pencils and 6 green pencils. How many pencils does she have in all?']
results=[]
for example in samples:
    h=C.hypothesis(example)
    src=C.generate(h);entry=dict(source=src,example=example)
    texts=[]
    a,b,c=h['pieces']
    for i in (0,1,9,10,13,25,333,8000,999999,1000000):
        s=f'{a}{i}{b}{2*i}{c}'
        texts.extend([s,'  '+s+'  ',s+'?',s.replace(str(i),'-3',1),s[:-1],s+' extra',s+'。',s.replace(str(i),'４',1)])
    texts.extend(samples)
    rows,fault=S.run_reader(src,texts)
    assert not fault and len(rows)==len(texts)
    for text,row in zip(texts,rows):
        assert not row.get('error')
        assert S._outside_generated_form(entry,text)==(row['spec'] is None),text
    results.append(dict(example=example,compared=len(texts),matches=sum(x['spec'] is not None for x in rows)))
print(json.dumps(results,ensure_ascii=False))
