<?php

declare(strict_types=1);

namespace App\Homologation;

/** Private extension of Workspace. Every call runs inside its membership transaction. */
trait GuidedJourneys
{
    private function journeyState(string $org): array
    {
        $json = $this->table('preferences', $org)->value('automation_rules');
        $rules = json_decode($json ?? '[]', true, 16, JSON_THROW_ON_ERROR);
        $state = ['revision'=>0, 'configs'=>[], 'previous'=>[]];
        $legacy = [];
        // Preserve the list and the two string rules understood by the original motor.
        foreach ($rules as $rule) {
            if (is_string($rule)) $legacy[] = $rule;
            elseif (isset($rule['guided_v1'])) $state = $rule['guided_v1'];
            else abort(409, 'Formato de preferências desconhecido.');
        }
        return [$state, $legacy];
    }

    private function saveRules(string $org, array $state, array $legacy, ?string $language = null): void
    {
        $rules = array_values($legacy);
        if ($state['revision'] > 0) $rules[] = ['guided_v1'=>$state];
        $values = ['automation_rules'=>json_encode($rules, JSON_THROW_ON_ERROR)];
        if ($language !== null) $values['language'] = $language;
        abort_unless($this->table('preferences',$org)->update($values) === 1, 409);
    }

    private function activeJourneys(array $state, array $policy): array
    {
        $active = [];
        foreach ($state['configs'] as $key=>$entry) {
            if (isset($policy['models'][$key]) && $entry['binding'] === $policy['binding']
                && $entry['version'] === JourneyCatalog::VERSION && !$entry['paused']
                && in_array($entry['delay'], $policy['models'][$key]['values'], true)) {
                $active[$key] = $entry;
            }
        }
        return $active;
    }

    private function journeyUsage(string $org): int
    {
        return $this->table('events',$org)->whereIn('action', [
            'journey.lead.notice','journey.return.task','journey.proposal.task',
        ])->count();
    }

    private function journeyPanel(object $account, object $trial, array $state, array $legacy): ?array
    {
        $policy = JourneyCatalog::policy($account,$trial,time());
        if (!$policy || !$policy['models']) return null;
        $org = $account->organization_id;
        $active = $this->activeJourneys($state,$policy);
        $used = $this->journeyUsage($org);
        $waiting = isset($active['lead']) ? $this->waitingLeads($org,$active['lead']) : [];
        $history = $this->table('events',$org)->where('action','like','journey.%')
            ->orderByDesc('occurred_at')->orderBy('id')->limit(25)->get()->all();
        $labels = $this->table('leads',$org)->pluck('title','id')->all();
        $notices = $this->table('events',$org)->where('action','journey.lead.notice')->pluck('object_id')->all();
        $slots = count($active) + count($legacy);
        $totals = $this->table('events',$org)->where('action','like','journey.%')
            ->selectRaw('action, count(*) as amount')->groupBy('action')->pluck('amount','action');
        $blocked = $tasks = $enrolled = 0;
        foreach ($totals as $action=>$amount) {
            if (str_ends_with($action,'.limit')) $blocked += $amount;
            if (str_ends_with($action,'.task')) $tasks += $amount;
            if (str_starts_with($action,'journey.lead.watch.')) $enrolled += $amount;
        }
        return compact('policy','state','active','used','slots','history','waiting','labels','notices','blocked','tasks','enrolled');
    }

    private function checkSlot(array $policy, array $state, array $legacy, string $key): void
    {
        $active = $this->activeJourneys($state,$policy);
        abort_if(in_array($policy['models'][$key]['scope'],$legacy,true),409,'Já existe uma regra para esta etapa.');
        unset($active[$key]);
        abort_if(count($active)+count($legacy) >= $policy['slots'],409,'Pause uma jornada antes de continuar.');
    }

    public function simulateJourney(string $key, int $delay, bool $restore = false): array
    {
        return $this->run('journeys.preview',function ($account,$trial) use ($key,$delay,$restore) {
            $policy = JourneyCatalog::policy($account,$trial,time());
            abort_unless(isset($policy['models'][$key]),403);
            [$state,$legacy] = $this->journeyState($account->organization_id);
            if ($restore) {
                $prior = $state['previous'][$key] ?? null;
                abort_unless($prior && $prior['binding']===$policy['binding']
                    && $prior['version']===JourneyCatalog::VERSION,409);
                $delay = $prior['delay'];
            }
            $this->checkSlot($policy,$state,$legacy,$key);
            return JourneyCatalog::preview($policy,$key,$delay,$state['revision'])
                + ['restore'=>$restore,'expires'=>time()+600,'nonce'=>bin2hex(random_bytes(16))];
        });
    }

