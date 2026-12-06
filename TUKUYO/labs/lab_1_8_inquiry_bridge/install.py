from pathlib import Path
import zipfile,json,hashlib,io,sys
B=Path(__file__).resolve().parent
def unpack(d):
    data=(B/'TUKUYO_Endurance_Pilot_1_7.zip').read_bytes()
    if hashlib.sha256(data).hexdigest()!='199fef4bf408aeb25475893394fe13196ff0666b8e359f029dd91c95bca8fa86':raise ValueError('parent hash')
    d.mkdir(parents=True)
    for end in ('1_5','1_4','1_3','1_2'):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if z.testzip():raise ValueError('CRC')
            name,=[s for s in z.namelist() if s.endswith(end+'.zip')]
            if end=='1_4':
                code,=[s for s in z.namelist() if s.endswith('/service.py')]
                (d/'service.py').write_bytes(z.read(code))
            data=z.read(name)
    with zipfile.ZipFile(io.BytesIO(data)) as z:z.extractall(d)
if __name__=='__main__':unpack(Path(sys.argv[1]))
