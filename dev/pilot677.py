"""Procedimento manual de homologação do painel #677 sobre #676, exclusivo deste candidato.

A direção autorizou excepcionalmente o piloto fictício sem pareceres independentes.
Não é o fluxo de promoção F252. Não cria atestados, usuários ou registros de negócio.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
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
CFG=WORK/'scope.json'
APP=PROJECT+'-app-1'
BASECFG=WORK/'runtime-before.env'
NEXTCFG=WORK/'runtime-next.env'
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
    for i in range(16):
        try:
            run('python3','-IB','scripts/ops/private-crm-f253-canary.py',cwd=SRC)
            break
        except RuntimeError:
            if i==15:raise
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
      AND a.team_role='owner' AND a.status='active' AND m.status='active' AND a.label='EMPRESA_TESTE_IMAGINE_DEV'
      AND t.started_at<=extract(epoch from now());
    ROLLBACK;"""
    expires=int(run('docker','exec','-i',PROJECT+'-postgres-1','psql','-XAtq','-v','ON_ERROR_STOP=1','-U',
                    'crm_homologation_owner','-d','imagine_crm_private_homologation',raw=sql.encode()))
    guard(expires>time())
    grant={org:dict(owner=owner,purpose='synthetic-internal',plan='professional',revision=1,slots=2,limit=100,
                    until=expires,allow=dict(lead=1,proposal=1,**{'return':1}))}
    return json.dumps({'services':{'app':{'environment':{'CRM_PRIVATE_JOURNEYS_677':json.dumps(grant,separators=(',',':'))}}}})


def compose(envfile,config,pilot,*args):
    args0=['docker','compose','--env-file',str(envfile),'-p',PROJECT,'-f',str(config)]
    if pilot:args0+=['-f',str(CFG)]
    return run(*args0,*args,timeout=120)


def files_ok():
    for path in FILES:
        got=run('docker','exec',APP,'sha256sum',path).split()[0]
        guard(got==hashlib.sha256((SRC/path).read_bytes()).hexdigest())
    # Validate PHP and model eligibility against the single scoped synthetic grant. No user session.
    probe="""require 'vendor/autoload.php';
    $g=json_decode(getenv('CRM_PRIVATE_JOURNEYS_677'),true,8,JSON_THROW_ON_ERROR);
    if(count($g)!==1)exit(31);
    $o=array_key_first($g);
    $a=(object)['status'=>'active','role'=>'client','team_role'=>'owner','organization_id'=>$o,'identity_id'=>$g[$o]['owner']];
    $t=(object)['started_at'=>1,'expires_at'=>$g[$o]['until'],'organization_id'=>$o];
    $p=App\\Homologation\\JourneyCatalog::policy($a,$t,time());
    if(count($p['models']??[])!==3 || !class_exists(App\\Homologation\\Workspace::class))exit(32);
    $a->team_role='member';
    if(App\\Homologation\\JourneyCatalog::policy($a,$t,time()))exit(33);
    """
    run('docker','exec',APP,'php','-r',probe)


def backup(env):
    progress('backup cifrado e restauração isolada')
    run('python3','-B','scripts/ops/backup-private-crm.py',str(HOME/'data/backups'),cwd=SRC,
        env=dict(os.environ,CRM_PRIVATE_ENV_FILE=str(env),CRM_PRIVATE_PROJECT=PROJECT),timeout=240)


