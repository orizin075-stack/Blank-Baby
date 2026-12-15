"""generation 4: one entry point. Readings come from learned templates, TUKUYO's own reader, the v1022 core (Japanese)
and, when they are configured, the parents (Claude, ChatGPT, Gemini: llm.py); every FPL reading is solved exactly and
checked by check.py; an answer is committed only by agreement.

solve(text, llm='auto'|'off'|'on', data=None, learn=True) ->
  {'answer': str|None, 'value', 'unit', 'route', 'reason', 'readings': [...], 'learned': template id or None}
  (g4-solve adds 'voice': the child's own account of how it read the problem, how sure it is and why, or why it holds
  back: voice.py; think puts it in 'gen4')
Readings
  learned     a template learned from an earlier agreeing reading, read with this text's numbers (needs data)
  own         TUKUYO's own reader (English)
  v1022       the v1022 core with its own proof and semantic gate (Japanese only; needs data)
  llm_story, llm_goal     Claude reading the text in story order / from the question
  llm_chatgpt_story       ChatGPT reading the text in story order
  llm_gemini_story        Gemini reading the text in story order
  Which parents read: with a verified TUKUYO reading, only the first parent, as a cross-check; otherwise every
  parent reads once (story order), and when only one parent is configured it reads twice (story and goal).
Commit rules (route)
  learned | own | v1022            a TUKUYO reading passed and no other reading disagrees
  <tukuyo route>+llm               a TUKUYO reading and a parent's reading passed and agree
  chatgpt+claude, claude+gemini …  no TUKUYO reading; readings of two or more different parents passed and agree
  llm+llm                          no TUKUYO reading; the only configured parent's two readings passed and agree
Everything else abstains: no reading passed, readings disagree (DISAGREE), or the readings that passed come from one
parent while others were asked (SINGLE_LLM_READING: the value is reported as withheld, never committed). When an
answer was committed with a parent's reading in agreement and data is given, the reading is kept as a template
(learn.py), with the parents and models that agreed.
"""
from __future__ import annotations
import os,re,time
from fractions import Fraction
from pathlib import Path
from . import llm as L
from .numbers import reuse_input_scan
from .solve import solve as _solve
from .check import check as _check
from .fpl import fmt,unit_word

CLAIMS={'formal_proof_conditional_on_translation':True,
        'complete_semantic_parser_independence':False,
        'teacher_agreement_is_proof_of_meaning':False,
        'same_provider_two_views_are_independent_teachers':False,
        'live_templates_signed_and_recovery_tracked':True,
        'standalone_template_checksum_is_authentication':False,
        'new_real_external_teacher_campaign_completed':False}

# what the input checks refuse for a kind of wording rather than for the reading: on ASDiv dev these three held back 34
# right answers of the child's own reader and none of its wrong ones ('If he wants to give them to his 11 nieces, ...',
# '... so each friend got the same amount', 'shared in the ratio 3:4'); with simulated parents the first two held back
# right and wrong readings at about the rate they occur (the fusion measurement, tools/fusion_gates.py, 2026-10-12)
NOT_FOR_OWN_READINGS=('EVENT_NOT_ESTABLISHED','EQUAL_SHARING_NOT_ESTABLISHED','UNCOVERED_NUMERIC_OR_OPERATION')
# for a reading only parents gave, these two are not refusals but a reason to ask more: every family that agreed reads it
# both ways (story, goal), and all must agree. With simulated parents that answered 194 of the 397 right answers they held
# back, and 1 of the 10 wrong ones (tools/fusion_gates.py)
ASK_BOTH_VIEWS=('EVENT_NOT_ESTABLISHED','EQUAL_SHARING_NOT_ESTABLISHED')

