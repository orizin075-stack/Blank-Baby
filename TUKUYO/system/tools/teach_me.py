#!/usr/bin/env python3
"""r33: starts the child for a person who teaches it (TEACH_TUKUYO.bat, .command, .sh call this; OSHIEKATA.txt says how to use it).

It looks whether Python is new enough and has the one part it needs (cryptography; without it, an environment of its own is
made next to the child's data and the part is fetched from PyPI), checks the signature of the program, makes a child the
first time, and opens the teacher's screen (run_tukuyo.py g4-teacher). The child is kept in ~/.tukuyo/oshieru (TUKUYO_TEACH_DIR),
apart from any other individual; the record in ~/TUKUYO_KIROKU. No LLM is called and nothing is sent anywhere.
"""
import os,subprocess,sys
from pathlib import Path
SYSTEM=Path(__file__).resolve().parents[1];ANCHOR=SYSTEM.parent/'deliverables'/'TUKUYO_TRUST_ANCHOR.txt'
HOME=Path(os.environ.get('TUKUYO_TEACH_DIR') or Path.home()/'.tukuyo'/'oshieru');RECORD=Path.home()/'TUKUYO_KIROKU'

def run(*a,quiet=False):
    env={k:v for k,v in os.environ.items() if not k.startswith(('TUKUYO_LLM','TUKUYO_ANTHROPIC','TUKUYO_OPENAI','TUKUYO_GEMINI'))};env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    return subprocess.run([sys.executable,'-X','utf8','-B',*map(str,a)],cwd=SYSTEM,env=env,**({'capture_output':True,'text':True,'encoding':'utf-8','errors':'replace'} if quiet else {}))

NEEDS=41                                                        # of cryptography (requirements.txt)
def _has_it():
    """is the part there, and new enough? (r41: an older one was taken for enough)"""
    try:import cryptography;return int(str(cryptography.__version__).split('.')[0])>=NEEDS
    except (ImportError,AttributeError,ValueError):return False

def with_its_part(argv):
    """cryptography is there; or the same started with the environment that has it (its exit code)"""
    if _has_it():return None
    box=HOME.parent/'oshieru_python';py=box/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if Path(sys.prefix)==box:print('部品（cryptography）が入りませんでした。インターネットにつながっているか、たしかめてください。');return 1
    if not py.is_file() or subprocess.run([str(py),'-c',f'import cryptography as c;raise SystemExit(int(c.__version__.split(".")[0])<{NEEDS})'],capture_output=True).returncode:
        print('はじめてなので、部品を1つ入れます（cryptography。1分ほど。インターネットを使います）。',flush=True)
        import venv
        try:
            venv.create(box,with_pip=True,clear=True);subprocess.run([str(py),'-m','pip','install','-q','--disable-pip-version-check',f'cryptography>={NEEDS}'],check=True)
        except (subprocess.CalledProcessError,OSError):
            print('部品を入れられませんでした。インターネットにつながっているか、たしかめてください。だめなときは、つぎの 1 行をためしてから、もう一度開いてください。\n  '+sys.executable+' -m pip install --user cryptography');return 1
    return subprocess.call([str(py),'-X','utf8','-B',str(Path(__file__).resolve()),*argv])

def main(argv):
    if sys.version_info<(3,12):print(f'Python 3.12 以上がいります（いまは {sys.version.split()[0]}）。https://www.python.org/downloads/ から入れてください。');return 1
    code=with_its_part(argv)
    if code is not None:return code
    print('プログラムをたしかめています…',flush=True);r=run('tools/verify_release.py','.','--trusted-pubkey-file',ANCHOR,quiet=True)
    if r.returncode:print('ファイルが、配ったときと変わっています。もう一度ダウンロードして、新しいフォルダに展開してください。\n'+(r.stdout+r.stderr)[-400:]);return 1
    base=('run_tukuyo.py','--runtime-trust-file',ANCHOR,'--data',HOME)
    if not (HOME/'state'/'integration_state.json').is_file():
        print('子が生まれます…',flush=True);r=run(*base,'init','--individual-id','OSHIERU-001',quiet=True)
        if r.returncode:print('うまく生まれませんでした。下の文を送ってください。\n'+(r.stdout+r.stderr)[-800:]);return 1
    return run(*base,'g4-teacher','--record',RECORD).returncode

if __name__=='__main__':
    for x in (sys.stdout,sys.stderr):
        if hasattr(x,'reconfigure'):x.reconfigure(encoding='utf-8',errors='replace')
    try:raise SystemExit(main(sys.argv[1:]))
    except KeyboardInterrupt:print()
