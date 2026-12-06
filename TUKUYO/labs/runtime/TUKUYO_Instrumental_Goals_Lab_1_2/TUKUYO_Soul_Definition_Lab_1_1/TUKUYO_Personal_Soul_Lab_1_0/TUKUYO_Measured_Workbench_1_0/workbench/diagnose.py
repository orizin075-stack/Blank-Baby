"""Bounded follow-up experiment. Test a line-ending hypothesis without editing the learner's memory."""
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def contrast(root,samples,round_number):
    # Begin only when observations for one action actually disagree.
    yes=[];no=[]
    for d in sorted(samples.glob(f'{round_number}-*')):
        if not d.is_dir():continue
        a=(d/'source').read_bytes();b=(d/'output').read_bytes()
        (yes if a==b else no).append(a)
    if not yes or not no:return {'triggered':False}
    root.mkdir(exist_ok=False);observations=[]
    texts=[('matching-sample',yes[0]),('nonmatching-sample',no[0]),('reserved','別の品目\n12 units\n終'.encode())]
    for idx,(origin,content) in enumerate(texts):
        atoms=content.decode('utf8').splitlines()
        if len(atoms)<2:return {'triggered':True,'supported':False,'reason':'not enough lines to vary the delimiter'}
        for kind,separator in [('LF','\n'),('CRLF','\r\n')]:
            for op in ('text_copy','byte_copy'):
                d=root/f'{idx}-{kind}-{op}';d.mkdir()
                src=d/'source';dst=d/'output';src.write_bytes(separator.join(atoms).encode())
                subprocess.run([sys.executable,'-B',str(HERE/'task.py'),op,str(src),str(dst)],check=True)
                receipt=json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'meter.py'),str(src),str(dst)]))
                observations.append(dict(origin=origin,delimiter=kind,method=op,**receipt))
    supported=all(v['byte_equal']==(v['method']=='byte_copy' or v['delimiter']=='LF') for v in observations)
    return {'triggered':True,'tested_factor':'line_delimiter','supported':supported,'trials':observations,'learner_history_modified_by_diagnostic':False}
