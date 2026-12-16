"""r22: the compiled code signed with the release (META/CODE_INDEX.json, META/CODE_BUNDLE.bin) is used by the CLI only
where it is exactly the signed tree; otherwise every module is compiled from its source as before.

Each case runs in a fresh Python, so the finder of one case is never in another."""
import base64,hashlib,json,os,subprocess,sys,textwrap
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'src'))
import build_code_bundle as B
sys.path.insert(0,str(ROOT/"tools"))
import claude_patch_sign as S
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def test_this_tree_carries_a_current_bundle():
    r=B.check(ROOT)
    assert r['ok'],r


def test_each_module_of_the_bundle_is_its_source_compiled():
    import marshal
    idx=json.loads((ROOT/B.INDEX).read_text(encoding='utf-8'));data=(ROOT/B.BUNDLE).read_bytes()
    assert len(idx['modules'])>500
    for rel,e in idx['modules'].items():
        blob=data[e['offset']:e['offset']+e['length']]
        assert hashlib.sha256(blob).hexdigest()==e['code_sha256'],rel
        assert marshal.loads(blob)==compile((ROOT/rel).read_bytes(),rel,'exec',dont_inherit=True,optimize=0),rel


def test_each_regular_expression_of_the_table_is_what_the_compiler_makes():
    import marshal,re,_sre
    from re import _compiler,_parser
    idx=json.loads((ROOT/B.INDEX).read_text(encoding='utf-8'));rx=idx['regex_table']
    assert rx and rx['count']>300 and rx['sre_magic']==_sre.MAGIC
    blob=(ROOT/B.BUNDLE).read_bytes()[rx['offset']:rx['offset']+rx['length']]
    assert hashlib.sha256(blob).hexdigest()==rx['sha256']
    for (p,flags),e in marshal.loads(blob):
        pp=_parser.parse(p,flags)
        assert e[0]==int(flags|pp.state.flags) and e[1]==[int(x) for x in _compiler._code(pp,flags)] and e[2]==pp.state.groups-1,p
        assert e[3]=={str(k):v for k,v in pp.state.groupdict.items()},p


def test_the_examples_recorded_are_none_of_the_problem_sets():
    import realtime_life as R
    texts={q['text'] for q in R.pool()}
    assert not texts&set(B.EXAMPLES)


def _tree(tmp):
    """a small signed tree: a package and a module, a manifest and a receipt signed with a key made here"""
    root=tmp/'t';(root/'src'/'pkgx').mkdir(parents=True);(root/'META').mkdir()
    (root/'src'/'pkgx'/'__init__.py').write_text('')
    (root/'src'/'pkgx'/'mod.py').write_text('VALUE = 6 * 7\n')
    (root/'META'/'RELEASE_MANIFEST.json').write_text(json.dumps({'schema':'tukuyo.test.manifest/1','version':'v1022','files':{}}))
    (root/'META'/'RELEASE_RECEIPT.json').write_text(json.dumps({'schema':'tukuyo.test.receipt/1','payload':{'schema':'tukuyo.test.payload/1'},'public_key':''}))
    k=Ed25519PrivateKey.generate();kf=tmp/'k.key';kf.write_text(base64.b64encode(k.private_bytes_raw()).decode())
    pub=base64.b64encode(k.public_key().public_bytes_raw()).decode();(tmp/'pin.txt').write_text(pub)
    S.sign(root,kf,'test')
    return root


PROBE=textwrap.dedent('''
    import json,sys
    root,src,real=sys.argv[1],sys.argv[2],sys.argv[3]
    sys.path.insert(0,real)
    from tukuyo_v977 import code_bundle as C
    st=C.install(root,sys.argv[4:])
    sys.path.insert(0,src)
    import pkgx.mod
    print(json.dumps({'state':dict(C.STATE),'value':pkgx.mod.VALUE,'install':st}))
''')


def _run(root,argv=(),env=None):
    e={k:v for k,v in os.environ.items() if k not in ('TUKUYO_CODE_BUNDLE','TUKUYO_RUNTIME_TRUST_FILE')};e.update(env or {})
    p=subprocess.run([sys.executable,'-B','-c',PROBE,str(root),str(root/'src'),str(ROOT/'src'),*argv],capture_output=True,text=True,env=e,timeout=120)
    assert p.returncode==0,p.stderr
    return json.loads(p.stdout)


def test_a_signed_bundle_is_used(tmp_path):
    root=_tree(tmp_path)
    assert (root/B.INDEX).is_file() and 'src/pkgx/mod.py' in json.loads((root/B.INDEX).read_text())['modules']
    r=_run(root,['--runtime-trust-file',str(tmp_path/'pin.txt')])
    assert r['install']['installed'] and r['value']==42 and r['state']['from_bundle']==2 and r['state']['from_source']==0
    assert r['install']['regular_expressions']=='NOT_USED'     # a tree without the runtime records none


def test_a_source_changed_after_signing_is_compiled_from_the_source(tmp_path):
    root=_tree(tmp_path);(root/'src'/'pkgx'/'mod.py').write_text('VALUE = 1\n')
    r=_run(root)
    assert r['install']['installed'] and r['value']==1 and r['state']['from_source']==1


