from pathlib import Path
from tempfile import TemporaryDirectory
import sys,subprocess,shutil,json,os
B=Path(__file__).resolve().parent
with TemporaryDirectory() as td:
    p=Path(td);old=p/'old';old.mkdir()
    shutil.copyfile(B/'pilot_1_6_original.py',old/'pilot.py')
    os.link(B/'TUKUYO_Contrast_Lab_1_5.zip',old/'TUKUYO_Contrast_Lab_1_5.zip') if (B.stat().st_dev==p.stat().st_dev) else shutil.copyfile(B/'TUKUYO_Contrast_Lab_1_5.zip',old/'TUKUYO_Contrast_Lab_1_5.zip')
    for folder,mode,extra in [(old,'before',[]),(B,'after',['--patched'])]:
        actual=json.loads(subprocess.check_output([sys.executable,'-B',str(B/'boundary.py'),str(folder),str(p/mode),*extra]))
        assert actual['records']==json.loads((B/f'boundary_{mode}.json').read_bytes())['records']
    reaudit=json.loads(subprocess.check_output([sys.executable,'-B',str(B/'pilot.py'),'audit',str(p/'before')]))
    assert reaudit==json.loads((B/'original_data_reaudit.json').read_bytes())
    print('PASS original 1,001 failure, fix and in-place reread')
