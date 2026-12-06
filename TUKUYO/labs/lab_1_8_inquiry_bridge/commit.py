"""All effects must be inside the experimental individual. Linux filesystem with renameat2."""
import os,fcntl,ctypes,shutil,signal
from pathlib import Path
from contextlib import contextmanager
@contextmanager
def owner_lock(h,exclusive):
    h=h.resolve()
    with (h.parent/('.'+h.name+'.inquiry.lock')).open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH);yield
def commit(h,perform,expected,index,stop=None):
    h=h.resolve();stage=h.parent/('.'+h.name+'.inquiry.pending')
    with owner_lock(h,True):
        if stage.exists():shutil.rmtree(stage)
        if expected is not None and index(h)!=expected:raise ValueError('STALE_STEP')
        shutil.copytree(h,stage)
        try:
            out=perform(stage)
            if stop=='before':os.kill(os.getpid(),signal.SIGKILL)
            libc=ctypes.CDLL(None,use_errno=True);swap=libc.renameat2
            if swap(-100,os.fsencode(stage),-100,os.fsencode(h),2)!=0:
                err=ctypes.get_errno();raise OSError(err,os.strerror(err))
            if stop=='after':os.kill(os.getpid(),signal.SIGKILL)
            return out
        finally:
            if stage.exists():shutil.rmtree(stage)
