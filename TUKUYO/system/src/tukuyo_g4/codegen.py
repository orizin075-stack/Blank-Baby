"""Bounded offline program synthesis from an individual's signed unread record.

Only generates pure readers in a finite grammar. No external model, file/network
access, modification of the release, or new permissions. Candidate code is not
trusted: the existing self_code proposal and probation gates still apply.
"""
from __future__ import annotations
import re
from . import self_code as S
from .growth import Unread, MAX as MAX_UNREAD

MAX_ACTIVE=8
MAX_PREFLIGHTS=4  # one proposal per cycle, bounded retries before proposal
EN=re.compile(r"(?P<who>[A-Z][A-Za-z' ]{0,50}) (?:has|have|had) (?P<a>[0-9]{1,6}) (?P<x>[a-z][a-z ]{0,35}) and (?P<b>[0-9]{1,6}) (?P<y>[a-z][a-z ]{0,35})\. How many (?P<u>[a-z]{2,20}) (?:are there|does (?:it|he|she) have|do they have) (?:altogether|in all|in total)\?")
JA=re.compile(r"1(?P<g>[\u3041-\u30ff\u3400-\u9fff]{1,5})(?P<a>[0-9]{1,6})(?P<u>[\u3041-\u30ff\u3400-\u9fff]{1,3})の(?P=g)が(?P<b>[0-9]{1,6})(?P=g)あります。(?:全部で|みんなで|あわせて)何(?P=u)ですか。")


# A name is one title-case word, not an arbitrary prefix. Exclude common
# quantifiers, pronouns, negatives, and interrogatives even in that position.
NAME=(r"(?!(?:Nobody|None|Each|Every|All|Everyone|Everybody|Someone|Somebody|"
      r"Anyone|Anybody|Nothing|Neither|Either|No|Not|Few|Some|Only|Both|One|"
      r"Two|Three|Zero|Who|What|Which|How|It|He|She|They|There|This|That|"
      r"Yesterday|Today|Tomorrow|If|When|Never|Now) )[A-Z][a-z]{1,24}")
TOTAL=r'(?:altogether|in all|in total)'
JA_TOTAL=r'(?:全部で|みんなで|あわせて)'


def hypothesis(text):
    """Infer an expression and a lexical pattern with two numeric holes.
    Only a small set of equivalent surface forms can share a reader.
    """
    if not isinstance(text,str) or len(text)>240:return None
    m=EN.fullmatch(text)
    if m:
        x,y,u=(m[k] for k in ('x','y','u'))
        who=m['who']
        named=bool(re.fullmatch(NAME+' ',who+' '))
        if not (named or who in ('A library','A school','A shop','A store','A box')):return None
        if not text.startswith(who+' has '):return None
        if not named and ('does he ' in text or 'does she ' in text):return None
        if named and 'does it ' in text:return None
        # Two different explicitly qualified kinds of the same counted unit.
        if x==y or not u.endswith('s') or not all(v.endswith(u) and len(v)>len(u) for v in (x,y)):return None
        if any(w in (x+' '+y).split() for w in ('not','no','except','including','other','missing','remaining','broken','without','total','all')):return None
        # Exclude potentially overlapping arbitrary modifiers from automatic
        # adoption, except the disjoint classes in the small supported ontology.
        classes={'books':({'picture books','storybooks','textbooks','comic books'}),
                 'balls':({'red balls','blue balls','green balls','yellow balls'}),
                 'pencils':({'red pencils','blue pencils','green pencils','yellow pencils'})}
        if u not in classes or not {x,y}<=classes[u]:return None
        lang='en';unit=u[:-1];group=None;expr='first + second'
    else:
        m=JA.fullmatch(text)
        if not m:return None
        group=m['g'];unit=m['u']
        # Only explicit per-container counts with known count units.
        if group not in ('クラス','箱','袋','組','班','セット') or unit not in ('人','個','本','枚','冊','匹'):return None
        lang='ja';expr='first * second'
    a,b=m.span('a'),m.span('b')
    pieces=(text[:a[0]],text[a[1]:b[0]],text[b[1]:])
    pattern=re.escape(pieces[0])+r'(?P<a>[0-9]{1,6})'+re.escape(pieces[1])+r'(?P<b>[0-9]{1,6})'+re.escape(pieces[2])
    literal=pattern
    if lang=='en':
        if named:pattern=NAME+pattern[len(re.escape(who)):]
        ending=next(k for k in ('in total','in all','altogether') if text.endswith(k+'?'))
        pattern=pattern.removesuffix(re.escape(ending+'?'))+TOTAL+r'\?'
        if named:
            for pronoun in ('he','she'):
                pattern=pattern.replace(re.escape('does '+pronoun+' have'),r'does (?:he|she) have')
    else:
        # Replace only the question prefix, never part of a quantity.
        end=next(k for k in ('全部で','みんなで','あわせて') if '。'+k+'何' in text)
        pattern=pattern.replace('。'+end+'何','。'+JA_TOTAL+'何')
    return {'lang':lang,'unit':unit,'group':group,'expr':expr,'pattern':pattern,'literal':literal,'pieces':pieces,'example':text}


