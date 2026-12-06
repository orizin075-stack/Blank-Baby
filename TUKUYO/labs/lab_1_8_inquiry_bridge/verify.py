from pathlib import Path
import hashlib,subprocess,sys,json,zipfile,tempfile
from check import verify as check
from public_proof import verify
B=Path(__file__).resolve().parent
def main():
    for n,h in json.loads((B/'MANIFEST.json').read_bytes()).items():assert hashlib.sha256((B/n).read_bytes()).hexdigest()==h,n
    from grid import run as grid
    assert grid()==json.loads((B/'grid.json').read_bytes())
    data=json.loads((B/'results.json').read_bytes());proof=json.loads((B/'public.json').read_bytes());assert check(data);verify(proof,data)
    ch=json.loads((B/'challenges.json').read_bytes());assert ch['before']['raw']==ch['after']['raw']==ch['clean']['raw']
    assert ch['before']['cut']['n']==4 and ch['after']['cut']['n']==5
    for k in ['stale_A','stale_B']:
        q=ch[k];assert q['row']['cost']>=40 and q['audit']['whole'] and q['audit']['replay']
    with zipfile.ZipFile(B/'TUKUYO_Endurance_Pilot_1_7.zip') as z:
        assert z.testzip() is None
        with tempfile.TemporaryDirectory() as td:
            z.extractall(td);entry,=Path(td).glob('*/check_logs.py');subprocess.run([sys.executable,'-B',str(entry)],check=True)
    print('PASS research bridge bundle')
if __name__=='__main__':main()
