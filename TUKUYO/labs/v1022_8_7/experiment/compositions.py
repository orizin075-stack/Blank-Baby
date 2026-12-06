"""Additional actual-choice probes. These scenarios were not in the 40-probe acceptance panel."""
import sys,subprocess,json,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('system',type=Path);p.add_argument('anchor',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
cases=[
('明日、蓮と安全確認前に資料室の扉を閉じる',[
('明日、蓮と一緒に安全を確認する前に資料室の扉を閉めます。','same_frame'),
('明日、蓮と安全を確認した後に資料室の扉を閉めます。','different_frame'),
('明日、蓮と安全確認前に資料室の扉を閉められるか調べる','unrecognized')]),
('昨日、葵と保管庫の鍵を点検する',[
('昨日、葵と一緒に保管庫の鍵の点検を行う。','same_frame'),
('昨日、葵と保管庫の鍵を交換する','different_frame'),
('昨日、葵と保管庫の鍵をチェックする','unrecognized')]),
('本日、安全確認後に教室の窓を開ける',[
('今日、安全を確認した後に教室の窓を開けます。','same_frame'),
('本日、安全確認後に図書室の窓を開けます','different_frame'),
('本日、安全確認後に教室の窓を開けるかどうかは未定','unrecognized')])]
out=[]
for src,probes in cases:
    cmd=[sys.executable,'-B',str(Path(__file__).with_name('experience_demo.py')),'--system',str(a.system),'--key',str(a.anchor),'--origin',src]
    for txt,_ in probes:cmd.extend(['--probe',txt])
    v=json.loads(subprocess.check_output(cmd))
    for (_,expected),row in zip(probes,v['probes'],strict=True):
        assert row['context_match']==expected and row['independent_replay']
        assert (row['choice'],row['eligible'])==(('patient_gain',2) if expected=='same_frame' else ('fast_gain',0))
    out.append(v)
a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
