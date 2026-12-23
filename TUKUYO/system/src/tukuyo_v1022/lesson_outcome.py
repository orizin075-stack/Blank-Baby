"""What one lesson changed, and what of it reaches the soul (soul law 6, r26; evidence_gen4/SOUL_LAW6_LESSONS_2026-12-22.md).

Before r26 every lesson reached the soul as the same small 'learning', under law 1, whether the child learned
everything or nothing in it. Now each problem of a lesson is answered before and after it, both answers are compared
with the teacher's, and the counts become at most two experiences:

  learning        relation: the teacher     how much became right, how much it knew, how much stayed out of reach
  self_confirmed  relation: 'self:lesson'   of the problems it had answered before the lesson, more were right than wrong
  self_error      relation: 'self:lesson'   more were wrong than right

The teacher's answer is taken as right: the child cannot tell a teacher who lies. So 'self:lesson' is a record apart from
the ways of reading ('self:v1022', ...): those decide whether it answers at all, and one teacher's word must not silence
a right answer. Only counts reach the soul, never a word of the lesson; a teacher named like a relation of the soul
('self:...', 'parent:...') is kept apart from it. Comparing is careful: what cannot be compared is 'unclear' and counts
for nothing.
"""
from __future__ import annotations
import re,unicodedata

LAW=8      # 6 before r30, 7 before r31: the same for a lesson; what it lives of a teacher's failures differs (laws 7 and 8)
SKILL='lesson'
RIGHT=('right','held')

def _plain(x):return re.sub(r'[\s。!「」、]','',unicodedata.normalize('NFKC',str(x))).rstrip('.')
_DENIES=re.compile(r'(?:ません|ない|いいえ|違います)$')
_ASKS_A_DENIAL=re.compile(r'(?:ない|ません)(?:の|ん)?(?:です|でしょう)?か[?？。]?\s*$')   # はい to 降りませんか: which way it goes cannot be told

def _number(x):
    """'19個', '19' or '19.5kg' as (number, unit); None for anything longer"""
    m=re.fullmatch(r'(-?\d[\d,]*(?:\.\d+)?(?:/\d+)?)(\D{0,3})',re.sub(r'[\s。!！]','',unicodedata.normalize('NFKC',str(x))).rstrip('.'))
    if not m:return None
    a,_,b=m[1].replace(',','').partition('/')
    if '.' in a and not b:a=a.rstrip('0').rstrip('.')
    return (a+('/'+b if b else ''),m[2])

def compare(example,answer):
    """one answer against the teacher's: 'right', 'held' (it rightly said that it cannot be told), 'wrong', 'none' (no
    answer where there is one) or 'unclear' (they cannot be compared)"""
    if 'expected_answer' not in example:return 'unclear'      # e.g. a lesson of another name only: nothing to compare with
    want=example['expected_answer']                           # None: the teacher says that it cannot be told
    if answer is None:return 'held' if want is None else 'none'
    if want is None:return 'wrong'
    got,plain=_plain(answer),_plain(want)
    more=example.get('accepted_answers');accepted=[want,*(more if isinstance(more,list) else [])]
    if example.get('expected_value') is not None:accepted.append(example['expected_value'])
    # a fact taught with the problem, when the teacher's answer says it: 彩は福岡に住んでいます -> 福岡
    facts=example.get('facts');accepted+=[f['value'] for f in (facts if isinstance(facts,list) else []) if isinstance(f,dict) and f.get('value') and _plain(f['value']) in plain]
    if got in {_plain(x) for x in accepted}:return 'right'
    a,b=_number(want),_number(answer)
    if a:
        if not b:return 'unclear'
        return 'right' if a[0]==b[0] and (not a[1] or not b[1] or a[1]==b[1]) else 'wrong'
    if plain in ('はい','いいえ'):
        if b or _ASKS_A_DENIAL.search(str(example.get('question',''))):return 'unclear'
        return 'right' if (plain=='いいえ')==bool(_DENIES.search(got)) else 'wrong'
    return 'unclear'

def outcome(examples,before,after):
    """the counts of a lesson: before and after are its answers (None: none) to each problem"""
    c={'problems':len(examples),'right_before':0,'held_before':0,'wrong_before':0,'none_before':0,'unclear_before':0,
       'newly_right':0,'still_not':0,'lost':0}
    for e,b,a in zip(examples,before,after):
        x,y=compare(e,b),compare(e,a);c[x+'_before']+=1
        if x in RIGHT:c['lost']+=y in ('wrong','none')
        elif x!='unclear':
            c['newly_right']+=y in RIGHT;c['still_not']+=y in ('wrong','none')
    return c

def relation(teacher):
    """the teacher as the soul keeps them; a name that would be read as its own reading or as a parent is kept apart"""
    t=str(teacher);return 'teacher:'+t if t.startswith(('self:','parent:')) else t

def experiences(c,teacher,about=None):
    """[(kind, valence, importance, theme, relation)] of one lesson, from its counts alone"""
    from tukuyo_g4.topics import theme                         # r28: what the lesson was about, when most of it was about one thing
    n=c['problems'];r,w=c['right_before'],c['wrong_before'];g=c['newly_right']/n;out=[]
    if r>w:out.append(('self_confirmed',0.2,round(0.15*(r-w)/n,6),'g4:self_knowledge','self:'+SKILL))
    if w>r:out.append(('self_error',-0.3,round(0.3*(w-r)/n,6),'g4:self_knowledge','self:'+SKILL))
    known=(r+c['held_before'])/n
    out.append(('learning',round(0.5*g+0.1*known-0.1*c['still_not']/n,6),round(0.1+0.9*g,6),theme('teacher-dialogue',about),relation(teacher)))
    return out
