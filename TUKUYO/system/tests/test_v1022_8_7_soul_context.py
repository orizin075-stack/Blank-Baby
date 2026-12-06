from pathlib import Path
import sys
import pytest
from tukuyo_v1022 import soul_context
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from v1022_7_9_experience_verifier import independent_frame
from test_v1022_7_7_experiential_soul import decide
from test_v1022_7_9_experience_provenance import fixture, pair, pv

@pytest.mark.parametrize('a,b,equal',[
 ('明日、蓮と安全確認前に資料室の扉を閉じる','明日、蓮と一緒に安全を確認する前に資料室の扉を閉めます。',True),
 ('保管庫の鍵を検査する','保管庫の鍵を交換する',False),
 ('本日、葵と教室の窓を開けます','今日、蓮と教室の窓を開ける',False),
 ('明日、保管庫の鍵を点検する','保管庫の鍵を点検する',False),
 ('安全を確認した後に資料室の扉を開ける','安全を確認する前に資料室の扉を開ける',False)])
def test_compositions(a,b,equal):
    x,y=soul_context.frame(a),soul_context.frame(b)
    assert x and y and (x==y)==equal
    assert list(x)==independent_frame(a) and list(y)==independent_frame(b)

@pytest.mark.parametrize('s',['教室の窓を閉じるかもしれない','教室の窓を開けるなら','教室の窓を開ける。。','教室の窓を開ける。閉める','葵の代わりに図書室の窓を閉める','倉庫を見回る。'])
def test_unconsumed_meaning_never_transfers(s):
    assert soul_context.frame(s) is None and independent_frame(s) is None

@pytest.mark.parametrize('scope,origin',[('external_channel','external_observation'),('teacher','teacher')])
def test_non_simulated_history_keeps_literal_matching(tmp_path,scope,origin):
    d=tmp_path/'individual';_,w,s=fixture(d,scope,origin)
    for n in range(2):
        row=decide(d,w,n,context='保管庫の鍵を点検する')
        for i,signer in enumerate(w):
            a,r=pair(d,signer,s[i],row,n,i);pv.attest(d,a,r)
    row=decide(d,w,2,context='保管庫の鍵を検査する。')
    assert row['chosen']=='fast_gain'
    cert=row['experience_learning']
    assert 'context_binding' not in cert and cert['options']['fast_gain']['eligible_episode_count']==0
