"""Where the TUKUYO system the workbench runs on is (fusion v1022.8.7+gen4-r13).

The received package carried its own copy of the system beside the workbench (../v8_7/system and its key). In the fused
distribution the labs run on the fused system instead: TUKUYO/system with TUKUYO/deliverables/TUKUYO_TRUST_ANCHOR.txt,
found above this folder; or a TUKUYO_SYSTEM.json file in a folder above ({"system": DIR, "anchor": FILE}, written by
labs/make_base.py for a runtime copied elsewhere); or the environment (TUKUYO_SYSTEM_DIR and TUKUYO_TRUST_ANCHOR)."""
import json,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
def system():
    own=HERE.parent/'v8_7'
    if (own/'system'/'run_tukuyo.py').is_file():return own/'system',own/'EXPERIMENTAL_ANCHOR.txt'
    if os.environ.get('TUKUYO_SYSTEM_DIR') and os.environ.get('TUKUYO_TRUST_ANCHOR'):
        return Path(os.environ['TUKUYO_SYSTEM_DIR']).resolve(),Path(os.environ['TUKUYO_TRUST_ANCHOR']).resolve()
    for p in HERE.parents:
        if (p/'TUKUYO_SYSTEM.json').is_file():
            d=json.loads((p/'TUKUYO_SYSTEM.json').read_text(encoding='utf-8'))
            return Path(d['system']).resolve(),Path(d['anchor']).resolve()
        if (p/'system'/'run_tukuyo.py').is_file() and (p/'deliverables'/'TUKUYO_TRUST_ANCHOR.txt').is_file():
            return p/'system',p/'deliverables'/'TUKUYO_TRUST_ANCHOR.txt'
    raise SystemExit('TUKUYO system not found: set TUKUYO_SYSTEM_DIR and TUKUYO_TRUST_ANCHOR')
