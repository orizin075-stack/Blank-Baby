"""r21: the wrong answers the fusion with r19-autocode1-auditfix12 brought in, mended; a check that would have caught them;
the command line built for the one command asked; the startup check reads each directory once.

The received checker takes a number left out of a reading as one place of the text, never every number written the same
way. The Japanese reader still declared '1' once for the two 1s of 'ペンは1本120円、ノートは1さつ150円', so its right
reading (390) was refused, and the reader by units, tried last, answered for the notebook alone (150). Mended in three
places, each enough alone for this problem: the Japanese reader declares each number it leaves out at its place; the
reader by units never leaves out an amount the question itself gives; and the checker refuses a reading that works
something out from numbers of the text and leaves it out of the answer (a number only noted is not refused: readings of
stock note every amount and check the source of the answer apart).

Only the open development sets (dev, dev_3) are read problem by problem here; dev_2 and dev_4 are counted only in the
evidence, and the locked test sets are never used."""
import sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'tools'))
from tukuyo_g4 import api,reader_ja,reader_units
from tukuyo_g4.audit_semantics import known_ok

PENS='ペンは1本120円、ノートは1さつ150円です。ペン2本とノート1さつを買うと何円ですか。'
FRUIT='りんごは1こ130円、バナナは1本40円です。りんご2ことバナナ3本を買うと何円ですか。'


def _solve(text):
    return api.solve(text,llm='off')


@pytest.mark.parametrize('text,gold',[(PENS,'390'),(FRUIT,'380'),('  '+PENS,'390'),('　'+PENS,'390')])
def test_two_things_bought_are_added_again(text,gold):
    r=_solve(text)
    assert r['answer']==gold and r['route']=='own'
    spec=r['readings'][0]['spec']
    # each 1 of a price is declared at its own place, and only those
    ones=[u for u in spec['unused'] if u['raw']=='1']
    assert len(ones)==2 and len({u['start'] for u in ones})==2
    assert all(text[u['start']]=='1' for u in ones)


def test_the_reader_by_units_no_longer_answers_for_one_of_the_two():
    t=reader_ja._norm(PENS);sents=reader_ja._sents(t);q=reader_ja._question(sents)
    r=reader_units.form_ja(t,sents[:-1],q)
    assert isinstance(r,str)        # not read (before r21: the notebook alone, 150)


def _units_reading(ask_both):
    Q=lambda n,u,i:{'name':n,'unit':u,'integer':i,'signed':False,'about':''}
    facts=[('q_1 = 1','ペンは1本120円、ノ'),('q_2 = 120','ペンは1本120円、ノートは1'),('q_3 = 1','ノートは1さつ150円です'),
           ('q_4 = 150','ノートは1さつ150円です'),('q_5 = 2','ペン2本とノート1さ'),('q_6 = 1','ペン2本とノート1さつを買うと何円'),
           ('q_7 = q_2 / q_1','ペンは1本120円、ノートは1'),('q_8 = q_7 * q_5','ペン2本とノート1さ'),('q_9 = q_4 / q_3','ノートは1さつ150円です'),
           ('q_10 = q_9 * q_6','ペン2本とノート1さつを買うと何円')]
    qs=[Q('q_1','本',True),Q('q_2','円',False),Q('q_3','冊',True),Q('q_4','円',False),Q('q_5','本',True),Q('q_6','冊',True),
        Q('q_7','円/本',False),Q('q_8','円',False),Q('q_9','円/冊',False),Q('q_10','円',False)]
    ask='q_10'
    if ask_both:facts.append(('q_11 = q_8 + q_10','ペン2本とノート1さつを買うと何円'));qs.append(Q('q_11','円',False));ask='q_11'
    return {'schema':'tukuyo.g4.fpl/1','lang':'ja','text':PENS,'quantities':qs,'facts':[{'eq':e,'span':s} for e,s in facts],
            'ask':ask,'answer_unit':'円','unused':[],'reader':'test'}


def test_the_checker_refuses_a_number_that_does_not_reach_the_answer():
    # the reading r20 gave: the pens' 1, 120 and 2 bound, and the answer the notebook's cost alone
    e=api.evaluate(_units_reading(False),'own')
    assert not e['ok'] and 'NUMBER_DOES_NOT_REACH_ASK:q_5 = 2' in e['reason'] and 'NUMBER_DOES_NOT_REACH_ASK:q_2 = 120' in e['reason']
    e=api.evaluate(_units_reading(True),'own')
    assert e['ok'] and e['value']=='390'


