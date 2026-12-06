"""Legitimate rival allocator requests the same free slot in a separate process."""
import fcntl,json,sys
from pathlib import Path
from world import place
p=Path(sys.argv[1]);kind=sys.argv[2]
with (p/'allocation.lock').open('a') as f:
    try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);first='acquired'
    except BlockingIOError:first='blocked'
    print(first,flush=True)
    fcntl.flock(f,fcntl.LOCK_EX)
    print(json.dumps(place(p,kind,'busy')),flush=True)
