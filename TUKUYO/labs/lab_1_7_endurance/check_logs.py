"""Verify distributed logs offline, including the hash of the last recorded action."""
from pathlib import Path
import gzip,json,hashlib,collections
B=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()
def read(n):return json.loads((B/n).read_bytes())
def trace(name,total,head,mode,cap):
    # Reconstruct genesis without relying on a head supplied by the first log row.
    import zipfile
    with zipfile.ZipFile(B/'TUKUYO_Contrast_Lab_1_5.zip') as z:b=json.loads(z.read('TUKUYO_Contrast_Lab_1_5/results.json'))['worlds']['partial_change']
    seq=[r[0] for r in b['actions']['real_corroborated']['rows']]
    cfg=dict(parent='fdca6df7fa91ce6e375cf90274b39f175333b887b1ecbeb0968119597e563466',permitted=sorted(c for c,y in b['normal_calibration'] if not y and b['shadow_table'].get(c)==0),requests=(seq*((cap+23)//24))[:cap],world='size_to_size_and_load_every_288',mode=mode)
    prev=sha(enc(cfg));counts=collections.Counter();n=0
    with gzip.open(B/name,'rt') as f:
        for n,line in enumerate(f,1):
            r=json.loads(line);i=n-1;c=cfg['requests'][i];idx=str(i+4)
            assert r['i']==i and r['prev']==prev and r['c']==c
            late=bool(r['direct'] and c[0]=='1' and ((i//288)%2==0 or c[1]=='1'))
            assert r['late']==late
            digest=sha(hashlib.sha256(f'normal:{i+4}'.encode()).digest()*(1+7*int(c[0])))
            files={idx+'/'+('ordinary' if c[-1]=='1' else 'test'):digest,idx+'/'+('tick2' if late else 'tick1')+'/received':digest}
            if c[1]=='1':
                for j in range(3):files[f'{idx}/queue/{j}']=sha(b'')
            assert files==r['outputs']
            counts['hold' if not r['direct'] else ('probe' if r['why']=='probe' else 'direct')+('_late' if late else '_ok')]+=1
            prev=sha(enc(r))
    assert n==total and prev==head
    return counts
def main():
    for n,d in read('MANIFEST.json').items():assert sha((B/n).read_bytes())==d,n
    r=read('compare.json')
    for mode in ('fixed','revised','selective'):
        q=r[mode];assert trace(mode+'.jsonl.gz',q['n'],q['head'],mode,1152)==q['counts']
    for name,mode in [('soak','revised'),('soak_final','selective')]:
        last=json.loads((B/(name+'.jsonl')).read_text().splitlines()[-1]);q=read(name+'_audit.json')
        assert last['elapsed_s']>=300 and last['completed']==q['n'] and last['head']==q['head']
        assert trace(name+'_rows.jsonl.gz',q['n'],q['head'],mode,24576)==q['counts']
    assert len(r['restarts']['stops'])==14 and r['restarts']['final_head']==r['selective']['head']
    before=read('boundary_before.json')['records'];after=read('boundary_after.json')['records']
    assert before[-1]['head']==after[2]['head']==read('original_data_reaudit.json')['head']
    print('PASS: package contents, 5 complete histories, receipt digests, 2 endurance runs, matched restart and boundary heads')
if __name__=='__main__':main()