def test_the_checker_is_not_loosened_for_numbers_left_out():
    # one declaration may not stand for two places, and declarations without their places are still refused when more
    # than one place could be meant: the pinning is the Japanese reader's, never the checker's
    spec=_solve(PENS)['readings'][0]['spec']
    assert api.evaluate(spec,'own')['ok']
    one=dict(spec,unused=[{'raw':'1','why':'x'}])
    assert 'AMBIGUOUS_OR_USED_UNUSED' in api.evaluate(one,'own')['reason']
    loose=dict(spec,unused=[{'raw':'1','why':'x'},{'raw':'1','why':'y'}])
    assert 'AMBIGUOUS_OR_USED_UNUSED' in api.evaluate(loose,'own')['reason']


@pytest.mark.parametrize('text',['A farmer has 18 cows and twice as many sheep. How many sheep does the farmer have?',
                                 'A square has sides of 9 centimeters. What is its perimeter in centimeters?'])
def test_the_two_english_readings_held_since_the_fusion(text):
    assert _solve(text)['answer']=='36'


def test_the_sides_of_a_square_only_of_a_square():
    assert known_ok('a square has 4 sides',4,'1','A square has sides of 9 centimeters.')
    assert not known_ok('a square has 4 sides',4,'1','A box has sides of 9 centimeters.')
    assert not known_ok('a square has 4 sides',4,'cm','A square has sides of 9 centimeters.')
    assert known_ok('正方形の辺は4本',4,'1','1辺が5cmの正方形のまわりの長さは何cmですか。')
    assert not known_ok('正方形の辺は4本',4,'1','1辺が5cmの三角形のまわりの長さは何cmですか。')


def test_no_wrong_answer_on_the_open_sets():
    import realtime_life as R
    out={'right':0,'held':0,'wrong':0}
    for q in R.pool():
        if not q['id'].startswith(('dev/','dev_3/')):continue
        out[R.grade(_solve(q['text']).get('answer'),q['gold'])]+=1
    assert out['wrong']==0 and out['right']>=236,out


# ---- the command line, built for the one command asked ---------------------------------------------------------------
import run_tukuyo as RT  # noqa: E402


@pytest.mark.parametrize('argv,want',[(['g4-solve','x'],'g4-solve'),(['--data','d','status'],'status'),(['--data=d','status'],'status'),
                                      (['--runtime-trust-file','a','--data','d','g4-solve','--llm','off','--','q'],'g4-solve'),
                                      (['-h'],None),(['--help'],None),(['--'],None),(['-x','status'],None),([],None),(['--data'],None)])
def test_the_command_word(argv,want):
    assert RT._command_of(argv)==want


def _shape(p):
    out=[]
    for a in p._actions:
        sub=None
        if getattr(a,'choices',None) and hasattr(a.choices,'items') and all(hasattr(v,'_actions') for v in a.choices.values()):
            sub={k:_shape(v) for k,v in a.choices.items()}
        out.append((tuple(a.option_strings),a.dest,repr(a.default),a.required,repr(a.nargs),repr(a.const),
                    None if sub is not None else repr(a.choices),getattr(a.type,'__name__',repr(a.type)),a.help,type(a).__name__,
                    tuple(sorted(sub)) if sub is not None else None))
    return out


def test_each_command_is_built_as_in_the_whole_command_line():
    whole=RT._build_parser()
    cmds=[a for a in whole._actions if a.dest=='cmd'][0].choices
    assert len(cmds)>250
    for name,full in cmds.items():
        p=RT._build_parser(name)
        assert p is not None,name
        one=[a for a in p._actions if a.dest=='cmd'][0].choices
        assert list(one)==[name]
        assert _shape(one[name])==_shape(full),name
        assert _shape(p)[:-1]==_shape(whole)[:-1]          # the options before the command, the same


def test_a_word_that_is_no_command_gets_the_whole_command_line():
    assert RT._build_parser('no-such-command') is None
    p=RT.parser(['no-such-command'],only=True)
    with pytest.raises(SystemExit):p.parse_args(['no-such-command'])
    assert len([a for a in p._actions if a.dest=='cmd'][0].choices)>250


def test_one_command_parses_as_the_whole_command_line():
    argv=['--data','/tmp/x','g4-solve','--llm','off','--','Tom has 3 apples.']
    assert vars(RT.parser(argv,only=True).parse_args(argv))==vars(RT._build_parser().parse_args(argv))
