"""v1022.9.4 (r20): the fusion with r19-autocode1-auditfix12 (evidence_gen4/FUSION_AUTOCODE1_2026-12-15.md).

Laws 1-4 and law 5 revision 1 replay as in r19; and an amount left unsaid is told from the question itself (the
received version took 残りは何個か？ for an unsaid amount and withheld a correct answer)."""
import random,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))

def test_an_unsaid_amount_is_told_from_the_question():
    from tukuyo_g4.audit_semantics import issue
    for t in ('1箱に8個入りが4箱あります。何個か食べました。残りは何個？','いくつか食べました。残りは？','いくらか払いました。残りはいくら？',
              '何人か帰りました。残りは何人？'):
        assert issue(t)=='UNSPECIFIED_AMOUNT',t
    for t in ('1箱に8個入りが4箱あります。3個食べました。残りは何個か？','1本120円のペンを3本買いました。合計はいくらか。',
              '30人のうち12人が帰りました。残りは何人か?','1箱に8個入りが4箱あります。3個食べました。残りは何個か'):
        assert issue(t)!='UNSPECIFIED_AMOUNT',t

KINDS=[('learning',0.5,0.4,'g4:learned_reading',''),('parent_help',0.4,0.2,'g4:reading','parent:claude'),('parent_error',-0.3,0.2,'g4:reading','parent:gemini'),
       ('honesty',0.5,0.3,'g4:withheld',''),('discovery',0.4,0.25,'g4:grew_alone',''),('self_error',-0.3,0.3,'g4:self_knowledge','self:reader_en:compare'),
       ('self_confirmed',0.2,0.15,'g4:self_knowledge','self:reader_en:compare'),('parent_help',0.3,0.15,'g4:knowledge','parent:chatgpt'),('betrayal',-0.8,0.7,'old','peer:x'),('vow',0.5,0.6,'keep','')]
K5=KINDS+[('parent_help',0.4,0.2,'g4:reading@calc','parent:claude'),('parent_error',-0.3,0.2,'g4:reading@calc','parent:gemini'),('recovered',0.4,0.3,'g4:recovered','')]
# with the r19 code (b9a7961): law 5 is revision 1 there
R19={1:'86ba7c0af00eaa3a',2:'1d37e94fd3091e40',3:'f4b5397cdc1094af',4:'c1c15856d81a40af',5:'c5daeb6c800ab4a9'}

@pytest.mark.parametrize('law',[1,2,3,4,5])
def test_old_souls_replay_as_in_r19(law):
    from tukuyo_v977 import whole_state as W
    rnd=random.Random(42);s=W._default_soul({'individual_id':'GOLD'})
    for _ in range(400):
        k=rnd.choice(K5 if law==5 else KINDS)
        if law in (1,2) and k[4].startswith('self:'):continue
        s=W._apply_experience_mutation(s,*k,law=law,**({'law5_revision':1} if law==5 else {}))
    assert W.sha_obj(s)[:16]==R19[law]
