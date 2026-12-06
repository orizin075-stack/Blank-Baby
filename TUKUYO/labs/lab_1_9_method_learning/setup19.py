import hashlib,sys,zipfile,subprocess
from pathlib import Path
B=Path(__file__).resolve().parent
def install(root):
    z=B/'TUKUYO_Inquiry_Bridge_1_8.zip'
    if hashlib.sha256(z.read_bytes()).hexdigest()!='443a85403cee34271fe010450d9ba09084b2ef049e29dcfe64ab0f7ae882e3c5':raise ValueError('parent sha')
    root.mkdir(parents=True)
    with zipfile.ZipFile(z) as f:
        assert f.testzip() is None;f.extractall(root)
    par=root/'TUKUYO_Inquiry_Bridge_1_8';subprocess.run([sys.executable,'-B',str(par/'verify.py')],check=True)
    subprocess.run([sys.executable,'-B',str(par/'install.py'),str(root/'runtime')],check=True)
if __name__=='__main__':install(Path(sys.argv[1]))
