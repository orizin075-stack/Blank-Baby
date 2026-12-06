from pathlib import Path
import json,sys,subprocess,shutil,signal,hashlib
B=Path(__file__).resolve().parent
def run(base,work):
    import native
    from commit19 import commit
    native.load(base);h=work/'continuity';shutil.copytree(work/'101-repeat',h)
    def add(p):return native.step(p,{'101':4,'110':3},'adaptive',{'101':False,'110':True},{'101':False,'110':True})
    def n(p):return len(native.get(p/'individual'))
    def fresh_audit():
        r=json.loads(subprocess.check_output([sys.executable,'-B',str(B/'native.py'),str(base),str(h),'audit']))
        assert r['whole'] and r['replay']
        return len(r['reports'])
    def child(expected,cut):
        pr=subprocess.run([sys.executable,'-B',__file__,'worker',str(base),str(h),str(expected),cut],capture_output=True,text=True)
        assert pr.returncode==-signal.SIGKILL,(pr.returncode,pr.stderr)
    child(2,'before');pre=fresh_audit();assert pre==2
    child(2,'after');post=fresh_audit();assert post==3
    # A further transaction must preserve the staged file alias from the previous record.
    assert commit(h,add,3,n)['method']=='pin';last=fresh_audit();assert last==4
    try:commit(h,add,3,n)
    except ValueError as e:assert str(e)=='STALE_STEP'
    else:raise AssertionError('repeat accepted')
    return dict(before=pre,after=post,further=last,duplicate_rejected=True)
if __name__=='__main__':
    if sys.argv[1]=='worker':
        import native
        from commit19 import commit
        _,_,b,h,num,cut=sys.argv;native.load(Path(b))
        commit(Path(h),lambda p:native.step(p,{'101':4,'110':3},'adaptive',{'101':False,'110':True},{'101':False,'110':True}),int(num),lambda p:len(native.get(p/'individual')),cut)
    else:print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2]))))
