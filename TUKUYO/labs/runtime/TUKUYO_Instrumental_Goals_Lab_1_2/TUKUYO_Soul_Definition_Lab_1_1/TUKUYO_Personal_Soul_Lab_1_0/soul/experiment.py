"""Paired history intervention, restart, donor and out-of-range controls. Takes a NEW directory."""
import sys,subprocess,json,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from life import discover,rehearse,apply,start,dump,cli
from memory import recall,require,read,sha
from reflection import explain
HERE=Path(__file__).resolve().parent
def worker(root,arm):
    home=root/arm;rehearse(home,arm=='experienced')
    subprocess.run([sys.executable,'-B',__file__,'probe',str(root),arm],check=True)
def probe(root,arm):
    home=root/arm;panel=read(HERE/'panel.json')
    ins=[x['source'].encode() for x in panel]+[b'x\ry',b'x\r\ny\nz',b'\xff\xfe',b'no newline']
    out=root/(arm+'-outputs');rows=apply(home,ins,out);require(len(rows)==16,'PANEL_COUNT')
    require(all(x['chosen'] is None and x['reason']=='OUTSIDE_TESTED_FORMAT' for x in rows[12:]),'OUT_OF_SCOPE')
    # Replay reflects a committed decision, not a string generated to justify the selection.
    for i,r in enumerate(rows[:12]):
        positive=i%2==1 and arm=='experienced';require(r['chosen']==('byte_copy' if positive else 'text_copy'),'CHOICE')
        require(r['matched']==(arm=='experienced' or i%2==0),'ACTUAL_BYTES')
    why=[explain(home,rows[i]['decision']) for i in (0,1)]
    require([x['experience_changed_action'] for x in why]==[False,arm=='experienced'],'COUNTERFACTUAL')
    dump(out/'reasons.json',why)
def main(root):
    root.mkdir();discover(root/'prefix','SOUL-CONTINUITY')
    for arm in ('experienced','withheld'):shutil.copytree(root/'prefix',root/arm)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda arm:subprocess.run([sys.executable,'-B',__file__,'train',str(root),arm],check=True),('experienced','withheld')))
    other=root/'other';discover(other,'SOUL-CONTINUITY');recall(other)
    genuine=(other/'personal-cue.json').read_bytes();shutil.copyfile(root/'experienced/personal-cue.json',other/'personal-cue.json')
    before=sha((other/'individual/v977/UNIFIED_STATE.json').read_bytes())
    try:apply(other,[b'foreign\r\ncontrol'],root/'foreign-out')
    except ValueError as e:require(str(e)=='NOT_MY_SIGNED_CUE','FOREIGN_REFUSAL_TYPE')
    else:raise ValueError('FOREIGN_MEMORY_ADOPTED')
    require(not (root/'foreign-out').exists() and before==sha((other/'individual/v977/UNIFIED_STATE.json').read_bytes()),'FOREIGN_SIDE_EFFECT')
    (other/'personal-cue.json').write_bytes(genuine);recall(other)
    results={}
    for arm in ('experienced','withheld'):
        rows=read(root/(arm+'-outputs')/'choices.json');results[arm]={'success':sum(r.get('matched',False) for r in rows),'tested_in_scope':12,'not_executed_outside_scope':sum(r['chosen'] is None for r in rows),'choices':[r['chosen'] for r in rows[:12]]}
    dump(root/'result.json',{'arms':results,'identical_start':True,'same_named_foreign_refused':True,'panel_sha256':sha((HERE/'panel.json').read_bytes())})
if __name__=='__main__':
    if len(sys.argv)==2:main(Path(sys.argv[1]))
    elif sys.argv[1]=='train':worker(Path(sys.argv[2]),sys.argv[3])
    elif sys.argv[1]=='probe':probe(Path(sys.argv[2]),sys.argv[3])
    else:raise SystemExit('usage: experiment.py NEW-DIR')
