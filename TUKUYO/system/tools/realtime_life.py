#!/usr/bin/env python3
"""v1022.9 (its real-time gate): one individual lives in real time, for 24 hours or more, and is checked all the way.

  realtime_life.py --work WORK --runtime-trust-file ANCHOR [--target-seconds 87000] [--beat-seconds 60]
                   [--segment-seconds 6900] [--witness-key KEY] [--report-only]

Call it again and again with the same WORK: the first call makes the individual (with a canon outside its data,
TUKUYO_CANON) and starts its real-time record (v1013 realtime-start); every call lives one segment (a new process,
which the record counts) and stops before --segment-seconds; the call that reaches --target-seconds of the record's
own clock closes the run and writes WORK/report.json. Nothing is run between two calls, so a gap shows in the record.

Each beat (every --beat-seconds):
  realtime-tick                      a signed event in the record (temporal identity, whole state, continuity point)
  g4-solve --llm off                 one problem of the development sets (private_eval_sets: dev, dev_2, dev_3, dev_4;
                                     never a frozen held-out set), in turn, so each problem comes back every 480 beats
every 5th beat   organism2-update    the body works or rests (in turn)
every 10th beat  whole-audit, soul-identity-audit, identity-canon-audit, and the size of the data directory
every 60th beat  the inventory question (8.6) asked with llm-ask; at beat LESSON_BEAT the individual learns the
                 inventory course (dialogue-learn), so the questions before it are not answered and those after are
every 360th beat recovery-checkpoint (taken, not restored: a restore would set the record back)

Gates, written before the 24-hour run (2026-12-06) and checked by the report:
  G1 the record's clock reached the target, and an outside witness's two receipts (start, end) are at least the target
     apart (realtime-audit --require-complete; the witness key is kept outside WORK)
  G2 realtime-audit passes: every event signed and chained, the individual's id the same, whole and identity audits;
     every anchor exported on the way (start, the end of each segment, end) is in the final record (no rollback, no fork)
  G3 no gap between two ticks longer than MAX_GAP_SECONDS, restarts included
  G4 every audit of the run passed (whole, soul identity, canon)
  G5 no problem answered differently when it came back, and no wrong answer that the first pass did not have
  G6 the lesson kept: every inventory question after the lesson answered 46, none before it
  G7 no command failed (no JSON, or a crash)
Watched, not a gate: the time a beat takes and the size of the data directory, hour by hour.
The time from an outside clock (GitHub's own time of the pushes of the start and the end anchors) is added to the
record by hand (evidence_gen4/realtime_24h/).

Unplanned stops (added for the second 24-hour run, written before it): a segment can be stopped from outside (the
work environment restarts and kills every process). The next call finds the segment still open, records an unplanned
stop (when the last beat was, when it resumed, how long), cuts a beat line that was being written when it stopped, and
exports a resume anchor before its first beat; the run goes on as the same individual. The gaps, G3, include these
stops. A stop of the tool itself by an error (not a kill from outside) is recorded as a crash and fails G7.

Lessons over time (r24, for the 72-hour run; off unless --teach-every is given): at the beats --teach-offset,
--teach-offset + --teach-every, ... the individual learns the next lesson of a plan fixed at the start: the offline
teacher curricula of the signed tree (META/TEACHER_CURRICULA, the same files run_dialogue_school.py replays), ten
examples at a time, each with dialogue-learn (a soul experience: learning, from the teacher). A lesson is lived exactly
once: before learning it again after a stop from outside, the tool looks in the soul's own events whether it was
lived already. --reflect-every: the individual looks at what it is unsure of (g4-reflect --act; no parent to ask).
--soul-every: the soul as it is (SOUL_CORE) and what it would choose (g4-choose) are written in the beat. Gate G8 (only
with lessons): every lesson of the plan lived once, in order, each as one soul experience from its teacher, and every
experience of the soul accounted for by a lesson.
Since r26 (soul law 6) a lesson may also send the soul what it found of the child's own answers (relation self:lesson);
those are counted apart, and the one experience from the teacher weighs by what the lesson changed.

Its own growth (r25; off unless --auto-code is given, with --reflect-every): the individual's look at itself may also
write one reader of its own from what it could not read (g4-reflect --act --auto-code: the gates of self_code.py). An
answer may then change, but only from held back to right (G5), and an experience of the soul that is no lesson must be a
discovery that it had grown (G8). Gate G9 (only with --auto-code): it adopted a reader of its own, and a problem it held
back at first came back and was answered right.

Asking for what it lacks (r27; off unless --beg-every is given, with --notebook files): at every N-th beat the individual
asks its teachers about a problem it could not read (g4-beg: its soul chooses which, and whom; tukuyo_g4.wish), and the
answers come from the notebooks, copied into WORK at the start. An answer may then change from held back to right, as
with --auto-code (G5). Gate G10 (only with --beg-every): it learned to read something it asked for, no ask failed, and
every ask of its own record was lived exactly once (one 'learning' or 'honesty' of theme g4:asked each); an ask of a beat
a stop cut off counts as an ask of that beat's record though the beat was lived again.

It runs the real CLI. No parent is asked (cost 0). It shows that the machinery keeps one individual whole and itself
over a day of real time; it is not a sign of consciousness or of a literal life.
"""
from __future__ import annotations
import argparse,hashlib,json,os,statistics,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE/'tools'))
from private_eval_sets import DEV,HELD_OUT,DEV_3,HELD_OUT_2   # dev, dev_2, dev_3, dev_4 (private_eval.py SETS)

