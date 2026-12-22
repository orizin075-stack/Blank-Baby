#!/usr/bin/env python3
"""v1022.9.1: stop the real-time life from outside at random moments, again and again, and check that it goes on as itself.

  realtime_kill_test.py --work WORK --runtime-trust-file ANCHOR [--kills 40] [--seed 0] [--target-seconds 240]
                        [--beat-seconds 1] [--out report.json]

The same tool as the 24-hour run (tools/realtime_life.py) lives one individual with short beats. A process group is
started for a segment and killed with SIGKILL after a random wait (0.5 to 6 s, so most kills land inside a command: a
signed tick, a solve, an audit, the lesson, a checkpoint, a canon line), as a restart of the work environment would.
The next call goes on at once. After the kills the run is lived to its end without them, the seven gates are read from
its report, and the record and the individual are audited once more from outside.

A pass: every gate of the run passes (with the kills counted as unplanned stops), every stop recorded, every resume
anchor in the final record, and the audits after the end pass. No parent is asked (cost 0).
"""
from __future__ import annotations
import argparse,json,os,random,signal,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];LIFE=HERE/'tools'/'realtime_life.py'

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--work',required=True);ap.add_argument('--runtime-trust-file')
    ap.add_argument('--kills',type=int,default=40);ap.add_argument('--seed',type=int,default=0)
    ap.add_argument('--target-seconds',type=int,default=240);ap.add_argument('--beat-seconds',type=float,default=1.0)
    ap.add_argument('--min-wait',type=float,default=0.5);ap.add_argument('--max-wait',type=float,default=6.0)
    ap.add_argument('--out')
    ap.add_argument('--teach-every',type=int,default=0);ap.add_argument('--teach-offset',type=int,default=40);ap.add_argument('--teach-limit',type=int,default=0)
    ap.add_argument('--reflect-every',type=int,default=0);ap.add_argument('--soul-every',type=int,default=0);ap.add_argument('--auto-code',action='store_true')
    ap.add_argument('--beg-every',type=int,default=0);ap.add_argument('--notebook',action='append',default=[])
    a=ap.parse_args();work=Path(a.work).resolve();rng=random.Random(a.seed)
    keys=Path(tempfile.mkdtemp(prefix='tukuyo-kill-witness-'))
    subprocess.run([sys.executable,'-B',str(HERE/'tools'/'realtime_witness.py'),'keygen','--out-dir',str(keys)],check=True,capture_output=True)
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    for k in list(env):
        if k.startswith(('TUKUYO_ANTHROPIC','TUKUYO_OPENAI','TUKUYO_GEMINI','TUKUYO_LLM','TUKUYO_CANON')):env.pop(k)
    base=[sys.executable,'-B',str(LIFE),'--work',str(work),'--target-seconds',str(a.target_seconds),'--beat-seconds',str(a.beat_seconds),
          '--lesson-beat','5','--inventory-every','5','--checkpoint-every','7',
          '--witness-key',str(keys/'realtime_witness.key'),'--witness-trust-file',str(keys/'realtime_witness.pub')]
    if a.runtime_trust_file:base+=['--runtime-trust-file',str(a.runtime_trust_file)]
    if a.teach_every:base+=['--teach-every',str(a.teach_every),'--teach-offset',str(a.teach_offset)]+(['--teach-limit',str(a.teach_limit)] if a.teach_limit else [])
    if a.reflect_every:base+=['--reflect-every',str(a.reflect_every)]+(['--auto-code'] if a.auto_code else [])
    if a.soul_every:base+=['--soul-every',str(a.soul_every)]
    if a.beg_every:base+=['--beg-every',str(a.beg_every)]+[x for f in a.notebook for x in ('--notebook',str(Path(f).resolve()))]
    def call(seconds,kill_after=None):
        p=subprocess.Popen([*base,'--segment-seconds',str(seconds)],cwd=HERE,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                           start_new_session=True)
        if kill_after is None:
            out,err=p.communicate(timeout=3600);return {'returncode':p.returncode,'killed':False,'stderr':err.decode()[-300:]}
        try:
            p.wait(timeout=kill_after);out,err=p.communicate();return {'returncode':p.returncode,'killed':False,'stderr':err.decode()[-300:]}
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL);p.wait();return {'returncode':p.returncode,'killed':True,'after_seconds':round(kill_after,2)}
    t0=time.time();calls=[]
    first=call(4.0);calls.append({'kind':'setup',**first})                       # the individual is made without a kill
    if first['returncode']!=0:raise SystemExit('setup failed: '+first['stderr'])
    kills=0
    for _ in range(a.kills):
        r=call(30.0,kill_after=rng.uniform(a.min_wait,a.max_wait));calls.append({'kind':'kill',**r});kills+=bool(r.get('killed'))
        if not r.get('killed') and r['returncode']!=0:break
    for _ in range(100):                                                           # lived to its end without kills
        st=json.loads((work/'life.json').read_text(encoding='utf-8'))
        if st.get('finished'):break
        r=call(60.0);calls.append({'kind':'finish',**r})
        if r['returncode']!=0:break
    st=json.loads((work/'life.json').read_text(encoding='utf-8'))
    rep=json.loads((work/'report.json').read_text(encoding='utf-8')) if (work/'report.json').is_file() else {}
    after={}
    for cmd in ('whole-audit','soul-identity-audit','identity-canon-audit','realtime-audit'):
        q=subprocess.run([sys.executable,'-B',str(HERE/'run_tukuyo.py'),*(['--runtime-trust-file',str(a.runtime_trust_file)] if a.runtime_trust_file else []),
                          '--data',str(work/'individual'),cmd],cwd=HERE,env={**env,'TUKUYO_CANON':str(work/'canon')},capture_output=True,text=True)
        try:after[cmd]=bool(json.loads(q.stdout).get('ok'))
        except ValueError:after[cmd]=False
    stops=st.get('unplanned_stops',[])
    resume_anchors=[x for x in rep.get('anchors',[]) if str(x.get('name','')).startswith('resume_')]
    out={'schema':'tukuyo.realtime_kill_test/1','seed':a.seed,'kills_asked':a.kills,'kills_done':kills,
         'segments_ended_by_themselves':sum(1 for c in calls if c['kind']=='kill' and not c.get('killed')),
         'unplanned_stops_recorded':len(stops),'torn_beat_lines_cut':sum(1 for s in stops if s.get('torn_beat_bytes_cut')),
         'longest_stop_seconds':max((s.get('seconds_since_last_beat') or 0 for s in stops),default=0),
         'resume_anchors':len(resume_anchors),'beats':rep.get('beats'),'finished':bool(st.get('finished')),
         'gate':rep.get('gate'),'run_ok':rep.get('ok'),'crashes':st.get('crashes',[]),'failed_commands':rep.get('failed_commands'),
         'audits_after':after,'seconds':round(time.time()-t0,1),
         'kill_points_seconds':[c.get('after_seconds') for c in calls if c.get('killed')]}
    out['ok']=bool(out['finished'] and out['run_ok'] and all(after.values()) and out['unplanned_stops_recorded']==kills
                   and out['resume_anchors']==kills and not out['crashes'])
    text=json.dumps(out,ensure_ascii=False,indent=1)
    if a.out:Path(a.out).write_text(text+'\n',encoding='utf-8')
    print(text)

if __name__=='__main__':main()
