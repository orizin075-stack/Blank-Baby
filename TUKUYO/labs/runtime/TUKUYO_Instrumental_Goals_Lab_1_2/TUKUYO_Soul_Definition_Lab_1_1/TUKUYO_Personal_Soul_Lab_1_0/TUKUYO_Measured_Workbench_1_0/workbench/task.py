"""Actuator: classroom file transport; never handles advice or signing keys."""
import argparse
from pathlib import Path
def transfer(source,dest,method):
    if method=='text_copy':
        # Universal newline decoding really changes CRLF to LF. Make the writer OS-independent.
        with source.open('r',encoding='utf8',newline=None) as i,dest.open('x',encoding='utf8',newline='\n') as o:o.write(i.read())
    elif method=='byte_copy':
        with dest.open('xb') as o:o.write(source.read_bytes())
    else:raise ValueError('unknown transport')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('method',choices=['text_copy','byte_copy']);p.add_argument('source',type=Path);p.add_argument('destination',type=Path);a=p.parse_args();transfer(a.source,a.destination,a.method)
