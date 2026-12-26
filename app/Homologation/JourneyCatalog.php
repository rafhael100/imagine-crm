<?php

declare(strict_types=1);

namespace App\Homologation;

/**
 * Private, synthetic CRM only. A trial, a desired_plan or a simulated payment
 * never issues a grant. A fixture must identify the organization AND operator.
 */
final class JourneyCatalog
{
    public const VERSION = 1;
    private const PLANS = ['basic' => 1, 'essential' => 2, 'professional' => 3, 'enterprise' => 4];
    public const MODELS = [
        'lead' => ['Nenhum lead esquecido', 'lead.created', 'Avisar no CRM se ainda faltar atendimento confirmado.', 1, 'internal_notice', [15, 30, 60, 1440]],
        'return' => ['Retorno no momento certo', 'lead.qualified', 'Criar uma tarefa depois da qualificação.', 2, 'followup_qualified', [1, 2, 3, 7]],
        'assign' => ['Cada lead com seu responsável', 'lead.accepted', 'Exige política de distribuição e equipe homologada.', 3, null, []],
        'proposal' => ['Proposta em acompanhamento', 'lead.proposal', 'Criar tarefa ao mover o lead para Proposta. Não comprova envio nem aceite.', 3, 'followup_proposal', [1, 2, 3, 7]],
        'agenda' => ['Agenda sem esquecimentos', 'appointment.confirmed', 'Depende da agenda homologada e de autorização do canal.', 2, null, []],
        'sdr' => ['SDR de IA conectado à oportunidade', 'opportunity.created', 'Requer agente contratado, ferramentas autorizadas e confirmação do CRM.', 3, null, []],
    ];

    public static function policy(object $account, object $trial, int $now): ?array
    {
        if ($account->status !== 'active' || $account->role !== 'client' || $account->team_role !== 'owner'
            || $trial->organization_id !== $account->organization_id || $now >= (int)$trial->expires_at
            || $now < (int)$trial->started_at) {
            return null;
        }
        $all = json_decode((string)getenv('CRM_PRIVATE_JOURNEYS_677'), true, 8);
        $p = $all[$account->organization_id] ?? null;
        if (!is_array($p) || ($p['owner'] ?? null) !== $account->identity_id
            || ($p['purpose'] ?? null) !== 'synthetic-internal'
            || !is_string($p['plan'] ?? null) || !isset(self::PLANS[$p['plan']])
            || !is_int($p['revision'] ?? null) || $p['revision'] < 1
            || !is_int($p['until'] ?? null) || $p['until'] <= $now
            || !is_int($p['slots'] ?? null) || $p['slots'] < 1 || $p['slots'] > 2
            || !is_int($p['limit'] ?? null) || $p['limit'] < 1 || $p['limit'] > 100
            || !is_array($p['allow'] ?? null)) {
            return null;
        }
        $models = [];
        foreach (self::MODELS as $key => [$title, $event, $action, $tier, $scope, $values]) {
            if ($scope === null || self::PLANS[$p['plan']] < $tier || ($p['allow'][$key] ?? null) !== self::VERSION) {
                continue;
            }
            $unit = $key === 'lead' ? 'min' : 'dia(s)';
            $models[$key] = compact('title','event','action','scope','unit','values') + ['version'=>self::VERSION];
        }
        return ['models'=>$models, 'slots'=>$p['slots'], 'limit'=>$p['limit'], 'plan'=>$p['plan'],
            'binding'=>hash('sha256', json_encode([$account->organization_id, $p, $trial->started_at, self::MODELS], JSON_THROW_ON_ERROR))];
    }

    public static function preview(array $policy, string $key, int $delay, int $revision): array
    {
        $model = $policy['models'][$key] ?? null;
        abort_unless($model && in_array($delay, $model['values'], true), 403);
        return compact('key','delay','revision') + [
            'version'=>self::VERSION, 'binding'=>$policy['binding'], 'scope'=>$model['scope'],
            'example'=>match ($key) {
                'lead' => "Um lead novo fica $delay min sem registro de contato. Ao conferir os prazos, você verá um aviso aqui. Se o estágio mudar ou o contato for registrado antes, o aviso não será emitido.",
                'return' => "Ao qualificar um lead, o CRM cria uma única tarefa com vencimento em $delay dia(s).",
                'proposal' => "Ao mover um lead para Proposta, o CRM cria uma tarefa com vencimento em $delay dia(s). Nenhuma proposta é enviada.",
            },
            'summary'=>$model['title'].' · v'.self::VERSION.' · '.$delay.' '.$model['unit'].' · '.$model['action'],
        ];
    }
}
