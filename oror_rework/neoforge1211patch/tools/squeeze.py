"""squeeze.py (r117): the same bytes, packed better: pictures (every dot kept as it is) and structures (what is in them kept as it is). What was once done is kept beside, by its sum."""
import gzip, hashlib, io, os

HOME = os.environ.get('OROR_SQUEEZED', os.path.expanduser('~/.cache/oror_squeeze'))


def _dots(b):
    from PIL import Image
    im = Image.open(io.BytesIO(b))
    return im.size, im.convert('RGBA').tobytes()


def one(a):
    name, d = a
    if name.endswith('.obj'):                                           # (r121) the same model in fewer letters: obj_pack.py
        import obj_pack
        t = d.decode('utf-8')
        q = obj_pack.pack(t)
        assert obj_pack.read(t) == obj_pack.read(q), name
        return q.encode('utf-8')
    png, gz = name.endswith('.png'), name.endswith('.nbt') and d[:2] == b'\x1f\x8b'
    if not (png or gz) or len(d) < 90:
        return d
    p = os.path.join(HOME, hashlib.sha1(d).hexdigest())
    if os.path.exists(p):
        r = open(p, 'rb').read()
        return r or d
    import zopfli.gzip
    import zopfli.png
    try:
        r = zopfli.png.optimize(d, lossy_transparent=False, lossy_8bit=False) if png else zopfli.gzip.compress(gzip.decompress(d), numiterations=8)
        same = _dots(r) == _dots(d) if png else gzip.decompress(r) == gzip.decompress(d)
    except Exception:                                                   # (what it cannot read stays as it is)
        r, same = b'', False
    if not same or len(r) >= len(d):
        r = b''
    os.makedirs(HOME, exist_ok=True)
    open(p + '.new', 'wb').write(r)
    os.replace(p + '.new', p)
    return r or d


def all_of(entries):
    """[(name, bytes)] -> [bytes]"""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        return list(pool.map(one, entries, chunksize=8))


if __name__ == '__main__':                                              # squeeze.py <jar>: done beforehand, for the release to find
    import sys
    import zipfile
    z = zipfile.ZipFile(sys.argv[1])
    L = [(i.filename, z.read(i)) for i in z.infolist() if i.filename.endswith(('.png', '.nbt'))]
    R = all_of(L)
    print(len(L), sum(len(d) for _, d in L), '->', sum(map(len, R)))
