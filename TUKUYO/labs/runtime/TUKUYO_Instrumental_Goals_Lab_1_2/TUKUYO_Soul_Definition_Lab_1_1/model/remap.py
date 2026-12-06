"""Identical owner, value, inputs and left/right labels; swap the consequence of pressing them."""
from pathlib import Path
import sys,shutil,subprocess,json
from soul import history,HERE,require,write
def remap(trained,out):
    out.mkdir()
    for task in ('left-self','right-self'):
        h=out/task;shutil.copytree(trained,h)
        # The ablation probe in the copied prefix was read-only with respect to learned weights.
        require(history(h)[0]==(1,3),'WRONG_START_PRIORITY')
        subprocess.run([sys.executable,'-B',str(HERE/'soul.py'),'act',str(h),'2','2','--task',task,'--withhold'],check=True,stdout=subprocess.DEVNULL)
        _,_,_,_,rows=history(h);r=rows[-1];require(r['choice']==('right' if task=='left-self' else 'left'),'MOTOR_PERSEVERATION')
        require(r['readback']['payload']['data']['entrusted']['loss']==0,'ENTRUSTED_RECORD_LOST')
    print('same priority, reversed motor actions: OK')
if __name__=='__main__':remap(Path(sys.argv[1]),Path(sys.argv[2]))
