import pilot677 as p
import tempfile, pathlib
p.PROJECT='synthetic'
p.os.umask(0o077)
p.clean=lambda path:path
assert p.merge('a\nb\nc\n','z\na\nb\nc\n','a\nc\n')=='z\na\nc\n'
try:p.merge('a\nb\nc\n','a\nu\nc\n','a\nc\n')
except (RuntimeError, KeyError):pass
else:raise AssertionError('conflicting overlay')
with tempfile.TemporaryDirectory() as d:
    p.REPORT=pathlib.Path(d)/'status.json'
    paths=[pathlib.Path(d)/str(i) for i in range(3)]
    old=['before']*3
    new=['after']*3
    for path in paths:p.save(path,'before')
    p.health=lambda:None
    p.stable=p.proxy=p.image=p.scope=lambda:True
    p.status=lambda:(p.BASE,None)
    p.backup=lambda env:None
    def verify(paths,bodies):
        assert [x.read_text() for x in paths]==bodies
    p.verify=verify
    p.swap=p.change
    def fail(grant): raise RuntimeError('test')
    p.checks=fail
    try:p.apply(paths,old,new,True)
    except RuntimeError:pass
    else:raise AssertionError
    verify(paths,old)
    assert not p.REPORT.exists()
    p.checks=lambda grant:None
    p.apply(paths,old,new,True)
    verify(paths,new)
    p.change(paths,new,old)
    verify(paths,old)
    print('OK conflito, reversão em falha e manual em diretório temporário')