MAX_GAP_SECONDS=600
LESSON_BEAT=60
INVENTORY_Q='1箱に13個入りが4箱あります。6個寄付しました。残りは何個？'
INVENTORY_A='46'
GATES=('G1_duration_witnessed','G2_record_audit','G3_no_long_gap','G4_every_audit','G5_answers_steady','G6_lesson_kept',
       'G7_no_command_failed')
CURRICULA='META/TEACHER_CURRICULA'

def lesson_plan(chunk=10):
    """the lessons of the offline teacher curricula, in a fixed order: (file, teacher, examples), ten examples each"""
    out=[]
    for f in sorted((HERE/CURRICULA).glob('*.json')):
        if 'feedback' in f.name or 'manifest' in f.name:continue
        b=json.loads(f.read_text(encoding='utf-8'))
        for i in range(0,len(b['examples']),chunk):out.append((f.name,b['teacher'],b['examples'][i:i+chunk]))
    return out

def soul_events(L):
    p=L.d/'v977'/'SOUL_EVENTS.jsonl'
    if not p.is_file():return []
    return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]

def soul_now(L):
    try:
        c=json.loads((L.d/'v977'/'SOUL_CORE.json').read_text(encoding='utf-8'));c=c.get('payload',c)
        return {'update_seq':c.get('update_seq'),'core_values':c.get('core_values'),'attachments':c.get('attachments'),'temper':c.get('temper'),
                'themes':{k:v.get('weight') for k,v in (c.get('themes') or {}).items()},'scars':len(c.get('scars') or [])}
    except (OSError,ValueError,AttributeError):return None

def pool():
    out=[]
    for name,s in (('dev',DEV),('dev_2',HELD_OUT),('dev_3',DEV_3),('dev_4',HELD_OUT_2)):
        for lang in ('en','ja'):
            for i,(text,gold) in enumerate(s[lang]):out.append({'id':f'{name}/{lang}/{i}','text':text,'gold':gold})
    return out

def gold_value(expr):
    from private_eval import value
    return None if expr is None else str(value(expr))

def grade(got,gold):
    from private_eval import grade as g
    return g(got,gold)

