"""Isolate dispatch from CLI startup. Simulate one stored reader in a temporary store."""
from pathlib import Path
import json,time,sys,tempfile,statistics
from tukuyo_g4 import self_code as S,codegen as C
text=C.REGRESSION[-1][0]
h=C.hypothesis(text);src=C.generate(h)
with tempfile.TemporaryDirectory() as td:
    d=Path(td);st=S.Store(d);o=st.empty()
    entry=dict(name='benchmark',source=src,sha256=S.source_sha(src))
    if hasattr(S,'_outside_generated_form'):entry['example']=text
    o['entries']['active'].append(entry);st.save(o)
    original=S.run_reader
    calls=[]
    def measured(*a,**kw):
        calls.append(1);return original(*a,**kw)
    S.run_reader=measured
    assert S.read(d,text)
    times=[]
    for i in range(3):
        calls.clear();start=time.perf_counter()
        for j in range(24):assert S.read(d,f'Unknown puzzle {j}: what is the hidden value?') is None
        assert S.read(d,text.replace('45','31'))['spec']['facts'][0]['eq']=='first = 31'
        times.append(round(time.perf_counter()-start,5))
    print(json.dumps(dict(calls_per_round=len(calls),seconds=times,median=statistics.median(times))))