def generate(h):
    """Compile a hypothesis into real Python source, never interpolating raw
    text as executable syntax (literal repr only). The expression is selected
    from a finite typed grammar; no code is taken from the question itself.
    """
    if h['expr'] not in ('first + second','first * second'):raise ValueError('EXPRESSION_NOT_ALLOWED')
    unit=h['unit'];group=h['group'];lang=h['lang']
    units=[unit if lang=='en' else unit+'/'+group,unit if lang=='en' else group,unit]
    pieces=h['pieces']
    return f'''# Automatically synthesized by TUKUYO from its unread experience.
import re
FORM = re.compile({h['pattern']!r})
def read(text):
    m = FORM.fullmatch(text.strip())
    if not m:
        return None
    a, b = int(m.group('a')), int(m.group('b'))
    offset = len(text) - len(text.lstrip())
    quantities = [{{'name': name, 'unit': unit, 'integer': True, 'signed': False, 'about': ''}} for name, unit in zip(('first','second','total'), {units!r})]
    return {{'schema':'tukuyo.g4.fpl/1','lang':{lang!r},'text':text,'quantities':quantities,
             'facts':[{{'eq':'first = %d'%a,'number_start':offset+m.start('a'),'span':{('1'+group if lang=='ja' else '')!r}+m.group('a')+{(unit if lang=='ja' else pieces[1].split(' and ')[0])!r}}},
                      {{'eq':'second = %d'%b,'number_start':offset+m.start('b'),'span':m.group('b')+{(group if lang=='ja' else pieces[2].split('.')[0])!r}}},
                      {{'eq':{'total = '+h['expr']!r},'span':{('何'+unit if lang=='ja' else 'How many '+unit+'s')!r}}}],
             'ask':'total','answer_unit':{unit!r},'unused':{('[dict(raw="1",start=offset,why="one group base")]' if lang=='ja' else '[]')}}}
'''

# Independently specified fixed regression cases, not generated by candidate.
REGRESSION=(('Tom has 3 apples and 4 apples. How many apples does he have altogether?','7'),
            ('1こ200円のパンを3こ買って、1000円さつではらいました。おつりは何円ですか。','400'),
            ('A library has 45 picture books and 38 storybooks. How many books are there altogether?','83'))


