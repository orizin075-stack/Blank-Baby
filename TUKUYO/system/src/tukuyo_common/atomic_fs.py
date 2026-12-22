from __future__ import annotations
import json, os, re, signal, stat, tempfile, uuid
from pathlib import Path

TMP_TAG='.tukuyo-atomic-'

def _fsync_dir(path):
    p=Path(path)
    try:
        fd=os.open(str(p), os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
    except OSError:
        pass

def maybe_crash(point):
    """Test-only deterministic crash injection. Inert unless exact env point is set."""
    if os.environ.get('TUKUYO_CRASH_POINT','')==str(point):
        os.kill(os.getpid(), signal.SIGKILL)

def atomic_write_bytes(path, data, mode=None, crashpoint=None):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);b=bytes(data)
    if mode is None and p.is_file() and not p.is_symlink():mode=stat.S_IMODE(p.stat().st_mode)&0o777
    tmp=p.parent/(f'.{p.name}{TMP_TAG}{os.getpid()}-{uuid.uuid4().hex}')
    try:
        with os.fdopen(os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o666 if mode is None else mode),'wb') as f:
            if crashpoint and os.environ.get('TUKUYO_CRASH_POINT')==f'{crashpoint}:mid_tmp':
                cut=max(1,len(b)//2) if b else 0
                f.write(b[:cut]);f.flush();os.fsync(f.fileno());maybe_crash(f'{crashpoint}:mid_tmp')
            f.write(b);f.flush();os.fsync(f.fileno())
        if mode is not None: os.chmod(tmp,mode)
        if crashpoint: maybe_crash(f'{crashpoint}:after_tmp_fsync')
        os.replace(tmp,p);_fsync_dir(p.parent)
        if mode is not None: os.chmod(p,mode)
        if crashpoint: maybe_crash(f'{crashpoint}:after_replace')
        return p
    finally:
        # Normal exceptions should not strand temp files. SIGKILL intentionally does.
        try:
            if tmp.exists(): tmp.unlink()
        except OSError: pass

def write_state(path,data):
    """r26: a state file is replaced whole. A process stopped while it writes leaves the old file or the new one, never
    an empty or a torn one (an individual whose body file was empty could not go on). Inside a transaction, which works
    on its own copy of the tree and makes it durable when it commits, the copy is not forced to disk."""
    p=Path(path)
    if os.environ.get('TUKUYO_CRASH_POINT'):return atomic_write_bytes(p,data,crashpoint='state:'+p.name)
    try:
        from tukuyo_v1019.transaction import ACTIVE
        copy=ACTIVE.get()
    except ImportError:copy=False
    if not copy:return atomic_write_bytes(p,data)
    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.parent/(f'.{p.name}{TMP_TAG}{os.getpid()}-{uuid.uuid4().hex}')
    tmp.write_bytes(bytes(data));os.replace(tmp,p);return p

def atomic_write_text(path, text, encoding='utf-8', mode=None, crashpoint=None):
    return atomic_write_bytes(path,str(text).encode(encoding),mode=mode,crashpoint=crashpoint)

def atomic_write_json(path,obj,canon=None,crashpoint=None):
    if canon is None:
        raw=json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
    else:
        raw=canon(obj)+b'\n'
    return atomic_write_bytes(path,raw,crashpoint=crashpoint)

def durable_unlink(path):
    p=Path(path)
    try:p.unlink()
    except FileNotFoundError:return False
    _fsync_dir(p.parent);return True

def is_atomic_temp(name):
    return bool(re.fullmatch(r'\..+\.tukuyo-atomic-[0-9]+-[0-9a-f]{32}',name))

def cleanup_orphan_temps(root):
    root=Path(root);removed=[]
    if not root.exists():return removed
    for p in root.rglob('*'):
        if p.is_file() and is_atomic_temp(p.name):
            try:p.unlink();removed.append(str(p.relative_to(root)))
            except OSError:pass
    return removed
