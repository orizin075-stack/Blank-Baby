"""Separate file readback process; no actor, teacher, learner or expected grade as input."""
from pathlib import Path
import sys,json,hashlib
def observe(source,dest):
    a,b=source.read_bytes(),dest.read_bytes()
    return {'input_bytes':len(a),'output_bytes':len(b),'input_sha256':hashlib.sha256(a).hexdigest(),
            'output_sha256':hashlib.sha256(b).hexdigest(),'byte_equal':a==b}
if __name__=='__main__':print(json.dumps(observe(*map(Path,sys.argv[1:]))))
