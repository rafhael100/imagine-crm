import pilot677 as p
import tempfile, pathlib
p.PROJECT='synthetic'
p.os.umask(0o077)
p.clean=lambda path:path
with tempfile.TemporaryDirectory() as d:
    for field in ['BASECFG','NEXTCFG','MARKER','ENV']:
        setattr(p,field,pathlib.Path(d)/field)
    p.WORK=pathlib.Path(d)
    p.save(p.BASECFG,'previous')
    p.save(p.NEXTCFG,'candidate')
    p.save(p.MARKER,'{"sha":"old"}')
    p.save(p.WORK/'published-before.json',p.read(p.MARKER))
    p.save(p.ENV,'previous')
    actions=[]
    p.switch=actions.append
    p.health=lambda:None
    p.stable=lambda:True
    p.proxy=lambda:True
    p.status=lambda:(p.BASE if p.read(p.ENV)=='previous' else p.SHA,p.read(p.ENV))
    p.backup=lambda env:None
    def fail(): raise RuntimeError('test')
    p.files_ok=fail
    try:p.apply()
    except RuntimeError:pass
    else:raise AssertionError
    assert actions==[True,False] and p.read(p.ENV)=='previous'
    p.files_ok=lambda:None
    p.apply()
    assert actions==[True,False,True] and p.read(p.ENV)=='candidate'
    p.rollback()
    assert p.read(p.ENV)=='previous'
    print('OK reversão em falha e manual em diretório temporário')
