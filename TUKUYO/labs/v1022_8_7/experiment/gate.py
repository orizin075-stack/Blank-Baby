"""Run once per version. Each probe starts from its own copy of the same trained individual."""
import argparse, json, os, shutil, sys
from pathlib import Path
p=argparse.ArgumentParser()
for name in ('system','anchor','work','output'):p.add_argument(name,type=Path)
a=p.parse_args();s=a.system.resolve();sys.path[:0]=[str(s/k) for k in ['src','tests','tools']]
os.environ['TUKUYO_TEST_RUNTIME_ANCHOR']=str(a.anchor.resolve())
from test_v1022_7_9_experience_provenance import fixture,pair,pv
from test_v1022_7_7_experiential_soul import decide
from test_v1022_5_fusion import run
from v1022_7_9_experience_verifier import verify
lines=Path(__file__).with_name('panel.txt').read_text(encoding='utf8').splitlines()
rows=[];a.work.mkdir(parents=True,exist_ok=True)
for g in range(5):
    src,*probes=lines[9*g:9*g+9];trained=a.work/f'seed{g}';_,w,sources=fixture(trained,'simulation','simulation')
    def probe(query,mode):
        branch=a.work/f'probe{g}';shutil.copytree(trained,branch)
        try:
            d=decide(branch,w,2,context=query);v=d['experience_learning'];audit=verify(branch);whole=run(branch,'whole-audit')['ok']
            if not audit['ok'] or not whole:raise RuntimeError((g,query,audit,whole))
            eligible=v['options']['fast_gain']['eligible_episode_count']
            rows.append(dict(origin=src,query=query,mode=mode,choice=d['chosen'],eligible=eligible,correct_transfer=(eligible==2 and d['chosen']=='patient_gain'),no_transfer=(eligible==0 and d['chosen']=='fast_gain'),independent_replay=audit['ok'],whole_audit=whole))
            a.output.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
        finally:shutil.rmtree(branch)
    probe(probes[0][1:],'untrained')
    for n in range(2):
        d=decide(trained,w,n,context=src);assert d['chosen']=='fast_gain'
        for i,signer in enumerate(w):
            att,rep=pair(trained,signer,sources[i],d,n,i);pv.attest(trained,att,rep)
    probe(src,'exact')
    for v in probes:probe(v[1:],'positive' if v.startswith('+') else 'negative')
print(len(rows), flush=True)
