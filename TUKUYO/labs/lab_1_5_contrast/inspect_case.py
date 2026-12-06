import argparse,json
from pathlib import Path
r=json.loads((Path(__file__).parent/'results.json').read_bytes())
p=argparse.ArgumentParser();p.add_argument('case',choices=r['worlds']);a=p.parse_args()
z=r['worlds'][a.case]
print(json.dumps(dict(features=['large','busy','ordinary_lane'],probe_pairs=z['pairs'],shadow=z['analysis'],adaptive_real_check=z["adaptive_real_check"],normal_disagreements=z['matched_normal_disagreement'],actions={k:{f:v[f] for f in ['direct','late']} for k,v in z['actions'].items()}),indent=2))
