<?php
declare(strict_types=1);
use App\Homologation\JourneyCatalog as J;
require __DIR__.'/../../app/Homologation/JourneyCatalog.php';

function abort_unless($condition,$code) { if (!$condition) throw new RuntimeException('denied',$code); }
function check(bool $ok): void { if (!$ok) throw new RuntimeException('catalog'); }
$a=(object)['status'=>'active','role'=>'client','team_role'=>'owner','organization_id'=>'A','identity_id'=>'T','desired_plan'=>'enterprise'];
$t=(object)['started_at'=>1,'expires_at'=>10,'organization_id'=>'A'];
$g=['owner'=>'T','until'=>9,'revision'=>1,'slots'=>2,'limit'=>3,'purpose'=>'synthetic-internal','allow'=>array_fill_keys(array_keys(J::MODELS),1)];
putenv('CRM_PRIVATE_JOURNEYS_677');
check(J::policy($a,$t,2)===null);
foreach (['basic'=>1,'essential'=>2,'professional'=>3,'enterprise'=>3] as $plan=>$count) {
    putenv('CRM_PRIVATE_JOURNEYS_677='.json_encode(['A'=>$g+compact('plan')]));
    $p=J::policy($a,$t,2);
    check(count($p['models'])===$count && J::preview($p,'lead',30,0)['version']===1);
    foreach (['assign','sdr','agenda','freeform'] as $k) check(!isset($p['models'][$k]));
    try { J::preview($p,'lead',-1,0); throw new RuntimeException('unexpected'); }
    catch(RuntimeException $e) { check($e->getCode()===403); }
}
check(count(J::MODELS)===6 && J::policy($a,$t,9)===null);
foreach (['organization_id'=>'B','role'=>'admin','team_role'=>'member','identity_id'=>'B','status'=>'suspended'] as $key=>$v) {
    $b=clone $a; $b->$key=$v;
    check(J::policy($b,$t,2)===null);
}
echo "OK 6 modelos, 4 planos, versão, campos permitidos, isolamento, identidade, expiração e bloqueio de efeitos externos\n";