def acceptance_cases(h):
    """Trusted arithmetic oracle; numeric holdouts are different from the
    observed example, plus fixed unrelated regression cases. These are model-
    based tests, not independent evidence of natural language semantics.
    """
    p,q,r=h['pieces'];cases=dict(REGRESSION)
    for a,b in ((2,7),(13,4),(101,29),(1,1),(0,8),(8,0)):
        t=f'{p}{a}{q}{b}{r}'
        if t!=h['example']:cases[t]=str(a+b if h['lang']=='en' else a*b)
    # Exercise each paraphrase class directly in the isolated reader too.
    if h['pattern']!=h['literal']:
        if h['lang']=='ja':
            for end in ('全部で','みんなで','あわせて'):
                cases[p+'11'+q+'6'+re.sub(JA_TOTAL,end,r)]='66'
        else:
            prefix='Rina has ' if h['pattern'].startswith(NAME) else p
            for end in ('in total','altogether','in all'):
                suffix=re.sub(TOTAL+r'\?$',end+'?',r)
                cases[prefix+'11'+q+'6'+suffix]='17'
    return [{'text':t,'gold':v} for t,v in cases.items()]


def _priority(data,entries,pending):
    from pathlib import Path
    from . import choose
    # Individual-free tests have no Soul. A broken live Soul must not
    # silently fall back to the frequency heuristic.
    choice={}
    if (Path(data)/'state'/'integration_state.json').is_file():
        choice=choose.for_individual(data,unread_entries=entries)
    preferred=choice.get('domain')
    scores=choice.get('scores',{})
    def key(e):
        d=e.get('why') or 'story'
        return (d!=preferred,-scores.get(d,{}).get('score',0),-int(e.get('met',0)),int(e.get('first',0)))
    return preferred,scores,sorted(pending,key=key)


def _retryable(prior):
    # Never retry an unsafe, wrong, rolled-back, manually supplied, or
    # untraceable program. One additional trial after a no-gain only.
    if len(prior)!=1:return False
    h=prior[0]
    return (h.get('decision')=='refused' and h.get('step')=='decide'
            and h.get('reasons')==['NO_GAIN_ON_ITS_OWN_RECORD']
            and type((h.get('synthesis') or {}).get('support')) is int)


def grow(data):
    """One bounded autonomous cycle. Caller owns the individual writer lock.
    All adopted/rejected proposals use the existing signed history.
    """
    import os
    if os.name!='posix':return {'ok':False,'decision':'skipped','reason':'RESOURCE_LIMITS_UNAVAILABLE'}
    entries=Unread(data).load()['entries']
    pending=[e for e in entries.values() if not e.get('grown') and e.get('text')]
    state=S.Store(data).load()['entries']
    # r25: the readers written from lessons (taught.py) have a limit of their own
    if sum(1 for e in state['active'] if not e.get('name','').startswith('taught-'))>=MAX_ACTIVE:return {'ok':True,'decision':'skipped','reason':'ACTIVE_LIMIT'}
    if len({e['text'] for e in pending})>MAX_UNREAD:return {'ok':True,'decision':'skipped','reason':'UNREAD_TRIAL_LIMIT'}
    prior={}
    for record in state['history']:
        prior.setdefault(record.get('sha256'),[]).append(record)
    seen={e.get('sha256') for e in state['active']}
    # Old history has hashes but no form identifiers. Keep that individual's
    # exact wording policy if a legacy auto reader was refused or withdrawn.
    literal_only=any(h.get('name','').startswith('auto-') and not h.get('synthesis')
                     and h.get('decision') in ('adopted','refused') for h in state['history'])
    preferred,scores,ordered=_priority(data,entries,pending)
    failed=[]
    for e in ordered:
        h=hypothesis(e['text'])
        if not h:continue
        if literal_only:h['pattern']=h['literal']
        source=generate(h);sha=S.source_sha(source)
        if sha in seen:continue
        seen.add(sha)
        attempts=prior.get(sha,[])
        if attempts and not _retryable(attempts):continue
        form=re.compile(h['pattern'])
        support=len({x['text'] for x in pending if form.fullmatch(x['text'])})
        if attempts and support<=attempts[0]['synthesis']['support']:continue
        domain=e.get('why') or 'story'
        selection={'preferred':preferred,'selected':domain,'score':scores.get(domain,{}).get('score'),
                   'entry_id':Unread.entry_id(e['text']),'support':support,'literal_only':literal_only,
                   'fallback':preferred is not None and preferred!=domain,
                   'retry_of':attempts[0]['seq'] if attempts else None}
        trial=_try_candidate(data,h,source,sha,selection)
        if trial.get('decision')!='skipped':
            return {**trial,'preflight_failures':failed,'selection':selection}
        failed.append({'sha256':sha,'reason':trial['reason'],'fault':trial.get('fault')})
        if len(failed)>=MAX_PREFLIGHTS:break
    if failed:
        return {'ok':False,'decision':'skipped','reason':failed[-1]['reason'],'preflight_failures':failed}
    return {'ok':True,'decision':'skipped','reason':'NO_NEW_SUPPORTED_GAP','generated':False}