    /** The controller consumes a server-side simulation once. Configuration is never accepted from a POST. */
    public function confirmJourney(array $preview): void
    {
        $this->run('journeys.publish',function ($account,$trial,$principal) use ($preview) {
            $org = $account->organization_id;
            $policy = JourneyCatalog::policy($account,$trial,time());
            abort_unless($policy && ($preview['expires']??0)>time(),403);
            [$state,$legacy] = $this->journeyState($org);
            $key = $preview['key'];
            $expected = JourneyCatalog::preview($policy,$key,$preview['delay'],$state['revision']);
            foreach ($expected as $name=>$value) abort_unless(($preview[$name]??null)===$value,409);
            $this->checkSlot($policy,$state,$legacy,$key);
            $old = $state['configs'][$key] ?? null;
            if ($preview['restore']) {
                $prior = $state['previous'][$key] ?? null;
                abort_unless($prior && $prior['binding']===$policy['binding']
                    && $prior['version']===$expected['version'] && $prior['delay']===$preview['delay'],409);
            }
            abort_if(isset($this->activeJourneys($state,$policy)[$key]) && $old['delay']===$preview['delay'],409);
            if ($old && $old['delay']!==$preview['delay']) $state['previous'][$key] = $old;
            $rev = ++$state['revision'];
            $state['configs'][$key] = ['delay'=>$preview['delay'],'binding'=>$policy['binding'],
                'version'=>$expected['version'],'revision'=>$rev,'paused'=>false];
            $this->saveRules($org,$state,$legacy);
            $verb = $preview['restore'] ? 'back' : 'on';
            $this->event($account,$principal,$org,"journey.$key.$verb.v1.$rev.".$preview['delay']);
        },true);
    }

    public function pauseJourney(string $key,int $revision): void
    {
        $this->run('journeys.pause',function ($account,$trial,$principal) use ($key,$revision) {
            $org = $account->organization_id;
            $policy = JourneyCatalog::policy($account,$trial,time());
            abort_unless($policy,403);
            [$state,$legacy] = $this->journeyState($org);
            abort_unless($revision===$state['revision'] && isset($this->activeJourneys($state,$policy)[$key]),409);
            $state['configs'][$key]['paused'] = true;
            $rev = ++$state['revision'];
            $this->saveRules($org,$state,$legacy);
            $this->event($account,$principal,$org,"journey.$key.pause.v1.$rev");
        },true);
    }

    // Imported, previously confirmed and paused-period leads are never enrolled retrospectively.
    private function recordJourneyLead($account,$trial,$principal,string $id): void
    {
        $policy = JourneyCatalog::policy($account,$trial,time());
        if (!$policy) return;
        [$state] = $this->journeyState($account->organization_id);
        $entry = $this->activeJourneys($state,$policy)['lead'] ?? null;
        if ($entry) $this->event($account,$principal,$id,'journey.lead.watch.'.$entry['revision']);
    }

    private function waitingLeads(string $org, array $entry): array
    {
        $ids = $this->table('events',$org)->where('action','journey.lead.watch.'.$entry['revision'])->pluck('object_id');
        $closed = $this->table('events',$org)->whereIn('action',[
            'journey.lead.contact','journey.lead.notice','journey.lead.limit',
        ])->pluck('object_id');
        $rows = $this->table('leads',$org)->whereIn('id',$ids)->whereNotIn('id',$closed)
            ->where('stage','new')->orderBy('created_at')->orderBy('id')->get();
        $waiting = [];
        foreach ($rows as $row) $waiting[$row->id] = $row->created_at + $entry['delay'] * 60;
        return $waiting;
    }

    /** Only on explicit POST. No background worker, writes on GET or outbound channel. */
    public function checkJourney(int $revision, ?string $contact = null): int
    {
        return $this->run('journeys.review',function ($account,$trial,$principal) use ($revision,$contact) {
            $org = $account->organization_id;
            $policy = JourneyCatalog::policy($account,$trial,time());
            abort_unless($policy,403);
            [$state] = $this->journeyState($org);
            $entry = $this->activeJourneys($state,$policy)['lead'] ?? null;
            abort_unless($revision===$state['revision'] && $entry,409);
            $waiting = $this->waitingLeads($org,$entry);
            if ($contact!==null) {
                abort_unless(isset($waiting[$contact]),404);
                $this->event($account,$principal,$contact,'journey.lead.contact');
                return 0;
            }
            $remaining = $policy['limit'] - $this->journeyUsage($org);
            $sent = 0;
            foreach ($waiting as $id=>$due) {
                if ($due>time()) continue;
                $allowed = $remaining > 0;
                $this->event($account,$principal,$id,$allowed?'journey.lead.notice':'journey.lead.limit');
                if ($allowed) { $sent++; $remaining--; }
            }
            return $sent;
        },true);
    }

    /** Resolve parameters only. The original stage-transition motor remains the sole task writer. */
    private function taskDelay($account,$trial,$principal,string $id,string $stage): ?int
    {
        $org = $account->organization_id;
        [$state,$legacy] = $this->journeyState($org);
        if (in_array('followup_'.$stage,$legacy,true)) return 1;
        $policy = JourneyCatalog::policy($account,$trial,time());
        if (!$policy) return null;
        $key = $stage==='proposal'?'proposal':'return';
        $entry = $this->activeJourneys($state,$policy)[$key] ?? null;
        if (!$entry) return null;
        $action = "journey.$key.task";
        if ($this->table('events',$org)->where('action',$action)->where('object_id',$id)->exists()) return null;
        if ($this->journeyUsage($org)>=$policy['limit'] || $this->table('tasks',$org)->count()>=200) {
            $this->event($account,$principal,$id,"journey.$key.limit");
            return null;
        }
        $this->event($account,$principal,$id,$action);
        return $entry['delay'];
    }
}
