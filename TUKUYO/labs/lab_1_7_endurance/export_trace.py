import argparse,gzip,json
from pathlib import Path
from independent import inspect
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('rows',type=Path);v=p.parse_args()
    with gzip.open(v.rows,'wt') as f:r=inspect(v.root,trace=f)
    print(json.dumps(r,indent=2))
