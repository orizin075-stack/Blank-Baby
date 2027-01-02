"""strip_vars.py: (r119) the names the variables had in the source, left out of the classes: nobody reads them in the game (the lines' numbers stay, a crash still tells where). 310 KB of the import, which may not be larger than 30 MB."""
import struct


def strip(b):
    """the class without LocalVariableTable and LocalVariableTypeTable; the constant pool left as it is"""
    p=8; n=struct.unpack('>H',b[p:p+2])[0]; p+=2; names={}; i=1
    while i<n:
        t=b[p]
        if t==1: L=struct.unpack('>H',b[p+1:p+3])[0]; names[i]=b[p+3:p+3+L]; p+=3+L
        elif t in(3,4,9,10,11,12,17,18): p+=5
        elif t in(5,6): p+=9; i+=1
        elif t in(7,8,16,19,20): p+=3
        elif t==15: p+=4
        else: raise ValueError(t)
        i+=1
    out=[b[:p]]
    q=p+6; ni=struct.unpack('>H',b[q:q+2])[0]; q+=2+2*ni; out.append(b[p:q]); p=q; gone=0
    def attrs(p,inside):
        nonlocal gone
        c=struct.unpack('>H',b[p:p+2])[0]; p+=2; R=[]
        for _ in range(c):
            nm=names[struct.unpack('>H',b[p:p+2])[0]]; L=struct.unpack('>I',b[p+2:p+6])[0]; body=b[p+6:p+6+L]
            if nm in(b'LocalVariableTable',b'LocalVariableTypeTable'): gone+=6+L
            elif nm==b'Code' and inside:
                cl=struct.unpack('>I',b[p+10:p+14])[0]; e=p+14+cl; el=struct.unpack('>H',b[e:e+2])[0]; e+=2+8*el; sub,_e=attrs(e,False); nb=b[p+6:e]+sub; R.append(b[p:p+2]+struct.pack('>I',len(nb))+nb)
            else: R.append(b[p:p+6+L])
            p+=6+L
        return struct.pack('>H',len(R))+b''.join(R),p
    for _k in range(2):
        c=struct.unpack('>H',b[p:p+2])[0]; out.append(b[p:p+2]); p+=2
        for _ in range(c): out.append(b[p:p+6]); a,p=attrs(p+6,True); out.append(a)
    a,p=attrs(p,False); out.append(a); assert p==len(b); return b''.join(out),gone
