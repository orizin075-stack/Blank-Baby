"""What the program needs of a system that is not there on Windows (r33; evidence_gen4/PERSON_AS_TEACHER_R33_2026-12-23.md).

Up to r32 no command ran on Windows: the first one stopped at 'import fcntl' in the old layers, which are kept as they were.
install() puts what they ask for in its place, on Windows only, before anything else is imported:

  fcntl            flock through LockFileEx, on a byte far behind the end of the file (a lock on Windows keeps others from
                   reading what is locked)
  os.O_DIRECTORY   a directory cannot be opened and forced to disk there: asked for one, os.open gives a file of its own
                   that is gone when it is closed
  UTF-8            files are read and written as UTF-8 whatever the language of Windows is: utf8_again() starts the same
                   command once more with -X utf8, and the processes it starts inherit it

limited() runs a process with limits of time and memory, through a job object (self_code.py).
"""
from __future__ import annotations
import os,sys

def install():
    if os.name!='nt' or 'fcntl' in sys.modules:return
    os.environ['PYTHONUTF8']='1'                                # for the processes it starts
    import ctypes,errno,msvcrt,tempfile,types,uuid
    from ctypes import wintypes as w
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    class Overlapped(ctypes.Structure):_fields_=[('Internal',ctypes.c_void_p),('InternalHigh',ctypes.c_void_p),('Offset',w.DWORD),('OffsetHigh',w.DWORD),('hEvent',w.HANDLE)]
    k.LockFileEx.argtypes=[w.HANDLE,w.DWORD,w.DWORD,w.DWORD,w.DWORD,ctypes.POINTER(Overlapped)];k.LockFileEx.restype=w.BOOL
    k.UnlockFileEx.argtypes=[w.HANDLE,w.DWORD,w.DWORD,w.DWORD,ctypes.POINTER(Overlapped)];k.UnlockFileEx.restype=w.BOOL
    m=types.ModuleType('fcntl','flock for Windows (tukuyo_common.windows)');m.LOCK_SH,m.LOCK_EX,m.LOCK_NB,m.LOCK_UN=1,2,4,8
    def flock(f,op):
        h=msvcrt.get_osfhandle(f if isinstance(f,int) else f.fileno());o=Overlapped(OffsetHigh=0x7fffffff)
        if op&m.LOCK_UN:
            if not k.UnlockFileEx(h,0,1,0,o) and ctypes.get_last_error()!=158:raise ctypes.WinError(ctypes.get_last_error())      # 158: it was not locked
            return
        if not k.LockFileEx(h,(2 if op&m.LOCK_EX else 0)|(1 if op&m.LOCK_NB else 0),0,1,0,o):
            e=ctypes.get_last_error()
            if e in (33,997):raise BlockingIOError(errno.EWOULDBLOCK,'locked by another process')
            raise ctypes.WinError(e)
    m.flock=flock;sys.modules['fcntl']=m
    if not hasattr(os,'O_DIRECTORY'):
        os.O_DIRECTORY=1<<30;plain=os.open
        def open_(path,flags,mode=0o777,*,dir_fd=None):
            if flags&os.O_DIRECTORY:
                if not os.path.isdir(path):raise NotADirectoryError(errno.ENOTDIR,'not a directory',str(path))
                return plain(os.path.join(tempfile.gettempdir(),'tukuyo-'+uuid.uuid4().hex),os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_BINARY|os.O_TEMPORARY)
            return plain(path,flags,mode,dir_fd=dir_fd)
        os.open=open_

def utf8_again(argv):
    """on Windows without UTF-8 mode: the same command with it, in a process of its own; its exit code (else None)"""
    if os.name!='nt' or sys.flags.utf8_mode:return None
    import subprocess
    return subprocess.call([sys.executable,'-X','utf8','-B',*argv],env={**os.environ,'PYTHONUTF8':'1'})

def limited(argv,data,seconds,memory,wall):
    """argv run with data on its input, within seconds of CPU, memory bytes, no process of its own, wall seconds:
    (exit code, output, errors, fault or None). It starts to work only when it reads its input, which it is given once it is
    in the job with the limits"""
    import ctypes,subprocess
    from ctypes import wintypes as w
    k=ctypes.WinDLL('kernel32',use_last_error=True);z=ctypes.c_size_t
    class Basic(ctypes.Structure):_fields_=[('PerProcessUserTimeLimit',ctypes.c_int64),('PerJobUserTimeLimit',ctypes.c_int64),('LimitFlags',w.DWORD),('MinimumWorkingSetSize',z),('MaximumWorkingSetSize',z),('ActiveProcessLimit',w.DWORD),('Affinity',z),('PriorityClass',w.DWORD),('SchedulingClass',w.DWORD)]
    class Extended(ctypes.Structure):_fields_=[('Basic',Basic),('Io',ctypes.c_uint64*6),('ProcessMemoryLimit',z),('JobMemoryLimit',z),('PeakProcessMemoryUsed',z),('PeakJobMemoryUsed',z)]
    k.CreateJobObjectW.restype=w.HANDLE;k.CreateJobObjectW.argtypes=[ctypes.c_void_p,w.LPCWSTR]
    k.SetInformationJobObject.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE];k.CloseHandle.argtypes=[w.HANDLE]
    job=k.CreateJobObjectW(None,None)
    if not job:return None,'','','RESOURCE_LIMITS_UNAVAILABLE'
    p=None
    try:
        x=Extended();x.Basic.LimitFlags=0x2|0x8|0x100|0x2000;x.Basic.PerProcessUserTimeLimit=int(seconds*10**7);x.Basic.ActiveProcessLimit=1;x.ProcessMemoryLimit=memory      # time, one process, memory, all gone when the job is closed
        if not k.SetInformationJobObject(job,9,ctypes.byref(x),ctypes.sizeof(x)):return None,'','','RESOURCE_LIMITS_UNAVAILABLE'
        env={n:os.environ[n] for n in ('SYSTEMROOT','WINDIR','TEMP','TMP') if n in os.environ}
        p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,creationflags=0x08000000)      # no window
        if not k.AssignProcessToJobObject(job,int(p._handle)):return None,'','','RESOURCE_LIMITS_UNAVAILABLE'
        try:out,err=p.communicate(data.encode(),timeout=wall)
        except subprocess.TimeoutExpired:return None,'','','TIMEOUT'
        return p.returncode,out.decode('utf-8','replace'),err.decode('utf-8','replace'),None
    finally:
        if p is not None and p.poll() is None:p.kill();p.communicate()
        k.CloseHandle(job)
