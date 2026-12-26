"""v1014.5: a checkpoint keeps a large file as fixed-size chunks, so an append-only record is not copied whole again.

The chunk sizes are made small here (2 KiB and up, 1 KiB chunks) so that a short life has chunked files; the CLI that
audits and restores is the unchanged one, so it reads chunked and whole-file entries alike."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CLI=ROOT/'run_tukuyo.py'
SNIP='''
import json,sys
sys.path.insert(0,sys.argv[1]+'/src')
from tukuyo_v1014 import recovery as R
R.CHUNK_MIN=2048;R.CHUNK_SIZE=1024
print(json.dumps(R.create_checkpoint(sys.argv[2],note='chunked')))
'''

def run(d,*a,ok=True):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'};env.pop('TUKUYO_CANON',None)
    p=subprocess.run([sys.executable,'-B',str(CLI),'--data',str(d),*map(str,a)],cwd=ROOT,text=True,capture_output=True,env=env,timeout=240)
    r=json.loads(p.stdout)
    assert bool(r.get('ok'))==ok,(a,r,p.stderr[-400:])
    return r

def checkpoint_small_chunks(d):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'};env.pop('TUKUYO_CANON',None)
    p=subprocess.run([sys.executable,'-B','-c',SNIP,str(ROOT),str(d)],cwd=ROOT,text=True,capture_output=True,env=env,timeout=240)
    assert p.returncode==0,p.stderr[-600:]
    return json.loads(p.stdout.splitlines()[-1])

def blobs(d):
    return {p.name:p.stat().st_size for p in (d/'v1014'/'recovery_blobs').iterdir()}

def test_chunked_checkpoint_stores_only_the_new_part_and_restores(tmp_path):
    d=tmp_path/'d';run(d,'init','--individual-id','V1014-5-CHUNK');run(d,'realtime-start','--target-seconds','600')
    for i in range(6):run(d,'realtime-tick','--note',f'tick {i}')
    c1=checkpoint_small_chunks(d);assert c1['ok'] and c1['storage_mode']=='content_addressed_chunked_v1014_5'
    p1=json.loads(Path(c1['path']).read_text())['payload'];ev='v1013/REALTIME_EVENTS.jsonl'
    assert 'chunks' in p1['files'][ev] and len(p1['files'][ev]['chunks'])>=3
    assert any('blob_sha256' in m for m in p1['files'].values())                       # small files stay whole
    assert run(d,'recovery-audit',c1['path'])['ok']                                      # the unchanged CLI reads chunks
    before=blobs(d)
    for i in range(3):run(d,'realtime-tick','--note',f'later {i}')
    c2=checkpoint_small_chunks(d);p2=json.loads(Path(c2['path']).read_text())['payload']
    ch1,ch2=p1['files'][ev]['chunks'],p2['files'][ev]['chunks']
    assert ch2[:len(ch1)-1]==ch1[:-1]                                                   # every full chunk is shared
    new=set(blobs(d))-set(before);new_events=[h for h in ch2 if h in new]
    assert len(new_events)<=len(ch2)-len(ch1)+1                                         # only the tail is stored again
    assert sum(blobs(d)[h] for h in new_events)<p2['files'][ev]['size']/2
    # a changed chunk is found by the audit and stops a restore
    victim=d/'v1014'/'recovery_blobs'/ch2[0];good=victim.read_bytes();victim.write_bytes(good[:-1]+(b'X' if good[-1:]!=b'X' else b'Y'))      # r44: it may end in X already
    r=run(d,'recovery-audit',c2['path'],ok=False);assert any(x.startswith('CHECKPOINT_BLOB_HASH:'+ev) for x in r['errors']),r
    r=run(d,'recovery-restore',c2['path'],'--dry-run',ok=False);assert any('CHECKPOINT_BLOB_HASH' in x for x in r['errors']),r
    victim.write_bytes(good)
    # restoring the earlier chunked checkpoint gives back its bytes, and the individual audits clean
    rr=run(d,'recovery-restore',c1['path']);assert rr['restored']
    import hashlib
    assert hashlib.sha256((d/ev).read_bytes()).hexdigest()==p1['files'][ev]['sha256']
    assert run(d,'whole-audit')['ok'] and run(d,'realtime-audit')['ok'] and run(d,'soul-identity-audit')['ok']

def test_chunk_list_must_be_hashes(tmp_path):
    import importlib
    sys.path.insert(0,str(ROOT/'src'))
    R=importlib.import_module('tukuyo_v1014.recovery')
    for bad in ([],['../../etc/passwd'],['A'*64],'x',None):
        try:R._chunked_bytes(tmp_path,{'chunks':bad});raise AssertionError(bad)
        except ValueError as e:assert str(e)=='CHECKPOINT_STORAGE'