def _try_candidate(data,h,source,sha,selection):
    if S.static_check(source):return {'ok':False,'decision':'skipped','reason':'GENERATOR_STATIC_FAILURE'}
    tests=acceptance_cases(h)
    # Validate actual observation too using a separate arithmetic oracle;
    # also check the candidate declines altered, ambiguous inputs.
    m=(EN if h['lang']=='en' else JA).fullmatch(h['example'])
    a,b=int(m['a']),int(m['b'])
    tests.append({'text':h['example'],'gold':str(a+b if h['lang']=='en' else a*b)})
    # Require the generated code itself (not a pre-existing reader) to
    # solve every held-out numeric variant of this exact wording.
    from . import api
    positives=[t for t in tests if re.fullmatch(h['pattern'],t['text'])]
    probe,fault=S.run_reader(source,[t['text'] for t in positives])
    if fault or len(probe)!=len(positives):
        return {'ok':False,'decision':'skipped','reason':'POSITIVE_GATE_FAILED','fault':fault}
    for item,t in zip(probe,positives):
        if not item.get('spec'):
            return {'ok':False,'decision':'skipped','reason':'POSITIVE_GATE_FAILED'}
        result=api.evaluate(item['spec'],'self')
        if not result.get('ok') or not S._same(result.get('value'),t['gold']):
            return {'ok':False,'decision':'skipped','reason':'POSITIVE_GATE_FAILED'}
    negatives=[h['example']+' Extra information.',h['example'].replace(m['a'],m['a']+'?',1), 'not a mathematical problem']
    if h['pattern'].startswith(NAME):
        negatives.extend(bad+h['example'][m.end('who'):] for bad in ('Nobody','Each','If Anna','Tom and Sam'))
    out,fault=S.run_reader(source,negatives)
    if fault or len(out)!=len(negatives) or any(x.get('error') or x.get('spec') is not None for x in out):
        return {'ok':False,'decision':'skipped','reason':'NEGATIVE_GATE_FAILED','fault':fault}
    result=S.propose(data,source,'auto-'+sha[:16],tests=tests,example=h['example'],synthesis=selection,note='offline synthesis from own unread record; '+h['expr'])
    return {**result,'generated':True,'source_sha256':sha,'source':source,'hypothesis':h['expr'],'test_count':len(tests),'negative_count':len(negatives),'direct_positive_count':len(positives)}


def after_failure(data,result,text):
    """Called only after life.record and under the existing writer lock.
    Preserve the original failed result and report a separate post-growth result.
    """
    from . import api, growth, life, voice
    if result.get('answer') is not None or not growth.cannot_read(result):return result
    result['self_code_growth']=grow(data)
    if result['self_code_growth'].get('decision')=='adopted':
        retry=api.solve(text,llm='off',data=data,learn=False)
        result['post_growth_answer']=retry.get('answer')
        result['post_growth_voice']=voice.explain(text,retry,data)
        result['post_growth_route']=retry.get('route')
        if retry.get('answer') is not None:result['post_growth_life']=life.record(data,retry,text)
    return result
