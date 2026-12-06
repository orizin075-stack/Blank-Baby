"""Fresh native individual and counterfactual branches; never exports private keys."""
from pathlib import Path
import io,json,zipfile,subprocess,sys,time,hashlib
def run(scratch):
    here=Path(__file__).resolve().parent;src=here/'TUKUYO_Contrast_Lab_1_5.zip';data=src.read_bytes()
    assert hashlib.sha256(data).hexdigest()=='fdca6df7fa91ce6e375cf90274b39f175333b887b1ecbeb0968119597e563466'
    scratch.mkdir(parents=True);t=time.monotonic()
    for version in ('1_4','1_3','1_2'):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            child,=[n for n in z.namelist() if n.endswith(version+'.zip')];data=z.read(child)
    with zipfile.ZipFile(io.BytesIO(data)) as z:z.extractall(scratch/'source')
    entry,=(scratch/'source').glob('*/TUKUYO_Soul_Definition_Lab_1_1/model/experiment.py')
    root=scratch/'individuals';p=subprocess.run([sys.executable,'-B',str(entry.resolve()),str(root.resolve())],capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stderr[-4000:])
    print(json.dumps(dict(elapsed_s=time.monotonic()-t,**json.loads((root/'summary.json').read_bytes())),indent=2))
if __name__=='__main__':run(Path(sys.argv[1]))