def _input_coverage(text,answer,proof=None,mine=False):
    """the separately written input checks of the v1022 core (v1022.5.2, the event-scope guard of v1022.7.4). A reading
    that only parents gave goes through all of them. For an answer a reading of the child's own gives (its reader, a
    learned wording, the v1022 core: mine=True) a refusal for one of NOT_FOR_OWN_READINGS is set aside (kept in
    'set_aside'); every other check applies, the event-scope guard ('3個食べたわけではない') and an asked entity that is
    not the one declared ('4 red balls and 6 blue apples ... red balls in total') among them"""
    from .scoped_stock import read as scoped
    from .stock_replay import replay
    if scoped(text) is not None:
        result=replay(text)
        ok=bool(result and result[0] is not None and Fraction(str(answer))==result[0])
        return {'recognized':True,'ok':ok,'reason':None if ok else 'SCOPED_STOCK_MISMATCH',
                'method':'stock_clause_replay','unit':result[1] if result else None}
    if '車輪' in text:
        m=re.fullmatch(r'(自転車|三輪車|一輪車|自動車|車)が([0-9]{1,8})台あります。車輪は(?:全部で|合計で)?何個ですか[。?？]',text.strip())
        if m:
            expected=int(m[2])*{'自転車':2,'三輪車':3,'一輪車':1,'自動車':4,'車':4}[m[1]]
            ok=Fraction(str(answer))==expected
            return dict(recognized=True,ok=ok,method='vehicle_part_count',unit='個',
                        reason=None if ok else 'VEHICLE_PART_COUNT_MISMATCH')
    from .episodic_verify import inspect as episodic_inspect
    episodic=episodic_inspect(text,answer)
    if episodic.get('recognized'):return episodic
    from tukuyo_v1022.input_audit import inspect
    coverage=inspect(text,answer,proof)
    # The older subset parser recognizes a narrow declaration grammar. A
    # declined declaration is outside it; decided entity/overlap failures veto.
    if coverage.get('reason')=='SUBSET_DECLARATION_UNSUPPORTED':
        return {**coverage,'recognized':False,'ok':True,'reason':'OUTSIDE_INDEPENDENT_DECLARATION_GRAMMAR',
                'previous_reason':'SUBSET_DECLARATION_UNSUPPORTED'}
    if mine and not coverage.get('ok') and coverage.get('reason') in NOT_FOR_OWN_READINGS:
        return {'recognized':False,'ok':True,'set_aside':coverage['reason']}
    return coverage

# words that name no kind of thing: a reading in 'item' and one in 'groups' do not disagree on what is counted (when a
# parent leaves the answer unit out, its unit comes from its quantities and is often 'item')
GENERIC_UNIT_WORDS=frozenset('item thing unit object that this these those it them one ones'.split())
def _unit_words(u):
    """the words of a simple answer unit, each in its singular ('pieces of candy' -> {piece, candy}, '$' -> {dollar});
    None for no unit, a rate or another compound unit, or one without English words"""
    u=str(u or '').strip().lower()
    if not u or re.search(r'[/*^]|\bper\b',u):return None
    u=u.replace('$',' dollar ').replace('¢',' cent ')
    ws=frozenset({'usd':'dollar'}.get(w,unit_word(w)) for w in re.findall(r'[a-z]+',u) if w not in ('of','the','a','an') and w not in GENERIC_UNIT_WORDS)-GENERIC_UNIT_WORDS
    return ws or None

def _different_things(a,b):
    """do two answer units name clearly different things ('apple', 'orange')? A thing written two ways ('cookie' and
    'cookies', '$' and 'dollars', 'pieces of candy' and 'candy'), a rate or a unit without English words is not taken as
    a disagreement: before, units were compared as written, and parents who wrote 'cookies' did not agree with a reading
    in 'cookie'. Each word is put in its singular by the checker's unit_word (the fusion limits round: the reader's
    singular took 'barbies' for 'barby' and 'barbie' as it is)"""
    if not a or not b or a==b:return False
    if re.search(r'[぀-ヿ㐀-鿿/*^]|\bper\b',str(a)+' '+str(b),re.I):
        from .fpl import parse_unit
        def dims(u):
            aliases={'円':'yen','時間':'hour','分':'minute','日':'day','h':'hour','s':'second'}
            if ' per ' in u:u=u.replace(' per ','/')
            return {aliases.get(k,k):v for k,v in parse_unit(u).items() if v}
        if str(a) in GENERIC_UNIT_WORDS or str(b) in GENERIC_UNIT_WORDS:return False
        try:return dims(a)!=dims(b)
        except ValueError:return True
    wa,wb=_unit_words(a),_unit_words(b)
    return wa is not None and wb is not None and not (wa<=wb or wb<=wa)

JA=re.compile(r'[぀-ヿ㐀-鿿]')

def _event_words_learned(data):
    """has this individual the v1022 core's event rules (installed with the seed, or learned)? No individual: yes"""
    if data is None:return True
    try:
        from tukuyo_v1022 import cognition
        rules=cognition.state(data).get('event_rules') or {}
        # as the core counts a rule it uses: two examples behind it, and none against it
        return any(not r.get('conflict') and len(r.get('support') or [])>=2 for r in rules.values())
    except Exception:  # noqa: BLE001 - a store it cannot read gives no knowledge of event words
        return False

def _own(text):
    try:from . import reader
    except ImportError:return None
    # The English selector has already solved and checked its winning candidate.
    # Reuse only that in-process evaluation of the exact same spec object.
    checked=[]
    result=reader.read(text,_checked=checked)
    if checked and checked[-1]['spec'] is result.get('spec'):
        return {**result,'_evaluated':checked[-1]}
    return result

