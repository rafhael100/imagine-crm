"""Procedimento manual de homologação do painel #677 sobre #676, exclusivo deste candidato.

A direção autorizou excepcionalmente o piloto fictício sem pareceres independentes.
Não é o fluxo de promoção F252. Não cria atestados, usuários ou registros de negócio.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import difflib
import contextlib
import re
import subprocess
import sys
import time
import uuid

BASE='c96e665e14f56ce4d38804a1a98c5acff855c3b6'
SHA='a14266a5b3e37ce4a49091c5594a8f698e61244b'
RUN=51938426575
PROJECT='imagine-crm-private-journey'
HOST='crm-dev.imaginecomunica.com.br'
HOME=Path('/srv/imagine/private-crm-journey')
ENV=HOME/'runtime.env'
MARKER=HOME/'published.json'
WORK=HOME/'releases'/SHA
SRC=WORK/'source'
APP=PROJECT+"-app-1"
TAG=re.compile(r"^CRM_PRIVATE_IMAGE_TAG='([a-f0-9]{40})'$",re.M)
COMPOSE='infra/homologation/compose.yaml'
FILES=('app/Homologation/Controller.php','app/Homologation/Workspace.php',
       'app/Homologation/GuidedJourneys.php','app/Homologation/JourneyCatalog.php',
       'resources/views/crm-private-journey.blade.php','resources/views/crm-guided-journeys.blade.php')
STEP='begin'


def guard(ok):
    if not ok: raise RuntimeError('guard')


def progress(message):
    global STEP
    STEP=message
    print('Etapa',STEP,flush=True)


def clean(path):
    st=path.stat()
    guard(path.resolve()==path and st.st_uid==0 and not st.st_mode&0o022)
    return path


def read(path):
    guard(clean(path).is_file() and not path.stat().st_mode&0o077)
    return path.read_text()


def save(path,text):
    with path.open('x') as stream:
        stream.write(text)
        stream.flush()
        os.fsync(stream.fileno())


def atomic(path,text):
    temp=path.with_name(path.name+'.tmp677')
    save(temp,text)
    temp.replace(path)


def run(*args,cwd=HOME,raw=None,env=None,timeout=75):
    proc=subprocess.run(args,cwd=cwd,input=raw if raw is not None else b'',capture_output=True,
                        timeout=timeout,env=env)
    if proc.returncode:
        print('Falha',args[0],proc.returncode,flush=True)
        raise RuntimeError('process')
    return proc.stdout.decode().strip()


def git(*args):
    return run('git',*args,cwd=SRC,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'))


def image():
    return run('docker','inspect','-f','{{.Config.Image}}',APP)


def stable():
    return [run('docker','inspect','-f','{{.Id}} {{.State.StartedAt}} {{.State.Running}}',PROJECT+'-'+k+'-1') for k in ['postgres','redis']]


def proxy():
    files=sorted(str(path) for path in Path('/etc/nginx/sites-enabled').iterdir() if path.is_file())
    guard(files)
    return run('sha256sum',*files)


def check_source():
    progress('GitHub')
    if not SRC.exists():
        SRC.mkdir(mode=0o700)
        git('init','-q')
    clean(SRC)
    if not (SRC/COMPOSE).is_file():
        git('fetch','--quiet','--depth=2','https://github.com/rafhael100/imagine-crm.git',SHA)
        git('checkout','--quiet','--detach',SHA)
    guard(git('rev-parse','HEAD')==SHA and git('rev-parse','HEAD^')==BASE)
    guard(not git('status','--porcelain','--ignored'))
    progress('escopo')
    report=json.loads(run('python3','-IB','scripts/ops/private-crm-release-preflight.py',BASE,SHA,cwd=SRC))
    guard(report['status']=='MANUAL_REVIEW_REQUIRED' and report['deploy_approved'] is False
          and set(report['runtime_review_files'])==set(FILES) and report['files_changed']==14)
    run('python3','-IB','scripts/ops/test-private-crm-release-preflight.py',cwd=SRC)


def status():
    text=read(ENV)
    marker=json.loads(read(MARKER))
    current=marker['sha']
    guard(current in (BASE,SHA) and TAG.findall(text)==[current] and image()==PROJECT+':'+current)
    guard(all(x.endswith(' true') for x in stable()))
    return current,text


def health():
    progress('HTTP privado e HTTPS Dev')
    for i in range(3):
        try:
            # CRM22 forces Portuguese even on the EN/ES query. Keep all checks, including
            # arithmetic, locale-specific PT text, denied routes and auth separation.
            program=(SRC/'scripts/ops/private-crm-f253-canary.py').read_text()
            old='Visits → Leads → Customers'
            guard(program.count(old)==1)
            run('python3','-IB','-',cwd=SRC,raw=program.replace(old,'Visitas → Leads → Clientes').encode())
            break
        except RuntimeError:
            if i==2:raise
            time.sleep(1)
    def get(path):
        return run('curl','-q','-sS','--max-time','12','--noproxy','*','--resolve',
                   HOST+':443:127.0.0.1','-o','/dev/null','-w','%{http_code}','https://'+HOST+path)
    guard(get('/via-conta/entrar')=='200' and get('/via-conta/painel') in ('302','303','401','403'))


def scope():
    progress('titular de teste')
    values=json.loads(clean(Path('/opt/imagine-conta21/titular.json')).read_text())
    org,owner=str(uuid.UUID(values[0])),str(uuid.UUID(values[2]))
    # Restrict the read to the existing test owner in the verified Portal binding.
    sql=f"""BEGIN READ ONLY;
    SELECT t.expires_at FROM crm_private_accounts a JOIN crm_private_trials t USING(organization_id)
      JOIN crm_memberships m ON m.organization_id=a.organization_id AND m.global_identity_id=a.identity_id
      WHERE a.organization_id='{org}' AND a.identity_id='{owner}' AND a.role='client'
      AND a.team_role='owner' AND a.status='active' AND m.status='active' AND a.label ~ '^EMPRESA_TESTE_[A-Z0-9_]{{1,40}}$'
      AND t.started_at<=extract(epoch from now());
    ROLLBACK;"""
    expires=int(run('docker','exec','-i',PROJECT+'-postgres-1','psql','-XAtq','-v','ON_ERROR_STOP=1','-U',
                    'crm_homologation_owner','-d','imagine_crm_private_homologation',raw=sql.encode()))
    guard(expires>time.time())
    grant={org:dict(owner=owner,purpose='synthetic-internal',plan='professional',revision=1,slots=2,limit=100,
                    until=expires,allow=dict(lead=1,proposal=1,**{'return':1}))}
    return json.dumps(grant,separators=(',',':'))


def backup(env):
    progress('backup cifrado e restauração isolada')
    run('python3','-B','scripts/ops/backup-private-crm.py',str(HOME/'data/backups'),cwd=SRC,
        env=dict(os.environ,CRM_PRIVATE_ENV_FILE=str(env),CRM_PRIVATE_PROJECT=PROJECT),timeout=240)


# Preserve existing host bindings, image, entrypoint, trial state, tmpfs finance locks
# and Redis. Do not replace the F252 marker with the ID of a different build.
ROOT=Path('/opt/imagine-crm22')
WEB=PROJECT+'-web-1'
PATHS=[FILES[1],FILES[0],FILES[4]]
BEFORE=[
'5a3aeb6b0a9da1bf395a3a8d095cd407f96fdd186f0a56c5e5995bb47d45ff19',
'fd69b678315221c1b0a230ad35f319cae3e79b0a2e8a00359f0058f480199e2a',
'9b7d29ecb59fd1d9d2808bb33abd0a7759825377af4f99cf78ce4c881643d4ba']
REPORT=WORK/'pilot-verified.json'


def digest(body):
    return hashlib.sha256(body.encode()).hexdigest()


def merge(base,live,next_):
    # Translate only unchanged lines or boundaries. No patch fuzz.
    a,b,c=[x.splitlines(True) for x in (base,live,next_)]
    same={}
    for i,j,size in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        same.update({i+k:j+k for k in range(size)})
    for op,i,j,k,l in reversed(difflib.SequenceMatcher(None,a,c,autojunk=False).get_opcodes()):
        if op=='equal':continue
        start=same[i]
        guard(start>0 and same.get(i-1)==start-1 and b[start:start+j-i]==a[i:j])
        b[start:start+j-i]=c[k:l]
    return ''.join(b)


def assemble(old,base,new,grant):
    body=[merge(base[i],old[i],new[i]) for i in range(3)]
    def once(i,from_,to):
        guard(body[i].count(from_)==1)
        body[i]=body[i].replace(from_,to)
    # Only the three existing bind files are editable on CRM22. Compile the
    # two declarations and the Blade component inline, never into public files.
    block=''.join((SRC/f).read_text().split('namespace App\\Homologation;',1)[1] for f in FILES[2:4])
    tag='final readonly class Workspace'
    once(0,tag,block+'\n'+tag)
    if grant is not None:
        # UUIDs belong only to the private synthetic fixture on this machine.
        guard(re.fullmatch(r'[a-z0-9{}":,\-]+',grant))
        once(0,"getenv('CRM_PRIVATE_JOURNEYS_677')","'"+grant+"'")
    once(2,"@include('crm-guided-journeys',['panel'=>$data['journeyPanel']])",
         "@php\n    $panel=$data['journeyPanel'];\n@endphp\n"+(SRC/FILES[5]).read_text())
    guard("framework/finance78-" in body[0] and "$language='pt';" in body[1])
    return body


def mounted():
    rows=json.loads(run('docker','inspect','-f','{{json .Mounts}}',APP))
    result=[]
    clean(ROOT)
    for f in PATHS:
        p=clean(ROOT/Path(f).name)
        guard(p.is_file() and p.stat().st_nlink==1)
        guard(any(m['Source']==str(p) and m['Destination']=='/var/www/html/'+f and m['Type']=='bind' for m in rows))
        result.append(p)
    return result


def verify(paths,expected):
    for p,f,body in zip(paths,PATHS,expected,strict=True):
        guard(clean(p).read_text()==body)
        guard(run('docker','exec',APP,'sha256sum',f).split()[0]==digest(body))


def lint(bodies):
    for code in bodies[:2]:
        guard('No syntax errors' in run('docker','exec','-i',APP,'php','-l',raw=code.encode()))
    blade="""require 'vendor/autoload.php';
    $c=new Illuminate\\View\\Compilers\\BladeCompiler(new Illuminate\\Filesystem\\Filesystem(),'/tmp');
    echo $c->compileString(stream_get_contents(STDIN));"""
    compiled=run('docker','exec','-i',APP,'php','-r',blade,raw=bodies[2].encode())
    guard('Jornadas e automações' in compiled)
    guard('No syntax errors' in run('docker','exec','-i',APP,'php','-l',raw=compiled.encode()))


def checks(grant):
    probe="""require 'vendor/autoload.php';
    if(!class_exists(App\\Homologation\\Workspace::class))exit(31);
    $g=json_decode(stream_get_contents(STDIN),true,8,JSON_THROW_ON_ERROR);
    $o=array_key_first($g);
    $a=(object)['status'=>'active','role'=>'client','team_role'=>'owner','organization_id'=>$o,'identity_id'=>$g[$o]['owner']];
    $t=(object)['started_at'=>1,'expires_at'=>$g[$o]['until'],'organization_id'=>$o];
    $p=App\\Homologation\\JourneyCatalog::policy($a,$t,time());
    if(count($p['models']??[])!==3)exit(32);
    $a->team_role='member';
    if(App\\Homologation\\JourneyCatalog::policy($a,$t,time()))exit(33);
    """
    run('docker','exec','-i',APP,'php','-r',probe,raw=grant.encode())


def put(file,value):
    file.seek(0)
    data=value.encode()
    guard(file.write(data)==len(data))
    file.truncate()
    os.fsync(file.fileno())


def change(paths,old,new):
    guard(len(paths)==len(old)==len(new)==3)
    with contextlib.ExitStack() as stack:
        files=[stack.enter_context(clean(p).open('r+b',buffering=0)) for p in paths]
        for file,path,body in zip(files,paths,old):
            fcntl.flock(file,fcntl.LOCK_EX|fcntl.LOCK_NB)
            guard(os.fstat(file.fileno()).st_ino==path.stat().st_ino and file.read()==body.encode())
        verify(paths,old)
        try:
            for f,value in zip(files,new): put(f,value)
            verify(paths,new)
        except BaseException:
            for f,value in zip(files,old): put(f,value)
            raise


def swap(paths,old,new):
    progress('janela web CRM')
    guard(run('docker','inspect','-f','{{.State.Running}} {{.State.Paused}}',WEB)=='true false')
    run('docker','pause',WEB)
    try:
        time.sleep(1)
        change(paths,old,new)
    finally:
        run('docker','unpause',WEB)
    time.sleep(3)


def apply(paths,old,new,grant):
    before=stable(),proxy(),image()
    backup(ENV)
    guard(before==(stable(),proxy(),image()) and status()[0]==BASE and scope()==grant)
    verify(paths,old)
    try:
        swap(paths,old,new)
        progress('arquivos e política do piloto')
        verify(paths,new)
        checks(grant)
        health()
        guard(before==(stable(),proxy(),image()))
        atomic(REPORT,json.dumps(dict(manual_exception=True,independent_reviews=False,dev_only=True,
              previous=BASE,candidate=SHA,autoactivation=False,checksums=list(map(digest,new)))))
        print('CRM #677 instalado e verificado em CRM22')
    except BaseException:
        print('Interrompido em',STEP,flush=True)
        if [p.read_text() for p in paths]==new:swap(paths,new,old)
        verify(paths,old)
        health()
        print('Base CRM22 conferida')
        raise


def main(action):
    os.umask(0o077)
    guard(os.geteuid()==0 and sys.flags.isolated and __debug__)
    guard(action in ('plan','apply','verify','back') and clean(Path('/etc/imagine-marketing56/active')).read_text().strip()=='dev')
    clean(HOME)
    with (HOME/'upgrade-f252.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        clean(WORK)
        guard(status()[0]==BASE)
        check_source()
        health()
        progress('montagens CRM22')
        paths=mounted()
        now=[p.read_text() for p in paths]
        verify(paths,now)
        if list(map(digest,now))==BEFORE:
            if action=='back':return
            guard(action in ('plan','apply'))
            for p,b in zip(paths,now):
                dest=WORK/(p.name+'.crm22')
                if not dest.exists():save(dest,b)
                guard(read(dest)==b)
        elif not REPORT.exists():
            print('Base inesperada',list(map(digest,now)))
            guard(False)
        old=[read(WORK/(p.name+'.crm22')) for p in paths]
        guard(list(map(digest,old))==BEFORE)
        if action=='back':
            guard(json.loads(read(REPORT))['checksums']==list(map(digest,now)))
            swap(paths,now,old)
            verify(paths,old)
            health()
            print('CRM22 restaurado')
            return
        grant=scope()
        progress('compatibilidade e sintaxe')
        base=[git('show',BASE+':'+p)+'\n' for p in PATHS]
        base[2]='\n'+base[2]
        new=assemble(old,base,[(SRC/p).read_text() for p in PATHS],grant)
        if now==new:
            checks(grant)
            print('Piloto confirmado, sem alterações')
            return
        guard(now==old and action in ('plan','apply'))
        lint(new)
        print('Candidato validado',SHA,flush=True)
        if action=='apply':apply(paths,old,new,grant)


if __name__=='__main__':
    try:main(sys.argv[1])
    except Exception as error:
        import traceback
        print('Parada segura',STEP,type(error).__name__,[f.lineno for f in traceback.extract_tb(error.__traceback__)][-4:])
        sys.exit(1)
