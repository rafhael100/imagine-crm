<?php

declare(strict_types=1);

use App\Core\Identity\{GlobalIdentity,GuardPrincipalSource,SessionAuthority};
use App\Homologation\Workspace;
use Illuminate\Auth\{EloquentUserProvider,SessionGuard};
use Illuminate\Database\PostgresConnection;
use Illuminate\Support\Str;
use Illuminate\Session\{ArraySessionHandler,Store};
use Symfony\Component\HttpKernel\Exception\HttpExceptionInterface;

function ensure(bool $pass): void {
    if (!$pass) throw new RuntimeException('Assertion failed at '.debug_backtrace()[0]['line']);
}
function denied(Closure $callback, int $expected): void {
    try { $callback(); }
    catch (HttpExceptionInterface $e) { ensure($e->getStatusCode()===$expected); return; }
    throw new RuntimeException("Expected denial $expected");
}

$base = dirname(__DIR__,2);
$vendor = getenv('CRM_VENDOR') ?: $base.'/vendor';
$loader = require $vendor.'/autoload.php';
$loader->setClassMapAuthoritative(false);
$loader->setPsr4('App\\',$base.'/app');
$socket = getenv('LAB_DIR');
ensure((bool)preg_match('~^/tmp/journeys677\.[a-zA-Z0-9]{8}$~D',$socket));
ensure(is_file($socket.'/data/postmaster.pid') && is_file($socket.'/data/PG_VERSION'));
$dbname = 'imagine_crm_private_homologation';
$port = (int)getenv('PGPORT');
ensure($port>=1024 && $port<=65535);
$dsn = "pgsql:host=127.0.0.1;port=$port;dbname=$dbname";
$seed = new PDO($dsn,'fixture677',getenv('PGPASSWORD'));
ensure($seed->query("select current_setting('data_directory')")->fetchColumn()===$socket.'/data');
ensure($seed->query('select count(*) from crm_organizations')->fetchColumn()==0);
$orgs=$owners=$grants=[];
$now=time();
for ($i=0; $i<2; $i++) {
    $id=$owners[$i]=(string)Str::uuid();
    $org=$orgs[$i]=(string)Str::uuid();
    $seed->exec("INSERT INTO crm_global_identities(id) VALUES ('$id');
        INSERT INTO crm_organizations(id) VALUES ('$org');
        INSERT INTO crm_memberships(id,organization_id,global_identity_id,status) VALUES (gen_random_uuid(),'$org','$id','active');
        INSERT INTO crm_private_accounts(identity_id,organization_id,label,created_at) VALUES ('$id','$org','EMPRESA_TESTE_$i',$now);
        INSERT INTO crm_private_trials VALUES ('$org',$now-7200,$now-7200+1209600);
        INSERT INTO crm_private_preferences(organization_id) VALUES ('$org');
        INSERT INTO crm_private_funnels VALUES (gen_random_uuid(),'$org','FUNIL_TESTE_A',$now)");
    $grants[$org]=['owner'=>$id,'plan'=>$i?'basic':'professional','slots'=>2,'limit'=>3,
        'purpose'=>'synthetic-internal','revision'=>1,'until'=>$now+600,'allow'=>['lead'=>1,'return'=>1,'proposal'=>1]];
}
$app = new Illuminate\Foundation\Application($base);
$app->instance('env','staging');
$profile=['driver'=>'pgsql','host'=>'127.0.0.1','database'=>$dbname,'port'=>5432];
foreach (['pgsql'=>'app','crm_iam'=>'iam'] as $name=>$role) {
    $user = 'crm_homologation_'.$role;
    $settings[$name]=$profile+['username'=>$user,'password'=>getenv('CRM_PRIVATE_'.strtoupper($role).'_PASSWORD')];
    $connections[$name]=new PostgresConnection(new PDO($dsn,$user,$settings[$name]['password']),$dbname,'',$settings[$name]);
}
$app->instance('config',new Illuminate\Config\Repository([
    'app'=>['debug'=>false,'url'=>'https://crm-dev.imaginecomunica.com.br'],
    'session'=>['driver'=>'redis','lifetime'=>10,'path'=>'/','domain'=>null,'secure'=>true],
    'database'=>['default'=>'pgsql','connections'=>$settings],
    'identity'=>['experimental'=>true,'abuse_store'=>'redis','private_staging_profile'=>'private-homologation-synthetic-v1'],
    'view'=>['paths'=>[$base.'/resources/views'],'compiled'=>$socket],
]));
putenv('CRM_PRIVATE_JOURNEY=synthetic-v1');
putenv('CRM_PRIVATE_JOURNEYS_677');
$session=new Store('isolated',new ArraySessionHandler(10));
$session->start();
$app->instance('session',$session);
$app->instance('session.store',$session);
$app->instance('request',Illuminate\Http\Request::create('/painel?section=automation'));
$app->register(Illuminate\Filesystem\FilesystemServiceProvider::class);
$app->register(Illuminate\View\ViewServiceProvider::class);
$guard=new SessionGuard('crm_identity',new EloquentUserProvider(new Illuminate\Hashing\BcryptHasher,GlobalIdentity::class),$session);
$proof = new class implements SessionAuthority {
    public string $subject;
    public function assertCurrent(string $identityId): void { ensure($identityId===$this->subject); }
    public function withinCurrent(string $identityId, Closure $operation, bool $recent=false): mixed {
        $this->assertCurrent($identityId);
        return $operation();
    }
};
$login = function (int $index) use ($guard,$owners,$proof) {
    $proof->subject=$owners[$index];
    $guard->setUser((new GlobalIdentity)->forceFill(['id'=>$owners[$index]]));
};
$w = new Workspace(new GuardPrincipalSource($guard,$proof),$connections['pgsql'],$connections['crm_iam']);
$panel = fn()=>$w->overview()['journeyPanel'];
$lead = fn(string $name,bool $csv=false)=>$w->createLeads([['title'=>'LEAD_TESTE_'.$name]],$csv);
$render = function (string $name, ?array $draft=null) use ($w,$app) {
    $app->instance('request',Illuminate\Http\Request::create('/painel?section=automation'));
    $data=$w->overview();
    if ($draft) $data['journeyPanel']['draft']=$draft;
    $html=view('crm-private-journey',['data'=>$data,'screen'=>'workspace','language'=>'pt',
        'errors'=>new Illuminate\Support\ViewErrorBag])->render();
    ensure(str_contains($html,'Imagine Jornadas Inteligentes') && str_contains($html,'/preferencias'));
    if ($output=getenv('CRM_TEST_OUTPUT')) file_put_contents("$output/$name.html",$html);
};
$login(0);
ensure($panel()===null);
$legacy=$w->overview();
ensure(!str_contains(view('crm-private-journey',['data'=>$legacy,'screen'=>'workspace','language'=>'pt',
    'errors'=>new Illuminate\Support\ViewErrorBag])->render(),'id="jornadas"'));
echo "OK painel #676 preservado quando não há concessão\n";
denied(fn()=>$w->simulateJourney('lead',15),403);
putenv('CRM_PRIVATE_JOURNEYS_677='.json_encode($grants));
$lead('ANTIGO');
$preview=$w->simulateJourney('lead',15);
ensure($panel()['used']===0 && $panel()['slots']===0 && !$panel()['history']);
$render('preview',$preview);
$expired=$preview;
$expired['expires']=$now-1;
denied(fn()=>$w->confirmJourney($expired),403);
$login(1);
denied(fn()=>$w->confirmJourney($preview),409);
denied(fn()=>$w->simulateJourney('return',1),403);
ensure(!$w->overview()['leads']);
$login(0);
$app->instance(Workspace::class,$w);
$app->register(Illuminate\Translation\TranslationServiceProvider::class);
$app->register(Illuminate\Validation\ValidationServiceProvider::class);
$app->setLocale('pt');
(new Illuminate\Foundation\Providers\FoundationServiceProvider($app))->registerRequestValidation();
Illuminate\Support\Facades\Facade::setFacadeApplication($app);
$app->make('router')->group([], $base.'/routes/private-homologation.php');
$post = function(array $params, bool $invalid=false) use ($session,$app) {
    $request = Illuminate\Http\Request::create('https://crm-dev.imaginecomunica.com.br/preferencias','POST',$params+['part'=>'journeys','_token'=>$session->token()]);
    $request->setLaravelSession($session);
    $app->instance("request",$request);
    $csrf = new Illuminate\Foundation\Http\Middleware\VerifyCsrfToken($app,new Illuminate\Encryption\Encrypter(random_bytes(32),'aes-256-cbc'));
    $response = $csrf->handle($request,fn($req)=>(new App\Homologation\PrivateHeaders)->handle($req,fn($input)=>$app->make('router')->dispatch($input)));

    if ($invalid) {
        ensure($session->get('errors')->has('consent'));
        $session->forget('errors');
        return;
    }
    ensure($response->getStatusCode()===303 && str_ends_with($response->headers->get('Location'),'/painel?section=automation#jornadas'));
};
try { $post(['operation'=>'simulate','model'=>'lead','delay'=>15,'_token'=>'invalid']); throw new RuntimeException('CSRF'); }
catch (Illuminate\Session\TokenMismatchException) {}
$post(['operation'=>'simulate','model'=>'lead','delay'=>'15']);
$stored=$session->get('crm.private.journey');
ensure($stored && $stored['key']==='lead' && !$panel()['active']);
$approval=['operation'=>'confirm','nonce'=>$stored['nonce'],'consent'=>'yes'];
$post(['operation'=>'confirm','nonce'=>$stored['nonce']],true);
ensure(!$panel()['active']);
$post($approval);
$post($approval);
ensure($panel()['state']['revision']===1 && count($panel()['history'])===1);
ensure(!$session->has('crm.private.journey') && $panel()['active']['lead']['delay']===15);
$request = Illuminate\Http\Request::create('https://crm-dev.imaginecomunica.com.br/painel','GET');
$request->setLaravelSession($session);
$app->instance('request',$request);
view()->share('errors',new Illuminate\Support\ViewErrorBag);
$view = $app->make('router')->dispatch($request);
ensure($view->getStatusCode()===200 && str_contains($view->getContent(),'id="jornadas"'));
ensure(!$session->has('crm.private.journey_return'));
echo "OK retorno do Portal sem query, confirmação repetida sem efeito\n";
echo "OK POST /preferencias · journeys, proteção CSRF, simulação e confirmação explícita com sessão de teste\n";
denied(fn()=>$w->confirmJourney($preview),409);
$lead('NOVO'); $lead('ATENDIDO'); $lead('CSV',true); $lead('MOVIDO');
$ids=array_flip($panel()['labels']);
ensure(count($panel()['waiting'])===3 && $w->checkJourney(1)===0);
$login(1);
$w->confirmJourney($w->simulateJourney('lead',15));
denied(fn()=>$w->checkJourney(1,$ids['LEAD_TESTE_NOVO']),404);
$login(0);
$w->checkJourney(1,$ids['LEAD_TESTE_ATENDIDO']);
$w->updateLead($ids['LEAD_TESTE_MOVIDO'],1,['stage'=>'lost']);
ensure(count($panel()['waiting'])===1);
$seed->exec("UPDATE crm_private_leads SET created_at=created_at-901 WHERE organization_id='$orgs[0]'");
ensure($w->checkJourney(1)===1 && $w->checkJourney(1)===0 && $panel()['notices']===[$ids['LEAD_TESTE_NOVO']]);
echo "OK PostgreSQL RLS, duas empresas, sem efeito na simulação, prévia expirada, novo lead → prazo → aviso único, contato, estágio e CSV\n";
$w->pauseJourney('lead',1);
$lead('PAUSA');
denied(fn()=>$w->checkJourney(1),409);
$w->confirmJourney($w->simulateJourney('lead',30));
$w->confirmJourney($w->simulateJourney('lead',0,true));
ensure($panel()['active']['lead']['delay']===15 && !$panel()['waiting']);
$w->preferences('pt',['followup_qualified']);
denied(fn()=>$w->simulateJourney('return',2),409);
$w->preferences('pt',[]);
$w->confirmJourney($w->simulateJourney('return',2));
denied(fn()=>$w->preferences('pt',['followup_qualified']),409);
denied(fn()=>$w->simulateJourney('proposal',1),409);
$w->updateLead($ids['LEAD_TESTE_NOVO'],1,['stage'=>'qualified']);
denied(fn()=>$w->updateLead($ids['LEAD_TESTE_NOVO'],1,['stage'=>'qualified']),409);
ensure(count($w->overview()['tasks'])===1 && $w->overview()['tasks'][0]->due_on===gmdate('Y-m-d',time()+172800));
$w->pauseJourney('return',5);
$w->confirmJourney($w->simulateJourney('proposal',3));
$w->updateLead($ids['LEAD_TESTE_NOVO'],2,['stage'=>'proposal']);
ensure(count($w->overview()['tasks'])===2 && $panel()['used']===3);
$lead('LIMITE');
$seed->exec("UPDATE crm_private_leads SET created_at=created_at-901 WHERE title='LEAD_TESTE_LIMITE'");
ensure($w->checkJourney(7)===0 && $panel()['used']===3 && !$panel()['waiting']);
ensure($panel()['blocked']===1 && $panel()['tasks']===2 && $panel()['enrolled']===4);
$render('result');
echo "OK pausa, restauração, regras legadas, vagas, tarefas por estágio, versão obsoleta, cota sem bloquear leads, renderização Blade\n";
$grants[$orgs[0]]['revision']++;
putenv('CRM_PRIVATE_JOURNEYS_677='.json_encode($grants));
ensure(!$panel()['active'] && $panel()['used']===3);
$seed->exec("UPDATE crm_private_accounts SET team_role='member' WHERE identity_id='$owners[0]'");
denied(fn()=>$w->simulateJourney('lead',30),403);
ensure(!$panel());
$seed->exec("UPDATE crm_memberships SET status='revoked' WHERE global_identity_id='$owners[0]'");
try { $panel(); throw new RuntimeException('revoked'); }
catch (App\Core\Tenancy\MembershipDenied) {}
$login(1);
$seed->exec("UPDATE crm_private_trials SET started_at=$now-1300000,expires_at=$now-1300000+1209600 WHERE organization_id='$orgs[1]'");
ensure(!$panel());
denied(fn()=>$w->simulateJourney('lead',15),403);
denied(fn()=>$lead('EXPIRADO'),403);
echo "OK conta vencida em leitura\n";
echo "OK revalidação de concessão, papel e vínculo revogado\n";
