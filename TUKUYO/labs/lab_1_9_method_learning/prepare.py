import sys,subprocess,json,shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def prepare(base,work):
    base=base.resolve();work=work.resolve();work.mkdir(parents=True)
    rt=base/'runtime';par=base/'TUKUYO_Inquiry_Bridge_1_8';entry,=rt.glob('*/TUKUYO_Soul_Definition_Lab_1_1/model/soul.py')
    founder=work/'founder';subprocess.run([sys.executable,'-B',str(entry),'new',str(founder)],check=True)
    def train(m):
        h=work/('seed'+m);shutil.copytree(founder,h)
        for c,w in [('101','size'),('110','size'),('101','size_and_load' if m=='101' else 'size'),('110','lane' if m=='110' else 'size')]:
            subprocess.run([sys.executable,'-B',str(par/'lab.py'),str(rt),str(h),'step','--offer',json.dumps({c:0}),'--world',w],check=True,stdout=subprocess.DEVNULL)
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(train,('101','110')))
if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