def evaluate(spec,route):
    """solve + check one reading. A reading may come from outside, so a fault while solving or checking it is a failed
    reading with its reason, never an exception"""
    try:r=_solve(spec)
    except (ArithmeticError,ValueError,KeyError,IndexError,TypeError,AttributeError,RecursionError) as e:
        return {'route':route,'ok':False,'reason':'SOLVE:INTERNAL:'+type(e).__name__,'spec':spec}
    if not r['ok']:return {'route':route,'ok':False,'reason':'SOLVE:'+r['reason'],'spec':spec}
    try:c=_check(spec,r['values'])
    except (ArithmeticError,ValueError,KeyError,IndexError,TypeError,AttributeError,RecursionError) as e:
        return {'route':route,'ok':False,'reason':'CHECK:INTERNAL:'+type(e).__name__,'spec':spec}
    if not c['ok']:return {'route':route,'ok':False,'reason':'CHECK:'+';'.join(c['failures'][:4]),'spec':spec,'value':fmt(r['answer'])}
    return {'route':route,'ok':True,'value':fmt(r['answer']),'answer':r['answer'],'unit':spec.get('answer_unit') or c['unit'],
            'spec':spec,'steps':r['steps'],'values':{k:fmt(v) for k,v in r['values'].items()}}

def _v1022(data,text):
    try:
        from tukuyo_v1022 import cognition
        r=cognition.solve(str(data),text)
    except Exception as e:  # noqa: BLE001 - the older core must never break the generation-4 entry point
        return {'route':'v1022','ok':False,'reason':'V1022:'+type(e).__name__}
    return v1022_reading(r)

def v1022_reading(r):
    """a result of the v1022 core (cognition.solve) as a reading"""
    if r.get('uncertain') or r.get('answer') is None:return {'route':'v1022','ok':False,'reason':'V1022:'+str(r.get('reason'))}
    try:v=Fraction(str(r['answer']).replace(',',''))
    except (ValueError,ZeroDivisionError):return {'route':'v1022','ok':False,'reason':'V1022:NOT_A_NUMBER'}
    return {'route':'v1022','ok':True,'value':fmt(v),'answer':v,'unit':None,'proof_kind':(r.get('proof') or {}).get('kind')}