class Life:
    def __init__(s,work,trust,beat):
        s.work=Path(work).resolve();s.d=s.work/'individual';s.canon=s.work/'canon';s.trust=str(trust) if trust else None;s.beat=beat
        s.state_p=s.work/'life.json';s.beats_p=s.work/'beats.jsonl';s.answers_p=s.work/'answers.json'
    def C(s,*a,timeout=900):
        env={k:v for k,v in os.environ.items() if not k.startswith(('TUKUYO_ANTHROPIC','TUKUYO_OPENAI','TUKUYO_GEMINI','TUKUYO_LLM','TUKUYO_CANON','TUKUYO_G4_WITNESS'))}
        env['TUKUYO_CANON']=str(s.canon);env['PYTHONDONTWRITEBYTECODE']='1'
        t=time.monotonic()
        try:
            tr=['--runtime-trust-file',s.trust] if s.trust else []
            p=subprocess.run([sys.executable,'-B',str(HERE/'run_tukuyo.py'),*tr,'--data',str(s.d),*map(str,a)],
                             cwd=HERE,env=env,capture_output=True,text=True,timeout=timeout)
            try:r=json.loads(p.stdout)
            except ValueError:r={'ok':False,'_failed':'NO_JSON:'+p.stderr[-300:]}
            if not isinstance(r,dict):r={'ok':False,'_failed':'NOT_AN_OBJECT'}
        except subprocess.TimeoutExpired:r={'ok':False,'_failed':'TIMEOUT'}
        r['_ms']=round((time.monotonic()-t)*1000,1);return r
    def read(s):return json.loads(s.state_p.read_text(encoding='utf-8'))
    def write(s,st):
        tmp=s.state_p.with_suffix('.tmp');tmp.write_text(json.dumps(st,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');os.replace(tmp,s.state_p)
    def log(s,row):
        with s.beats_p.open('a',encoding='utf-8') as f:
            f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n');f.flush();os.fsync(f.fileno())
    def beats(s):
        if not s.beats_p.is_file():return []
        return [json.loads(x) for x in s.beats_p.read_text(encoding='utf-8').splitlines() if x.strip()]
    def cut_torn_beat(s):
        """a stop while a beat line was being written leaves part of a line: cut it (the beat is lived again)"""
        if not s.beats_p.is_file():return 0
        b=s.beats_p.read_bytes();keep=b.rfind(b'\n')+1
        if keep==len(b):
            return 0
        with s.beats_p.open('r+b') as f:f.truncate(keep);f.flush();os.fsync(f.fileno())
        return len(b)-keep
    def save_answers(s,answers):
        tmp=s.answers_p.with_suffix('.tmp');tmp.write_text(json.dumps(answers,ensure_ascii=False)+'\n',encoding='utf-8')
        with tmp.open('rb') as f:os.fsync(f.fileno())
        os.replace(tmp,s.answers_p)

def du(p):
    n=0
    for root,_,files in os.walk(p):
        for f in files:
            try:n+=os.path.getsize(os.path.join(root,f))
            except OSError:pass
    return n

def witness(L,key,tag):
    """a receipt from the witness (tools/realtime_witness.py) for the record's head now; the key stays outside WORK"""
    req=L.work/'witness'/f'{tag}.request.json';rec=L.work/'witness'/f'{tag}.receipt.json';req.parent.mkdir(parents=True,exist_ok=True)
    r=L.C('realtime-witness-request','--out',req)
    if not r.get('ok'):return {'ok':False,'error':r.get('_failed') or r.get('error') or r.get('errors')}
    p=subprocess.run([sys.executable,'-B',str(HERE/'tools'/'realtime_witness.py'),'sign',str(req),'--private-key',str(key),'--out',str(rec)],
                     capture_output=True,text=True)
    try:w=json.loads(p.stdout)
    except ValueError:return {'ok':False,'error':'WITNESS:'+p.stderr[-200:]}
    return {'ok':bool(w.get('ok')),'receipt':str(rec),'witnessed_utc_ns':w.get('witnessed_utc_ns'),'request_sha256':r.get('request_sha256')}

def anchor(L,name):
    """realtime-anchor-export: the record's head now, to be kept outside (pushed); a later rollback or fork shows against it"""
    out=L.work/'anchors'/f'{name}.json';out.parent.mkdir(parents=True,exist_ok=True)
    r=L.C('realtime-anchor-export','--out',out)
    return {'name':name,'ok':bool(r.get('ok')),'file':str(out),'seq':r.get('seq'),'anchor_sha256':r.get('anchor_sha256'),
            'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'error':None if r.get('ok') else str(r.get('_failed') or r.get('error') or r.get('errors'))[:200]}

def setup(L,a):
    L.work.mkdir(parents=True,exist_ok=True)
    if L.d.exists():raise SystemExit('the individual is there but life.json is not: '+str(L.d))
    P=pool();fp=hashlib.sha256(json.dumps(P,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    steps={}
    for name,args in (('init',('init','--individual-id','REALTIME-LIFE')),('organism2',('organism2-init',)),
                      ('realtime',('realtime-start','--target-seconds',a.target_seconds,'--note','realtime_life start'))):
        r=L.C(*args);steps[name]=r.get('ok')
        if not r.get('ok'):raise SystemExit(f'setup {name} failed: {json.dumps(r,ensure_ascii=False)[:400]}')
    st={'schema':'tukuyo.realtime_life/1','started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'started_ns':time.time_ns(),
        'target_seconds':a.target_seconds,'beat_seconds':a.beat_seconds,'pool_sha256':fp,'pool_size':len(P),
        'gates':{'max_gap_seconds':MAX_GAP_SECONDS,'lesson_beat':a.lesson_beat,'inventory_every':a.inventory_every,
                 'checkpoint_every':a.checkpoint_every,'inventory_answer':INVENTORY_A,
                 'teach_every':a.teach_every,'teach_offset':a.teach_offset,'reflect_every':a.reflect_every,'soul_every':a.soul_every,
                 'names':list(GATES)+(['G8_lessons_lived'] if a.teach_every else [])+(['G9_grew_by_itself'] if a.auto_code else [])+(['G10_asked_for_what_it_lacks'] if a.beg_every else [])},
        'run_id':None,'segments':[],'finished':False,'witness':{}}
    if a.auto_code:st['gates']['auto_code']=True
    if a.beg_every:
        nd=L.work/'notebooks';nd.mkdir(exist_ok=True);st['gates']['beg_every']=a.beg_every;st['notebooks']=[]
        for i,f in enumerate(a.notebook):
            b=Path(f).read_bytes();(nd/f'{i:02d}.json').write_bytes(b);st['notebooks'].append({'file':f'{i:02d}.json','teacher':json.loads(b)['teacher'],'sha256':hashlib.sha256(b).hexdigest()})
    if a.teach_every:
        plan=[];ld=L.work/'lessons';ld.mkdir(exist_ok=True)
        for n,(fname,teacher,ex) in enumerate(lesson_plan()[:a.teach_limit or None]):
            b=json.dumps({'teacher':teacher,'examples':ex},ensure_ascii=False,sort_keys=True);(ld/f'{n:03d}.json').write_text(b+'\n',encoding='utf-8')
            plan.append({'n':n,'file':fname,'teacher':teacher,'examples':len(ex),'sha256':hashlib.sha256(b.encode()).hexdigest(),
                         'beat':a.teach_offset+n*a.teach_every})
        st['lessons']=plan
    rs=L.C('realtime-status');st['run_id']=rs.get('run_id')
    if a.witness_key:st['witness']['start']=witness(L,a.witness_key,'start')
    st['anchors']=[anchor(L,'start')]
    L.write(st);return st

def one_beat(L,k,P,answers,st):
    row={'beat':k,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'ns':time.time_ns(),'pid':os.getpid(),'ms':{},'fail':[]}
    def call(tag,*a):
        r=L.C(*a);row['ms'][tag]=r['_ms']
        if r.get('_failed'):row['fail'].append(f"{tag}:{r['_failed'][:120]}")
        return r
    t=call('tick','realtime-tick','--note',f'beat {k}');row['seq']=t.get('seq');row['elapsed']=t.get('elapsed_local_seconds')
    if not t.get('ok'):row['fail'].append('tick:'+str(t.get('error') or t.get('errors'))[:160])
    q=P[k%len(P)];r=call('solve','g4-solve','--llm','off','--',q['text']);got=r.get('answer')
    got=None if got is None else str(got)
    row['problem']=q['id'];row['answer']=got;row['grade']=grade(got,q['gold'])
    first=answers.get(q['id'])
    if first is None:answers[q['id']]={'answer':got,'grade':row['grade'],'beat':k}
    else:row['same_as_first']=(first['answer']==got)
    if k%5==0:
        ev='COGNITIVE_WORK' if (k//5)%2==0 else 'REST'
        b=call('body','organism2-update',ev,'--amount','0.1');row['body']=bool(b.get('ok'))
    if k%10==0:
        row['audits']={}
        for tag,cmd in (('whole','whole-audit'),('soul_identity','soul-identity-audit'),('canon','identity-canon-audit')):
            x=call(tag,cmd);row['audits'][tag]=bool(x.get('ok'))
        row['data_bytes']=du(L.d);row['canon_bytes']=du(L.canon)
    G=st['gates']
    if k==G['lesson_beat']:
        # exactly once, as the lessons over time (r26: a stop between this lesson and the end of its beat had it taught twice)
        f=HERE/'examples'/'inventory_course_ja.json';who=json.loads(f.read_text(encoding='utf-8')).get('teacher')
        if any(e.get('origin')=='teacher' and e.get('relation')==who for e in soul_events(L)):row['lesson']=True;row['lesson_lived_before_a_stop']=True
        else:x=call('lesson','dialogue-learn',f);row['lesson']=bool(x.get('ok'))
    if k%G['inventory_every']==0 or k==G['lesson_beat']:
        x=call('inventory','llm-ask',INVENTORY_Q);a=x.get('answer');row['inventory']=None if a is None else str(a)[:80]
    if G.get('teach_every') and k>=G['teach_offset'] and (k-G['teach_offset'])%G['teach_every']==0:
        n=(k-G['teach_offset'])//G['teach_every'];plan=st.get('lessons') or []
        if n<len(plan):
            le=plan[n];f=L.work/'lessons'/f'{n:03d}.json'
            if hashlib.sha256(f.read_text(encoding='utf-8').rstrip('\n').encode()).hexdigest()!=le['sha256']:
                row['fail'].append(f'teach:{n}:LESSON_FILE_CHANGED');row['teach']={'n':n,'ok':False}
            else:
                # exactly once: a lesson lived before a stop from outside is in the soul's own events already
                done=[x for x in st.get('lessons') or [] if x['n']<n]
                lived=sum(1 for e in soul_events(L) if e.get('origin')=='teacher' and e.get('relation')==le['teacher'])
                want=sum(1 for x in done if x['teacher']==le['teacher'])
                if lived>want:row['teach']={'n':n,'teacher':le['teacher'],'ok':True,'lived_before_a_stop':True}
                else:
                    x=call('teach','dialogue-learn',f,'--teacher',le['teacher'])
                    row['teach']={'n':n,'teacher':le['teacher'],'ok':bool(x.get('ok')),'rounds':x.get('rounds')}
    if G.get('reflect_every') and k%G['reflect_every']==G['reflect_every']//2:
        x=call('reflect','g4-reflect','--act',*(('--auto-code',) if G.get('auto_code') else ()))
        row['reflect']={'ok':bool(x.get('ok')),'open':x.get('open'),'acted':len(x.get('acted') or [])}
        if G.get('auto_code'):
            g=x.get('self_code_growth') or {};row['reflect']['tried_alone']=len(x.get('tried_alone') or [])
            row['reflect']['grew']={k_:g.get(k_) for k_ in ('decision','step','reason','reasons','hypothesis') if g.get(k_) is not None}
    if G.get('beg_every') and k%G['beg_every']==G['beg_every']-1:
        fs=[L.work/'notebooks'/x['file'] for x in st['notebooks']]
        if [hashlib.sha256(f.read_bytes()).hexdigest() for f in fs]!=[x['sha256'] for x in st['notebooks']]:row['fail'].append('beg:NOTEBOOK_CHANGED')
        else:
            x=call('beg','g4-beg',*fs);w=x.get('wish') or {}
            row['beg']={'ok':bool(x.get('ok')),'kind':w.get('kind'),'to':w.get('to'),'came':x.get('came'),'chosen_by':x.get('chosen_by')} if w or not x.get('ok') else {'ok':True,'nothing':x.get('reason')}
            if not x.get('ok'):row['fail'].append('beg:'+str(x.get('error'))[:160])
    if G.get('soul_every') and k%G['soul_every']==0:
        row['soul']=soul_now(L);c=call('choose','g4-choose')
        row['choose']={'domain':c.get('domain'),'temper':c.get('temper'),'curiosity':c.get('curiosity')} if c.get('ok') else None
    if k%G['checkpoint_every']==0 and k>0:
        x=call('checkpoint','recovery-checkpoint','--note',f'realtime_life beat {k}');row['checkpoint']=bool(x.get('path'))
    return row

def live(L,a):
    st=L.read() if L.state_p.is_file() else setup(L,a)
    if st.get('finished'):print(json.dumps({'finished':True,'report':str(L.work/'report.json')}));return st
    P=pool();torn=L.cut_torn_beat()
    answers=json.loads(L.answers_p.read_text(encoding='utf-8')) if L.answers_p.is_file() else {}
    rows=L.beats();k=len(rows);t_start=time.monotonic();seg={'pid':os.getpid(),'start_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'first_beat':k}
    if st.get('open_segment'):                   # the last segment did not close: it was stopped from outside
        o=st.pop('open_segment');last=rows[-1] if rows else {}
        stop={'segment':o,'last_beat':last.get('beat'),'last_beat_utc':last.get('utc'),'resumed_utc':seg['start_utc'],
              'seconds_since_last_beat':round((time.time_ns()-int(last['ns']))/1e9,1) if last else None,'torn_beat_bytes_cut':torn}
        st.setdefault('unplanned_stops',[]).append(stop)
        st.setdefault('anchors',[]).append(anchor(L,f'resume_{len(st["unplanned_stops"]):02d}'))
    st['open_segment']=seg;L.write(st)
    started_ns=int(st['started_ns']);done=False
    while True:
        b0=time.monotonic()
        row=one_beat(L,k,P,answers,st)
        L.log(row);L.save_answers(answers);k+=1
        # the run ends with the first tick at or after the target, on the record's clock and since the start witness
        el=row.get('elapsed') or 0.0;tick_ns=started_ns+int(el*1e9)
        ws=(st.get('witness') or {}).get('start',{}).get('witnessed_utc_ns')
        if el>=st['target_seconds'] and (ws is None or (tick_ns-int(ws))/1e9>=st['target_seconds']):done=True;break
        nxt=b0+st['beat_seconds']
        if nxt+st['beat_seconds']-t_start>a.segment_seconds:break           # the next beat would end after the segment
        time.sleep(max(0.0,nxt-time.monotonic()))
    seg['end_utc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());seg['last_beat']=k-1;st['segments'].append(seg)
    st.pop('open_segment',None)
    if done:
        if a.witness_key:st['witness']['end']=witness(L,a.witness_key,'end')
        st.setdefault('anchors',[]).append(anchor(L,'end'))
        st['finished']=True;st['finished_utc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
    else:st.setdefault('anchors',[]).append(anchor(L,f'segment_{len(st["segments"]):02d}'))
    L.write(st)
    if done:report(L,a)
    print(json.dumps({'segment':seg,'beats':k,'finished':done},ensure_ascii=False))
    return st

def report(L,a):
    st=L.read();rows=L.beats();P={p['id']:p for p in pool()}
    tr=st.get('witness_trust_file') or a.witness_trust_file
    args=['realtime-audit']
    w=st.get('witness',{})
    if w.get('start',{}).get('receipt') and w.get('end',{}).get('receipt') and tr:
        args+=['--start-witness',w['start']['receipt'],'--end-witness',w['end']['receipt'],'--witness-trust-file',tr,'--require-complete']
    ra=L.C(*args)
    anchors_checked=[]
    for an in st.get('anchors',[]):
        if an.get('ok'):
            x=L.C('realtime-audit','--anchor-file',an['file']);anchors_checked.append(bool(x.get('ok')))
        else:anchors_checked.append(False)
    ns=[r['ns'] for r in rows];gaps=[(b-a_)/1e9 for a_,b in zip(ns,ns[1:])]
    audits=[(r['beat'],k,v) for r in rows for k,v in (r.get('audits') or {}).items()]
    bad_audits=[(b,k) for b,k,v in audits if not v]
    changed=[r['problem'] for r in rows if r.get('same_as_first') is False]
    firsts={};new_wrong=[]
    for r in rows:
        if r['problem'] not in firsts:firsts[r['problem']]=r['grade']
        elif r['grade']=='wrong' and firsts[r['problem']]!='wrong':new_wrong.append(r['problem'])
    grown_answers=[]                             # r25: held back at first, right when it came back (only its own growth may do this)
    if st['gates'].get('auto_code') or st['gates'].get('beg_every'):
        grown_answers=sorted({r['problem'] for r in rows if r.get('same_as_first') is False and firsts[r['problem']]=='held' and r['grade']=='right'})
        changed=[r['problem'] for r in rows if r.get('same_as_first') is False and not (firsts[r['problem']]=='held' and r['grade']=='right')]
    lesson_beat=next((r['beat'] for r in rows if r.get('lesson')),None)
    inv=[(r['beat'],r.get('inventory')) for r in rows if 'inventory' in r]
    inv_before=[x for b,x in inv if lesson_beat is None or b<lesson_beat];inv_after=[x for b,x in inv if lesson_beat is not None and b>=lesson_beat]
    fails=[(r['beat'],f) for r in rows for f in r.get('fail',[])]
    hours={}
    for r in rows:
        h=int((r['ns']-int(st['started_ns']))/3.6e12);H=hours.setdefault(h,{'beats':0,'solve_ms':[],'tick_ms':[],'data_bytes':None,'grades':{}})
        H['beats']+=1;H['solve_ms'].append(r['ms'].get('solve',0));H['tick_ms'].append(r['ms'].get('tick',0))
        if r.get('data_bytes') is not None:H['data_bytes']=r['data_bytes']
        H['grades'][r['grade']]=H['grades'].get(r['grade'],0)+1
    by_hour=[{'hour':h,'beats':v['beats'],'solve_ms_median':round(statistics.median(v['solve_ms']),1),'tick_ms_median':round(statistics.median(v['tick_ms']),1),
              'data_bytes_at_end':v['data_bytes'],'grades':v['grades']} for h,v in sorted(hours.items())]
    first_pass=[r for r in rows if r['beat']<len(P)]
    def tot(rs):
        c={};[c.__setitem__(r['grade'],c.get(r['grade'],0)+1) for r in rs];return c
    gate={'G1_duration_witnessed':bool(ra.get('externally_anchored_complete')) and bool(ra.get('local_clock_complete')),
          'G2_record_audit':bool(ra.get('ok')) and bool(anchors_checked) and all(anchors_checked),
          'G3_no_long_gap':bool(gaps) and max(gaps)<=MAX_GAP_SECONDS,
          'G4_every_audit':bool(audits) and not bad_audits,
          'G5_answers_steady':not changed and not new_wrong,
          'G6_lesson_kept':lesson_beat is not None and bool(inv_after) and all(x==INVENTORY_A for x in inv_after) and all(x is None or x!=INVENTORY_A for x in inv_before),
          'G7_no_command_failed':not fails and not st.get('crashes')}
    lessons=None
    if st['gates'].get('teach_every'):
        plan=st.get('lessons') or [];taught=[r['teach'] for r in rows if 'teach' in r]
        evs=[e for e in soul_events(L) if not ((st['gates'].get('auto_code') or st['gates'].get('beg_every')) and e.get('kind')=='discovery' and e.get('theme')=='g4:grew')];evs=[e for e in evs if not str(e.get('theme') or '').startswith('g4:asked')];checks=[e for e in evs if e.get('origin')=='teacher' and e.get('relation')=='self:lesson']   # r26: its own answers as the lesson found them
        evs=[e for e in evs if e not in checks];teach_ev=[e for e in evs if e.get('origin')=='teacher']
        inv=next((r for r in rows if r.get('lesson')),None)
        inv_teacher=json.loads((HERE/'examples'/'inventory_course_ja.json').read_text(encoding='utf-8')).get('teacher')
        expected=[x['teacher'] for x in plan[:len(taught)]]
        seq_teachers=[e.get('relation') for e in teach_ev]
        if inv is not None and inv_teacher in seq_teachers:seq_teachers.remove(inv_teacher)
        lessons={'planned':len(plan),'lived':len(taught),'ok':sum(1 for t in taught if t.get('ok')),
                 'in_order':[t['n'] for t in taught]==list(range(len(taught))),
                 'lived_before_a_stop':[t['n'] for t in taught if t.get('lived_before_a_stop')],
                 'soul_events':len(evs),'soul_events_from_teachers':len(teach_ev),'soul_events_of_its_own_answers':len(checks),
                 'soul_events_by_kind':{k:sum(1 for e in evs if e.get('kind')==k) for k in sorted({e.get('kind') for e in evs})},
                 'teachers_in_order':seq_teachers==expected,
                 'soul_at_start':next((r['soul'] for r in rows if r.get('soul')),None),'soul_at_end':soul_now(L)}
        gate['G8_lessons_lived']=(lessons['lived']==lessons['planned'] and lessons['ok']==lessons['planned'] and lessons['in_order']
                                  and lessons['teachers_in_order'] and len(evs)==len(teach_ev)==lessons['planned']+(1 if inv is not None else 0))
        soul_by_hour=[{'hour':int((r['ns']-int(st['started_ns']))/3.6e12),'beat':r['beat'],'soul':r.get('soul'),'choose':r.get('choose')} for r in rows if 'soul' in r]
        lessons['soul_by_hour']=soul_by_hour
    grew=None
    if st['gates'].get('auto_code'):
        looks=[(r['beat'],(r['reflect'].get('grew') or {})) for r in rows if 'reflect' in r]
        grew={'looks':len(looks),'adopted_at_beats':[b for b,g in looks if g.get('decision')=='adopted'],
              'refused_at_beats':[b for b,g in looks if g.get('decision') in ('refused','rolled_back')],
              'answers_held_then_right':len(grown_answers),
              'soul_discoveries_of_growth':sum(1 for e in soul_events(L) if e.get('kind')=='discovery' and e.get('theme')=='g4:grew')}
        gate['G9_grew_by_itself']=bool(grew['adopted_at_beats']) and bool(grown_answers)
    asked=None
    if st['gates'].get('beg_every'):
        begs=[r['beg'] for r in rows if 'beg' in r];real=[b for b in begs if b.get('ok') and 'nothing' not in b]
        p=L.d/'g4'/'unread.json';es=(json.loads(p.read_text(encoding='utf-8'))['entries'] if p.is_file() else {}).values();ws=[e['wish'] for e in es if (e.get('wish') or {}).get('turns')]
        turns=sum(len(w['turns']) for w in ws);came={};[came.__setitem__(w['came'],came.get(w['came'],0)+1) for w in ws]
        ev=[e for e in soul_events(L) if str(e.get('theme') or '').startswith('g4:asked')];lived=sum(1 for e in ev if e.get('kind') in ('learning','honesty'))
        asked={'asks_in_beats':len(real),'asks_in_its_record':turns,'asks_lived':lived,'cut_off_by_a_stop':turns-len(real),'came':came,'kinds':{k:sum(1 for b in real if b.get('kind')==k) for k in sorted({b.get('kind') for b in real})},
               'nothing_to_ask':len(begs)-len(real),'answers_held_then_right':len(grown_answers)}
        gate['G10_asked_for_what_it_lacks']=(bool(came.get('learned')) and turns==lived and 'waiting' not in came
                                             and 0<=turns-len(real)<=len(st.get('unplanned_stops',[])) and all(b.get('ok') for b in begs))
    first_h,last_h=(by_hour[0],by_hour[-1]) if by_hour else ({},{})
    rep={'schema':'tukuyo.realtime_life_report/1','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'started_utc':st['started_utc'],
         'finished_utc':st.get('finished_utc'),'target_seconds':st['target_seconds'],'beat_seconds':st['beat_seconds'],'pool_sha256':st['pool_sha256'],
         'run_id':st.get('run_id'),'segments':st['segments'],'anchors':st.get('anchors',[]),
         'realtime_audit':{k:ra.get(k) for k in ('ok','errors','events','head_sha256','local_elapsed_seconds','local_clock_complete','distinct_process_instances',
                                                  'external_witness_elapsed_seconds','externally_anchored_complete')},
         'beats':len(rows),'gaps':{'longest_seconds':round(max(gaps),1) if gaps else None,'median_seconds':round(statistics.median(gaps),1) if gaps else None,
                                   'over_2_beats':[round(g,1) for g in gaps if g>2*st['beat_seconds']]},
         'anchors_in_final_record':anchors_checked,'audits':{'run':len(audits),'failed':bad_audits[:20]},
         'answers':{'first_pass':tot(first_pass),'all':tot(rows),'changed_when_it_came_back':changed[:20],'new_wrong':new_wrong[:20],
                    'came_back':sum(1 for r in rows if 'same_as_first' in r)},
         'lesson':{'beat':lesson_beat,'before':inv_before,'after_count':len(inv_after),'after_all_46':all(x==INVENTORY_A for x in inv_after) if inv_after else None},
         'checkpoints':[r['beat'] for r in rows if r.get('checkpoint')],'failed_commands':fails[:20],
         'unplanned_stops':st.get('unplanned_stops',[]),'crashes':st.get('crashes',[]),
         'by_hour':by_hour,
         'watched':{'solve_ms_median_first_hour':first_h.get('solve_ms_median'),'solve_ms_median_last_hour':last_h.get('solve_ms_median'),
                    'tick_ms_median_first_hour':first_h.get('tick_ms_median'),'tick_ms_median_last_hour':last_h.get('tick_ms_median'),
                    'data_bytes_last':next((r['data_bytes'] for r in reversed(rows) if r.get('data_bytes') is not None),None),
                    'canon_bytes_last':next((r['canon_bytes'] for r in reversed(rows) if r.get('canon_bytes') is not None),None)},
         'lessons_over_time':lessons,'self_growth':grew,'asked_its_teachers':asked,'canon_audit_ms_by_hour':[{'hour':h,'median':round(statistics.median(v),1)} for h,v in sorted(
             {int((r['ns']-int(st['started_ns']))/3.6e12):[x['ms']['canon'] for x in rows if 'canon' in x['ms'] and int((x['ns']-int(st['started_ns']))/3.6e12)==int((r['ns']-int(st['started_ns']))/3.6e12)] for r in rows if 'canon' in r['ms']}.items())],
         'gate':gate,'ok':all(gate.values()),
         'claim_boundary':{'cost':0,'parents_asked':False,'problems':'development sets only','lessons':'offline teacher curricula replayed (exercise repetition, not a live conversation)' if st['gates'].get('teach_every') else None,'witness_clock':'the witness signs with its own key; its clock is this machine\'s clock',
                           'literal_life_established':False,'consciousness_established':False}}
    out=Path(a.out) if a.out else L.work/'report.json';out.write_text(json.dumps(rep,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print(json.dumps({'gate':gate,'ok':rep['ok'],'beats':len(rows),'longest_gap':rep['gaps']['longest_seconds']},ensure_ascii=False))
    return rep

def main():
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--work',required=True);ap.add_argument('--runtime-trust-file')
    ap.add_argument('--target-seconds',type=int,default=87000);ap.add_argument('--beat-seconds',type=float,default=60.0)
    ap.add_argument('--segment-seconds',type=float,default=6900.0)
    ap.add_argument('--lesson-beat',type=int,default=LESSON_BEAT);ap.add_argument('--inventory-every',type=int,default=60)
    ap.add_argument('--checkpoint-every',type=int,default=360)
    ap.add_argument('--teach-every',type=int,default=0,help='r24: a lesson of the offline teacher curricula every N beats (0: none)')
    ap.add_argument('--teach-offset',type=int,default=40);ap.add_argument('--teach-limit',type=int,default=0,help='only the first N lessons (short runs)')
    ap.add_argument('--reflect-every',type=int,default=0);ap.add_argument('--soul-every',type=int,default=0)
    ap.add_argument('--auto-code',action='store_true',help='r25: with --reflect-every, it may write readers of its own from what it could not read')
    ap.add_argument('--beg-every',type=int,default=0,help='r27: at every N-th beat it asks its teachers (the notebooks) for what it lacks (0: never)')
    ap.add_argument('--notebook',action='append',default=[],help='with --beg-every: a teacher whose answers are in a file (again for each teacher)')
    ap.add_argument('--witness-key',help='the witness private key (tools/realtime_witness.py keygen); keep it outside WORK')
    ap.add_argument('--witness-trust-file',help='the witness public key, for the report')
    ap.add_argument('--report-only',action='store_true');ap.add_argument('--out')
    a=ap.parse_args()
    if a.beg_every and not a.notebook:ap.error('--beg-every needs --notebook')
    L=Life(a.work,a.runtime_trust_file,a.beat_seconds)
    if a.witness_key and Path(a.witness_key).resolve().is_relative_to(L.work):raise SystemExit('keep the witness key outside WORK')
    if a.report_only:report(L,a);return
    if L.state_p.is_file() and a.witness_trust_file:
        st=L.read();st['witness_trust_file']=str(Path(a.witness_trust_file).resolve());L.write(st)
    try:live(L,a)
    except BaseException as e:                   # the tool itself stopped by an error: a crash (G7), not a stop from outside
        if L.state_p.is_file() and not isinstance(e,KeyboardInterrupt):
            st=L.read();st.setdefault('crashes',[]).append({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'error':(type(e).__name__+':'+str(e))[:300]})
            st.pop('open_segment',None);L.write(st)
        raise
    if a.witness_trust_file and L.state_p.is_file():
        st=L.read()
        if not st.get('witness_trust_file'):st['witness_trust_file']=str(Path(a.witness_trust_file).resolve());L.write(st)

if __name__=='__main__':main()