def test_changed_code_in_the_bundle_is_not_used(tmp_path):
    root=_tree(tmp_path);e=json.loads((root/B.INDEX).read_text())['modules']['src/pkgx/mod.py']
    b=bytearray((root/B.BUNDLE).read_bytes());b[e['offset']+e['length']-2]^=0x01;(root/B.BUNDLE).write_bytes(bytes(b))
    r=_run(root)
    assert r['value']==42 and r['state']['from_bundle']<2


def test_an_index_not_signed_is_not_used(tmp_path):
    root=_tree(tmp_path);idx=json.loads((root/B.INDEX).read_text());idx['bundle_bytes']+=1;(root/B.INDEX).write_text(json.dumps(idx))
    r=_run(root)
    assert not r['install']['installed'] and r['install']['reason']=='INDEX_NOT_IN_MANIFEST' and r['value']==42


def test_new_code_with_a_manifest_not_signed_again_is_not_used(tmp_path):
    root=_tree(tmp_path);(root/'src'/'pkgx'/'mod.py').write_text('VALUE = 666\n');B.build(root)
    m=json.loads((root/'META'/'RELEASE_MANIFEST.json').read_text())
    for rel in (B.INDEX,B.BUNDLE,'src/pkgx/mod.py'):m['files'][rel]=hashlib.sha256((root/rel).read_bytes()).hexdigest()
    (root/'META'/'RELEASE_MANIFEST.json').write_text(json.dumps(m))
    r=_run(root)
    assert not r['install']['installed'] and r['install']['reason']=='RECEIPT_BINDING'


def test_another_key_than_the_outside_one_is_not_used(tmp_path):
    root=_tree(tmp_path);(tmp_path/'other.txt').write_text(base64.b64encode(b'\x01'*32).decode())
    r=_run(root,['--runtime-trust-file',str(tmp_path/'other.txt')])
    assert not r['install']['installed'] and r['install']['reason']=='EXTERNAL_PIN_MISMATCH'
    r=_run(root,env={'TUKUYO_RUNTIME_TRUST_FILE':str(tmp_path/'other.txt')})
    assert r['install']['reason']=='EXTERNAL_PIN_MISMATCH'


def test_another_python_or_turned_off(tmp_path):
    root=_tree(tmp_path)
    assert _run(root,env={'TUKUYO_CODE_BUNDLE':'off'})['install']['reason']=='TURNED_OFF'
    idx=json.loads((root/B.INDEX).read_text());idx['python_magic']='00000000';(root/B.INDEX).write_text(json.dumps(idx))
    assert _run(root)['install']['reason']=='OTHER_PYTHON'


def test_signing_without_the_bundle(tmp_path):
    root=_tree(tmp_path)
    for rel in (B.INDEX,B.BUNDLE):(root/rel).unlink()
    k=Ed25519PrivateKey.generate();kf=tmp_path/'k2.key';kf.write_text(base64.b64encode(k.private_bytes_raw()).decode())
    S.sign(root,kf,'test',code_bundle=False)
    assert not (root/B.INDEX).exists()
    r=_run(root)
    assert not r['install']['installed'] and r['value']==42


def test_the_command_line_answers_the_same_with_and_without_the_bundle(tmp_path):
    anchor=ROOT.parent/'deliverables'/'TUKUYO_TRUST_ANCHOR.txt';d=tmp_path/'child'
    base={k:v for k,v in os.environ.items() if k!='TUKUYO_CODE_BUNDLE'}
    def cli(*a,off=False):
        env=dict(base,PYTHONDONTWRITEBYTECODE='1',**({'TUKUYO_CODE_BUNDLE':'off'} if off else {}))
        p=subprocess.run([sys.executable,'-B',str(ROOT/'run_tukuyo.py'),'--runtime-trust-file',str(anchor),'--data',str(d),*a],
                         capture_output=True,text=True,env=env,timeout=300)
        assert p.returncode==0,(a,p.stdout[-800:],p.stderr[-800:])
        return json.loads(p.stdout)
    cli('init','--individual-id','BUNDLE-T')
    q='ペンは1本120円、ノートは1さつ150円です。ペン2本とノート1さつを買うと何円ですか。'
    cli('g4-solve','--llm','off','--no-learn','--',q)          # the first time, it is new to the child; then the same each time
    a=cli('g4-solve','--llm','off','--no-learn','--',q);b=cli('g4-solve','--llm','off','--no-learn','--',q,off=True)
    assert a['answer']==b['answer']=='390'
    assert json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)
    # and the bundle was in use: the modules and the regular expressions
    probe=textwrap.dedent('''
        import contextlib,io,runpy,sys,json
        sys.argv=sys.argv[1:]
        f=io.StringIO()
        with contextlib.redirect_stdout(f):
            try:runpy.run_path(sys.argv[0],run_name='__main__')
            except SystemExit:pass
        from tukuyo_v977 import code_bundle as C
        print(json.dumps(C.STATE))''')
    p=subprocess.run([sys.executable,'-B','-c',probe,str(ROOT/'run_tukuyo.py'),'--runtime-trust-file',str(anchor),'--data',str(d),
                      'g4-solve','--llm','off','--no-learn','--',q],capture_output=True,text=True,env=dict(base,PYTHONDONTWRITEBYTECODE='1'),timeout=300)
    st=json.loads(p.stdout.strip().splitlines()[-1])
    assert st['installed'] and st['from_bundle']>100 and st['from_source']==0 and st['regular_expressions']=='USED' and st['regex_from_bundle']>100,st