@reuse_input_scan
def solve(text,llm='auto',data=None,learn=True,v1022=None,order=None):
    """v1022: a reading of the v1022 core made by the caller (think); it then replaces the core's own call.
    order: the parents in the order to ask them (life.trust_order: the child's trust), the configured ones only"""
    from .audit_semantics import issue
    semantic_issue=issue(text)
    unique_episode=False
    if semantic_issue=='UNSPECIFIED_AMOUNT':
        # Exempt only a full episode with an independently unique projection.
        # The checker requires the attached source program for each reading.
        from .episodic_reader import parse
        from .episodic_verify import inspect
        program=parse(text)
        if program and program.get('schema') and inspect(text,program=program).get('target_unique_in_linear_constraints'):
            semantic_issue=None
            unique_episode=True
            v1022=None
    if semantic_issue:return dict(answer=None,value=None,unit=None,route=None,learned=None,readings=[],reason=semantic_issue)
    from .scoped_stock import read as scoped
    from .stock_replay import replay
    scoped_read=scoped(text)
    scope_result=replay(text) if scoped_read is not None else None
    if scoped_read is not None and (not scoped_read.get('spec') or not scope_result or scope_result[0] is None):
        return dict(answer=None,value=None,unit=None,route=None,learned=None,readings=[],reason='SCOPED_STOCK_UNRESOLVED')
    readings=[];tukuyo_ok=False
    store=None
    # v1022.8.0: an amount said only roughly ('80円あまりの', '3本近く', '15本より多く') or a question about a wish: no
    # route answers, the v1022 core included (tools/exactness_probe.py, end to end, found the core answering them)
    if JA.search(text):
        from .reader_ja import ROUGH,wished_then_asked_done,start_not_given,not_said_done_then_asked
        if ROUGH.search(text.strip()):
            return {'answer':None,'value':None,'unit':None,'route':None,'learned':None,'readings':[],'reason':'JA:AMOUNT_NOT_EXACT'}
        if start_not_given(text):
            return {'answer':None,'value':None,'unit':None,'route':None,'learned':None,'readings':[],'reason':'JA:START_NOT_GIVEN'}
        if wished_then_asked_done(text) or not_said_done_then_asked(text):
            # A future possibility need not make *today's inventory* unknown.
            # Exempt only a complete, independently reconstructed episode graph.
            from .episodic_reader import parse as parse_episode
            from .episodic_verify import inspect as check_episode
            prog=parse_episode(text)
            resolved=bool(prog and prog.get('schema') and prog['query']['kind']=='state' and prog['query']['phase']=='now'
                          and any(row['status']=='planned' for row in prog['rows'])
                          and check_episode(text,program=prog).get('expected') is not None)
            if not (resolved or scope_result):return {'answer':None,'value':None,'unit':None,'route':None,'learned':None,'readings':[],'reason':'JA:EVENT_NOT_SAID_AS_DONE'}
    if data is not None:
        from .learn import Store,instantiate
        store=Store(Path(data)/'g4')
        try:t=store.find(text)
        except ValueError as e:t=None;readings.append({'route':'learned','ok':False,'reason':str(e)})
        if t and t.get('contested'):
            # two parents read this wording another way: what was learned no longer reads a problem
            readings.append({'route':'learned','ok':False,'reason':'TEMPLATE_CONTESTED','template':store.key_of(text)})
        elif t:
            spec=instantiate(t,text)
            if spec:readings.append(evaluate(spec,'learned'));readings[-1]['template']=store.key_of(text);tukuyo_ok|=readings[-1]['ok']
    # v1022.8 (fused): a reading of the v1022 core made by the episodic reader is the same generator as the own
    # reader's episodic reading, so it is not counted as a second, independent reading
    if v1022 is not None and v1022.get('proof_kind')!='episodic_quantity':readings.append(v1022);tukuyo_ok|=v1022['ok']
    if JA.search(text) and data is not None and v1022 is None and not unique_episode:
        old=_v1022(data,text)
        if old.get('proof_kind')!='episodic_quantity':readings.append(old);tukuyo_ok|=old['ok']
    # its own reader, in English and (v1022.8.0) in Japanese (reader_ja): a Japanese problem the v1022 core also reads
    # is answered only when both readings agree
    own=_own(text)
    if own is not None and own.get('spec') and JA.search(text) and not _event_words_learned(data):
        # round 11: an individual made blank (init --blank-learning) has not learned which way a Japanese event word goes
        # (the v1022 core's event rules); the reader by units' laws of came and went need it (the core's tests:
        # 'lexical transfer requires learned skill support')
        rd=str(own['spec'].get('reader',''))
        if rd.startswith('tukuyo.g4.reader_units/1:') and ('holding' in rd or 'change' in rd):
            own={'spec':None,'reason':'UNITS:EVENT_WORDS_NOT_LEARNED'}
    if own is not None:
        readings.append((own.get('_evaluated') or evaluate(own['spec'],'own')) if own.get('spec') else {'route':'own','ok':False,'reason':own.get('reason','OWN_UNREAD')})
        tukuyo_ok|=readings[-1]['ok']
    # v1022.9: the readers it adopted itself (self_code.py), only when no reading of its own passed; in a process of their
    # own, and through the same solver, checker and guards
    if not tukuyo_ok and data is not None:
        from . import self_code
        sr=self_code.read(data,text)
        if sr is not None:readings.append(evaluate(sr['spec'],'self'));tukuyo_ok|=readings[-1]['ok']
    use_llm=llm=='on' or (llm=='auto' and L.available())
    ps=(L.parents() or ['claude']) if use_llm else []
    if order:ps=list(dict.fromkeys([p for p in order if p in ps]+[p for p in ps if p not in order]))
    # what it knows of itself: a way of reading its parents have read otherwise more often than they confirmed it is not
    # enough alone (life.self_doubted, the soul's record, law 3). Its own reader and the v1022 core only: a learned
    # template is judged one by one (contested, taught again), not as a way of reading
    doubted=set()
    if data is not None:
        from .life import skill_of,self_doubted
        for r in readings:
            if r['ok'] and r['route']!='learned':
                r['skill']=skill_of(r)
                if self_doubted(data,r['skill']):r['doubted']=True;doubted.add(r['skill'])
    if tukuyo_ok and all(r.get('doubted') for r in readings if r['ok']):tukuyo_ok=False
    def ask_parent(parent,v):
        route='llm_'+v if parent=='claude' else f'llm_{parent}_{v}'
        r=L.read(text,v,parent=parent)
        readings.append(evaluate(r['spec'],route) if r['ok'] else {'route':route,'ok':False,'reason':'LLM:'+str(r.get('reason'))})
        readings[-1]['parent']=parent
        if r.get('reply'):readings[-1]['llm']={'parent':parent,**{k:r['reply'].get(k) for k in ('model','request_id','usage','replayed')}}
    if use_llm:
        if tukuyo_ok:plan=[(ps[0],'story')]
        elif len(ps)==1:plan=[(ps[0],'story'),(ps[0],'goal')]
        else:plan=[(p,'story') for p in ps]
        for parent,v in plan:ask_parent(parent,v)
    good=[r for r in readings if r['ok']]
    # a reading of its own (learned, its reader, the v1022 core) that the parent asked disagrees with: the other parents
    # are asked too. When two different parents read the wording to another answer, a learned template is contested (it
    # may have been taught wrongly in a way the checker cannot see; the child cannot tell which is right, so it withholds
    # now and stops answering with it alone), and its own way of reading is marked as read otherwise (self_checks: the
    # soul keeps the record, and life.self_doubted holds it back once it has been read otherwise more than confirmed)
    contested=None;self_checks=[]
    tk=[r for r in good if not r['route'].startswith('llm')]
    if tk and use_llm and any(r['answer']!=x['answer'] for r in good if r['route'].startswith('llm') for x in tk):
        for parent in [p for p in ps if p not in {r.get('parent') for r in readings}]:ask_parent(parent,'story')
        good=[r for r in readings if r['ok']]
        for x in tk:
            by={}
            for r in good:
                if r['route'].startswith('llm') and r['answer']!=x['answer']:by.setdefault(r['answer'],set()).add(r.get('parent','claude'))
            against=sorted(((v,sorted(p)) for v,p in by.items() if len(p)>=2),key=lambda q:-len(q[1]))
            if not against:continue
            v,who=against[0]
            if learn and x['route']=='learned' and store is not None:
                try:
                    if store.contest(x['template'],{'value':fmt(v),'parents':who,'text':text,'was':fmt(x['answer'])}):contested=x['template']
                except ValueError:contested=None
            if data is not None and x.get('skill'):self_checks.append({'skill':x['skill'],'held':False,'was':fmt(x['answer']),'read_as':fmt(v),'by':who})
    out={'answer':None,'value':None,'unit':None,'route':None,'learned':None,
         'readings':[{k:v for k,v in r.items() if k not in ('answer',)} for r in readings]}
    if contested:out['template_contested']=contested
    if self_checks:out['self_checks']=self_checks
    if not good:
        from .episodic_verify import inspect as inspect_episode
        epistemic=inspect_episode(text)
        if epistemic.get('recognized') and not epistemic['ok']:
            return {**out,'reason':epistemic['reason'],'information_request':epistemic.get('information_request'),'input_coverage':epistemic}
        return {**out,'reason':'NO_VERIFIED_READING' if readings else 'NOT_READ'}
    vals={r['answer'] for r in good}
    if len(vals)>1:
        reason='DISAGREE:'+','.join(sorted(fmt(v) for v in vals))
        if learn and store is not None:_keep_for_later(data,text,readings,reason)
        return {**out,'reason':reason}
    # the same number of different things is not an agreement ('5 apples' and '5 oranges')
    us=[r['unit'] for r in good if r.get('unit')]
    if any(_different_things(a,b) for i,a in enumerate(us) for b in us[i+1:]):return {**out,'reason':'UNIT_DISAGREEMENT'}
    mine=[r['route'] for r in good if not r['route'].startswith('llm')]
    llms=[r for r in good if r['route'].startswith('llm')]
    fams=sorted({r.get('parent','claude') for r in llms})
    if mine and not llms and all(r.get('doubted') for r in good):
        # its own reading is all there is, and its parents have read this kind of problem otherwise before: it holds back
        return {**out,'reason':'SELF_DOUBT:'+','.join(sorted(doubted)),'withheld':good[0]['value']}
    if mine:route='+'.join(dict.fromkeys(mine))+('+llm' if llms else '')
    elif len(fams)>=2:route='+'.join(fams)
    elif len(llms)>=2 and len(ps)==1:route='llm+llm'
    else:
        if learn and store is not None:_keep_for_later(data,text,readings,'SINGLE_LLM_READING')
        return {**out,'reason':'SINGLE_LLM_READING','withheld':good[0]['value']}
    g=next((r for r in good if r.get('spec')),good[0])
    # The v1022 reading has already passed its schema-specific input guards.
    # Apply this extra graph to new FPL translations; a water/milk-only graph
    # must not invalidate an independently checked situation about tea.
    # v1022.8.0: a Japanese problem the v1022 core read too, to the same answer: its reading has passed its own input
    # guards, as when it answers alone (found after the held-out run of private_eval.py: '風船が13個ありました。5個われて、
    # そのあと8個買いました' was answered by the core alone in r8 and held once the child's own reading agreed with it)
    core_agrees=any(r['route']=='v1022' for r in good)
    coverage=_input_coverage(text,g['value'],mine=bool(mine)) if g.get('spec') and not core_agrees else {'recognized':False,'ok':True}
    if coverage.get('recognized') and not coverage['ok'] and not mine and use_llm and len(fams)>=2 and coverage.get('reason') in ASK_BOTH_VIEWS:
        # a refusal for a kind of wording ('If he wants to give them to his 11 nieces, ...'): it does not tell a right
        # reading from a wrong one (with simulated parents it held back both at about the rate they occur). Each family
        # that agreed reads it the other way too ('goal'); every reading must agree (the fusion limits round)
        for parent in fams:
            if not any(r.get('parent')==parent and r['route'].endswith('goal') for r in readings):ask_parent(parent,'goal')
        both=[r for r in readings if r.get('parent') in fams]
        out['readings']=[{k:v for k,v in r.items() if k!='answer'} for r in readings]
        units=[r.get('unit') for r in both if r.get('ok')]
        if any(_different_things(a,b) for i,a in enumerate(units) for b in units[i+1:]):return {**out,'reason':'UNIT_DISAGREEMENT'}
        if all(r['ok'] for r in both) and len({r['answer'] for r in both})==1 and len(both)>=2*len(fams):
            coverage={'recognized':False,'ok':True,'set_aside':coverage['reason'],'confirmed_by_both_views':fams}
        else:
            out['readings']=[{k:v for k,v in r.items() if k not in ('answer',)} for r in readings]
    if coverage.get('recognized') and not coverage['ok']:
        return {**out,'reason':coverage['reason'],'input_coverage':coverage,'withheld':g['value']}
    if coverage.get('recognized') and coverage.get('program') and g.get('unit'):
        expected_unit=coverage['program']['query']['unit']
        if _different_things(g['unit'],expected_unit):
            return {**out,'reason':'EPISODIC_ANSWER_UNIT_MISMATCH','input_coverage':coverage,'withheld':g['value']}
    if scope_result and (Fraction(g['value'])!=scope_result[0] or
            any(r.get('unit') and r['unit']!=scope_result[1] for r in good)):
        return {**out,'reason':'SCOPED_STOCK_MISMATCH','withheld':g['value']}
    if mine and llms and data is not None:
        # a parent read it the same way, and the answer stands: its own way of reading held up
        out['self_checks']=self_checks+[{'skill':r['skill'],'held':True} for r in good if not r['route'].startswith('llm') and r.get('skill')]
    res={**out,'answer':g['value'],'value':g['value'],'unit':g.get('unit'),'route':route,'reason':None,'claim_boundary':CLAIMS}
    if coverage.get('recognized'):res['input_coverage']=coverage
    if learn and store is not None and llms and not any(r['route']=='learned' for r in good):
        prov={'route':route,'parents':fams,'models':sorted({str((r.get('llm') or {}).get('model')) for r in llms}),
              'request_ids':[(r.get('llm') or {}).get('request_id') for r in llms],'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
        try:
            old=store.find(text)
            res['learned']=store.add(llms[0]['spec'],prov)
            if res['learned'] and old and old.get('contested'):res['looked_back_replaced']=_replaced(store,old,text)
        except ValueError:res['learned']=None
    return res

def _replaced(store,old,text):
    """a contested reading taught again another way: its own example read both ways. When the answers differ, the
    parents who taught the old reading were wrong on it (life.looking_back makes that an experience, theme g4:hindsight)"""
    from .learn import instantiate
    new=store.find(text)
    if not new or not old.get('example'):return None
    was=evaluate(instantiate(old,old['example']),'learned') if instantiate(old,old['example']) else {'ok':False}
    now=evaluate(instantiate(new,old['example']),'learned') if instantiate(new,old['example']) else {'ok':False}
    if not (was.get('ok') and now.get('ok')) or was['answer']==now['answer']:return None
    return {'text':old['example'],'was':was['value'],'now':now['value'],'teachers':sorted((old.get('provenance') or {}).get('parents') or [])}

def _keep_for_later(data,text,readings,reason):
    """what each parent's reading answered when the child had to withhold: looked back on once it learns the wording"""
    from .hindsight import keep
    from .learn import Store
    keep(data,text,Store.key_of(text),readings,reason)

# ----------------------------------------------------------------------------- think
def v1022_story(base):
    """is this answer of the v1022 core a story reading (its proof names a story schema: combine, change_sequence, ...)?
    Expressions ('12*(5+4)') and the formula families (mathprob: average, area, gcd/lcm ...) are not"""
    return bool((base.get('proof') or {}).get('schema'))

def _explain(g):
    sp=g.get('spec') or {}
    facts='、'.join(f"{f['eq']}（{f['span']}）" if f.get('span') else f"{f['eq']}（{f.get('known')}）" for f in sp.get('facts',[]))
    return f"第4世代の読み（{g['route']}）：{facts}。答え：{sp.get('ask')} = {g['value']}" if sp else None

def think(data,text,base,llm='auto',learn=True,order=None):
    """`think` with generation 4. base is the v1022 core's result for the same text (cognition.solve).
      * no number in the text, or an answer that is not a number (logic, memory): base, unchanged
      * Japanese: the v1022 reading is one reading among the others (Claude's, when it is configured)
      * English: generation 4 reads the problem. The v1022 core's English story readings (v1022_story) were right 20
        times and wrong 9 times on third-party problems (ASDiv dev), so they neither answer nor block an answer: such
        an answer is reported as withheld. Its expressions and formula families count as a reading
    The result keeps the v1022 shape (answer, uncertain, reason, proof, explanation) and adds 'gen4'."""
    # A new reading must not rescue a refusal about unresolved event scope.
    from tukuyo_v1022.semantic_coverage import quantity_scope
    scope=quantity_scope(text)
    if scope is not None and (base.get('proof') or {}).get('kind')!='episodic_quantity':
        return {**base,'ok':True,'answer':None,'confidence':0.,'uncertain':True,
                'recognized':True,'reason':scope['reason'],'proof':None,
                'verification_evidence':{'input_coverage':scope}}
    from . import numbers as N
    notation=N.notation_issue(text)
    if notation:
        return {'ok':True,'answer':None,'confidence':0.,'uncertain':True,'recognized':True,
                'reason':notation,'proof':None}
    if not N.find(text):return base
    a=base.get('answer')
    if a is not None and not base.get('uncertain'):
        try:Fraction(str(a).replace(',',''))
        except (ValueError,ZeroDivisionError):return base
    v=v1022_reading(base)
    ja=bool(JA.search(text))
    # Our fused core has an independent target/quantity gate. Retain a story
    # that this separate parser decides, rather than discarding every English story.
    from tukuyo_v1022.semantic_gate import parser_b,_agree
    b=parser_b(text)
    separately_decided=b is not None and v['ok'] and _agree(b,v['value'])
    coverage=_input_coverage(text,v['value'],base.get('proof')) if v['ok'] else {}
    separately_decided|=bool(coverage.get('recognized') and coverage.get('ok'))
    use=v if (ja or not v['ok'] or not v1022_story(base) or separately_decided) else None
    if not ja and v['ok'] and use is None:ignored={'route':'v1022','value':v['value'],'proof_kind':v.get('proof_kind'),'story':True,'used':False}
    else:ignored=None
    r=solve(text,llm=llm,data=data,learn=learn,v1022=use if v['ok'] or ja else None,order=order)
    from .voice import explain as _voice
    info={'route':r['route'],'reason':r['reason'],'learned':r.get('learned'),'value':r.get('value'),'voice':_voice(text,r,data),
          # what the child lives from this thought (life.experiences, life.looking_back, growth.lost): a reading of its own
          # its parents checked, a reading taught again, a learned reading two parents read otherwise
          **{k:r[k] for k in ('self_checks','looked_back_replaced','template_contested') if r.get(k)},
          'readings':[{k:x.get(k) for k in ('route','ok','value','reason','proof_kind','llm','parent','template') if x.get(k) is not None} for x in r['readings']]+([ignored] if ignored else [])}
    if r['answer'] is None:
        out={'ok':True,'answer':None,'confidence':0.,'uncertain':True,'recognized':base.get('recognized',True),'proof':None,'gen4':info,
             'reason':r['reason'] if r['reason'] not in ('NO_VERIFIED_READING','NOT_READ') or not ignored else 'V1022_STORY_READING_UNCONFIRMED'}
        if ignored:out['withheld_answer']=ignored['value'];out['explanation']=f"v1022 の読みは {ignored['value']} でしたが、英語の物語の読みは第4世代の読みで確かめられないので、答えを確定しません。"
        elif r.get('withheld'):out['withheld_answer']=r['withheld']
        elif base.get('answer') is None and not str(r['reason']).startswith('DISAGREE'):return {**base,'gen4':info}
        return out
    if v['ok'] and use is not None and v['answer']==Fraction(r['value']):return {**base,'gen4':info}
    g=next((x for x in r['readings'] if x.get('ok') and x.get('spec')),None)
    # A newer route cannot overrule a decided independent reading of the same input.
    from tukuyo_v1022.semantic_gate import parser_b,_agree
    decided=parser_b(text)
    if decided is not None and not _agree(decided,r['answer']):
        # what it says is what it does: it holds back, and says why (voice.py)
        info={**info,'voice':_voice(text,{**r,'answer':None,'reason':'G4_INDEPENDENT_INPUT_DISAGREEMENT','withheld':r['answer']},data)}
        return {'ok':True,'answer':None,'confidence':0.,'uncertain':True,'recognized':True,
                'proof':None,'reason':'G4_INDEPENDENT_INPUT_DISAGREEMENT','withheld_answer':r['answer'],'gen4':info}
    return {'ok':True,'answer':r['answer'],'confidence':.9,'uncertain':False,'recognized':True,'reason':None,'unit':r.get('unit'),
            'proof':{'kind':'g4_reading','source_query':text,'spec':g['spec'],'values':g['values']} if g else None,
            'verification_evidence':{'mode':'G4_EXACT_SOLVE_AND_SEPARATE_CHECK','route':r['route'],**({'input_coverage':r['input_coverage']} if r.get('input_coverage') else {})},
            'explanation':(info['voice'] or {}).get('said') or (_explain(g) if g else None),'gen4':info,'claim_boundary':CLAIMS}

def _same(a,b):
    from .memory import identity
    return identity(a)==identity(b)

NOT_PROBLEM_SHAPES=('EN:QUESTION_FORM','EN:NO_QUESTION','EN:NO_SENTENCES','EN:QUESTION_NOT_LAST')
def _a_problem(r):
    """was this text taken as a math problem? A reading was written (by TUKUYO or a parent); or the parents asked did
    not all say it is not one; or, with no parent asked, TUKUYO's own reader found the shape of a problem ('How many
    ...?'). 'Who won the World Cup in 2018?' has a number but is a question"""
    rs=r.get('readings') or []
    if any(x.get('spec') or x.get('ok') for x in rs):return True
    llms=[x for x in rs if str(x.get('route','')).startswith('llm')]
    if llms and any(str(x.get('reason'))!='LLM:LLM_NOT_CONFIGURED' for x in llms):
        return any(str(x.get('reason'))!='LLM:NOT_READABLE' for x in llms)
    own=[x for x in rs if x.get('route')=='own']
    return not (own and all(str(x.get('reason')) in NOT_PROBLEM_SHAPES for x in own))

def ask(text,llm='auto',data=None,learn=True,voices='one',order=None,persona='',remember=True):
    """any question: a problem with numbers goes through solve(); anything else is answered by the parents when they
    are configured, marked unverified (TUKUYO does not check knowledge or conversation, it only labels it).
    voices='one': the voice parent answers (TUKUYO_LLM_VOICE, else the first of order, else llm.voice()); voices='all':
    every parent answers, the voice's answer comes first, and 'agree' says whether the short answers are the same once
    spaces and punctuation are removed. With data, an answer that two or more parents agree on is remembered
    (memory.py) and given again later without asking (route 'remembered', source 'parents_agreed', still unverified).
    persona: who is speaking (life.persona), added to the parents' instructions"""
    from . import numbers as N
    from .life import voice_check
    r=solve(text,llm=llm,data=data,learn=learn,order=order)
    if r['answer'] is not None:return {**r,'kind':'problem','verified':True}
    if N.find(text) and _a_problem(r):return {**r,'kind':'problem','verified':False}
    refused={}
    use_llm=llm=='on' or (llm=='auto' and L.available())
    # asking every parent asks them again, so that what they once agreed on can be confirmed or contested
    if data is not None and text.strip() and not (voices=='all' and use_llm):
        from .memory import Memory
        try:e=Memory(data).recall(text)
        except ValueError as x:e=None;refused={'memory_refused':str(x)}        # a store that is not its own is not used
        if e:return {'answer':e['answer'],'route':'remembered','kind':'question','verified':False,'source':'parents_agreed','parents':e['parents'],
                     'models':e['models'],'since':e['utc'],'confirmed':e.get('confirmed',1),'reason':None,'readings':r['readings']}
    if not use_llm:return {**r,'kind':'question','verified':False,'reason':'NOT_A_PROBLEM_AND_NO_LLM',**refused}
    ps=L.parents() or ['claude']
    if order:ps=list(dict.fromkeys([p for p in order if p in ps]+[p for p in ps if p not in order]))
    env_voice=os.environ.get('TUKUYO_LLM_VOICE','').strip()
    v=env_voice if env_voice in ps else ps[0]
    who=[v]+[p for p in ps if p!=v] if voices=='all' else [v]
    got=[L.answer(text,parent=p,persona=persona) for p in who]
    ok=[a for a in got if a['ok']]
    if not ok:return {**r,'kind':'question','verified':False,'reason':'LLM:'+str(got[0].get('reason'))}
    a=ok[0]
    out={'answer':a['answer'],'route':'llm_voice','kind':'question','verified':False,'source':a.get('parent'),'model':a.get('model'),
         'request_id':a.get('request_id'),'reason':None,'readings':r['readings'],**refused}
    # the voice is the child's: a reply in which the parent speaks as itself or another system, claims consciousness or
    # feelings, or gives instructions, is shown as the parent's words and marked (life.voice_check)
    vc=voice_check(a['answer'])
    if not vc['speaks_as_tukuyo']:out['voice']={**vc,'note':'the parent did not speak as TUKUYO: these are '+str(a.get('parent'))+"'s words, not the child's"}
    if voices=='all':
        out['answers']=[{**{k:x.get(k) for k in ('parent','ok','answer','model','reason')},**({'voice':voice_check(x['answer'])} if x.get('ok') else {})} for x in got]
        from .memory import parent_id
        out['agree']=len({parent_id(x.get('parent')) for x in ok}-{''})>=2 and all(_same(x['answer'],a['answer']) for x in ok)
        if out['agree'] and remember and data is not None:
            from .memory import Memory
            m=Memory(data)
            try:
                out['remembered']=bool(m.remember(text,[{'parent':x['parent'],'model':x.get('model'),'answer':x['answer']} for x in ok]))
                if m.status=='contested':out['contested']=True
                elif m.status=='replaced':out['replaced']=True
                elif m.status=='refused':out['not_remembered']=m.why
            except ValueError:out['remembered']=False
    return out
