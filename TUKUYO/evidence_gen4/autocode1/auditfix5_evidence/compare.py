"""Run on either extracted system, including v4; ordinary I/O interruption and fresh-process restart."""
import os,sys,json,shutil,tempfile,subprocess
from pathlib import Path
root=Path(sys.argv[1]).resolve();worker=sys.argv[2] if len(sys.argv)>2 else None
os.environ['TUKUYO_TEST_RUNTIME_ANCHOR']=str(root.parent/'deliverables/TUKUYO_TRUST_ANCHOR.txt')
sys.path[:0]=[str(root/'src'),str(root/'tests')]
from test_v1019 import init
from tukuyo_v1022 import canon
from tukuyo_g4 import runtime_store,own
from tukuyo_v1019 import transaction as tx
from unittest.mock import patch
import hashlib
if worker:
    d=Path(sys.argv[3])
    if worker=='cursor-fault':
        from tukuyo_common import atomic_fs
        write=atomic_fs.atomic_write_bytes
        def interrupted(p,*a,**kw):
            if Path(p)==canon.cursor_path(d):raise OSError('interrupt cursor write')
            return write(p,*a,**kw)
        canon.guard(d,'turn')
        with patch.object(atomic_fs,'atomic_write_bytes',interrupted):
            try:canon.note(d,'turn')
            except OSError:pass
    elif worker=='witness-fault':
        with patch.object(own,'witness_after_apply',side_effect=OSError('interrupt witness notification')):
            try:runtime_store.save(d,{'schema':'tukuyo.g4.learned/1','templates':{},'sha256':hashlib.sha256(b'{}').hexdigest()})
            except OSError:pass
    elif worker=='check-cursor':
        try:canon.guard(d,'identity-canon-status');canon.note(d,'identity-canon-status')
        except ValueError:pass
        print(json.dumps(canon.status(d)['state']))
    elif worker=='check-witness':
        tx.recover(d);print(json.dumps({'local':len(list((d/'g4/commits').glob('*.json'))),'external':own.witnessed(d).get('learned',0)}))
    sys.exit(0)
def call(what,d):
    return subprocess.check_output([sys.executable,'-B',__file__,str(root),what,str(d)],text=True).strip()
with tempfile.TemporaryDirectory() as td:
    t=Path(td);d=t/'d';init(d,'GENUINE');other=shutil.copytree(d,t/'learning')
    os.environ[canon.ENV]=str(t/'canon')
    canon.guard(d,'turn');canon.note(d,'turn');old=shutil.copytree(d,t/'backup')
    call('cursor-fault',d)
    current=json.loads(call('check-cursor',d));backup=json.loads(call('check-cursor',old));os.environ.pop(canon.ENV)
    os.environ[own.WITNESS_ENV]=str(t/'witness');call('witness-fault',other)
    print(json.dumps({'canon_after_restart':current,'older_backup':backup,'witness_after_restart':json.loads(call('check-witness',other))},indent=2))
