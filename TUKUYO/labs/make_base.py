#!/usr/bin/env python3
"""make_base.py DEST: lay out a fresh 'base' folder for the labs of 1.8 and 1.9, as their own setup does from the nested
zips (setup19.py, 1.8's install.py), but from the unpacked labs in this folder and on the fused TUKUYO system:

  DEST/runtime/                     the 1.2 tree (1.2 > 1.1 > 1.0 > Measured Workbench 1.0) and service.py
  DEST/TUKUYO_Inquiry_Bridge_1_8/   lab 1.8 (its lab.py is what 1.9 drives)
  DEST/TUKUYO_SYSTEM.json           which system and which public key the workbench uses (workbench/locate.py)

DEST must not exist. Then, from lab_1_9_method_learning/ (see its report, 再現):
  python -B prepare.py DEST LIVE ; python -B live_trial.py DEST LIVE > native_new.json ; python -B continuity.py DEST LIVE"""
import json,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def make(dest,system=None,anchor=None):
    dest=Path(dest).resolve()
    if dest.exists():raise SystemExit('DEST exists: '+str(dest))
    system=Path(system or HERE.parent/'system').resolve();anchor=Path(anchor or HERE.parent/'deliverables'/'TUKUYO_TRUST_ANCHOR.txt').resolve()
    if not (system/'run_tukuyo.py').is_file() or not anchor.is_file():raise SystemExit('system or anchor not found')
    dest.mkdir(parents=True)
    shutil.copytree(HERE/'runtime',dest/'runtime')
    shutil.copytree(HERE/'lab_1_8_inquiry_bridge',dest/'TUKUYO_Inquiry_Bridge_1_8')
    (dest/'TUKUYO_SYSTEM.json').write_text(json.dumps({'system':str(system),'anchor':str(anchor)},indent=1)+'\n',encoding='utf-8')
    return dest
if __name__=='__main__':print(make(*sys.argv[1:2]))