def prepare(text):
    for path,body in [(BASECFG,text),(NEXTCFG,TAG.sub("CRM_PRIVATE_IMAGE_TAG='"+SHA+"'",text)),
                      (WORK/'published-before.json',read(MARKER)),(CFG,scope())]:
        if not path.exists():save(path,body)
        guard(read(path)==body)
    progress('projeto')
    progress("caminho compose")
    previous=Path(run('docker','inspect','-f','{{index .Config.Labels "com.docker.compose.project.config_files"}}',APP))
    guard(previous.is_absolute() and previous.is_file() and previous.resolve()==previous and previous.read_bytes()==(SRC/COMPOSE).read_bytes())
    if not (WORK/'previous.txt').exists():save(WORK/'previous.txt',str(previous))
    guard(read(WORK/'previous.txt')==str(previous))
    compose(NEXTCFG,SRC/COMPOSE,True,'config','--quiet')
    guard(run('docker','inspect','-f','{{.Image}}',APP)==run('docker','image','inspect','-f','{{.Id}}',PROJECT+':'+BASE))
    progress('imagem incremental sem rede')
    previous_files={'app/Homologation/Controller.php': '9067f9c9112572d047fcb3b15b9a3760d51dc7991cc327b54662f40626870290', 'app/Homologation/Workspace.php': 'f1c6606f0c2d24c02225f506b2fedc178361d5210b268c16f6efbcb9f0d8d5c2', 'resources/views/crm-private-journey.blade.php': 'b49e68fc7dee65f9a8ff77e7226fb83714566215cf3a344f6ee746e3605fb370'}
    for path, expected in previous_files.items():
        guard(run('docker','exec',APP,'sha256sum',path).split()[0]==expected)
    build='FROM '+PROJECT+':'+BASE+'\n'+''.join('COPY '+f+' /var/www/html/'+f+'\n' for f in FILES)
    if run('docker','image','ls','--quiet',PROJECT+':'+SHA):
        print('Imagem a conferir novamente',flush=True)
    run('docker','build','--network=none','--pull=false','-f','-','-t',PROJECT+':'+SHA,'.',raw=build.encode(),cwd=SRC,timeout=180)
    compose(NEXTCFG,SRC/COMPOSE,True,'run','--rm','-T','--no-deps','app','php','artisan','view:cache')


def switch(pilot):
    progress('app e web CRM' if pilot else 'retorno à #676')
    env,config=(NEXTCFG,SRC/COMPOSE) if pilot else (BASECFG,Path(read(WORK/'previous.txt')))
    for service in ['app','web']:
        compose(env,config,pilot,'up','-d','--no-deps','--no-build','--force-recreate',service)
    guard(image()==PROJECT+':'+(SHA if pilot else BASE))


def rollback():
    switch(False)
    atomic(ENV,read(BASECFG))
    atomic(MARKER,read(WORK/'published-before.json'))
    health()
    guard(status()[0]==BASE)
    print('Retorno à #676 confirmado')


def apply():
    old=stable(),proxy()
    backup(BASECFG)
    guard(old==(stable(),proxy()) and status()==(BASE,read(BASECFG)))
    try:
        switch(True)
        health()
        progress('arquivos, escopo e serviços preservados')
        files_ok()
        guard(old==(stable(),proxy()))
        marker=json.loads(read(WORK/'published-before.json'))
        marker.update(sha=SHA,previous_sha=BASE,workflow_run=RUN,latest_maintenance='manual-synthetic-677')
        atomic(ENV,read(NEXTCFG))
        atomic(MARKER,json.dumps(marker,indent=2)+'\n')
        guard(status()[0]==SHA)
        save(WORK/'pilot.json',json.dumps(dict(manual_exception=True,independent_reviews=False,
             dev_only=True,previous=BASE,candidate=SHA,autoactivation=False,config=CFG.name)))
        print('CRM #677 instalado e verificado')
    except BaseException:
        print('Interrompido em',STEP,flush=True)
        rollback()
        raise


def main(action):
    os.umask(0o077)
    guard(os.geteuid()==0 and sys.flags.isolated and __debug__)
    guard(action in ('plan','apply','verify','back') and clean(Path('/etc/imagine-marketing56/active')).read_text().strip()=='dev')
    clean(HOME)
    with (HOME/'upgrade-f252.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        WORK.mkdir(mode=0o700,exist_ok=True)
        clean(WORK)
        progress('revisão e serviços')
        current,text=status()
        check_source()
        if current==SHA and action=='back':return rollback()
        health()
        if current==SHA:
            files_ok()
            print('CRM #677 verificado, sem alteração')
            return
        guard(action in ('plan','apply'))
        prepare(text)
        print('Candidato validado',SHA,flush=True)
        if action=='apply':apply()


if __name__=='__main__':
    try:main(sys.argv[1])
    except Exception as error:
        import traceback
        print('Parada segura',STEP,type(error).__name__,[f.lineno for f in traceback.extract_tb(error.__traceback__)][-4:])
        sys.exit(1)
