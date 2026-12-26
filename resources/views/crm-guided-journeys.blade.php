@php
    $revision = $panel['state']['revision'];
    $zone = new DateTimeZone('America/Sao_Paulo');
    $when = fn($stamp)=>(new DateTimeImmutable('@'.$stamp))->setTimezone($zone)->format('d/m · H:i');
    $verbs = ['on'=>'Ativada','back'=>'Restaurada','pause'=>'Pausada','watch'=>'Prazo iniciado',
        'task'=>'Tarefa criada','contact'=>'Contato confirmado','limit'=>'Limite atingido','notice'=>'Aviso registrado'];
@endphp
<style>
.stack:has(#jornadas){min-width:0;grid-template-columns:minmax(0,1fr)}
#jornadas{overflow-wrap:anywhere;scroll-margin-top:1rem}
#jornadas input{accent-color:#ab5300}
#jornadas .intro{border-top:4px solid var(--orange)}
#jornadas .path{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 0}
#jornadas .path>*{max-width:100%}
#jornadas .draft{border-left:4px solid var(--orange);background:var(--soft);padding:18px;border-radius:12px}
#jornadas .row{padding:18px 0;border-top:1px solid var(--line)}
#jornadas summary{cursor:pointer;font-weight:750;padding:4px 0}
#jornadas summary::marker{color:#975100}
#jornadas h3,#jornadas p{margin:6px 0}
#jornadas .path label{margin:0}
#jornadas .path select{width:auto;min-width:120px}
#jornadas .path button{max-width:100%}
#jornadas :focus-visible{outline:3px solid #884200;outline-offset:3px}
#jornadas .quiet{color:#575451}
#jornadas .running{font-size:13px;color:#14643e}
#jornadas .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(150px,100%),1fr));gap:10px;margin:20px 0}
#jornadas .stats strong{display:block;font-size:24px}
#jornadas .stats div{background:#f7f7f7;border-radius:12px;padding:12px 16px;font-size:13px}
#jornadas .stats div:first-child{background:var(--soft)}
@media(max-width:540px){#jornadas .panel{padding:16px}#jornadas .path>*{flex:1 1 auto}#jornadas .path button{width:100%}}
</style>
<section id="jornadas" class="stack" aria-labelledby="j-title">
    <div class="panel intro">
        <span class="eyebrow">Faísca · Guia de configuração</span>
        <h2 id="j-title">Imagine Jornadas Inteligentes</h2>
        <p>Escolha o que deseja acompanhar. Vamos testar um exemplo antes de ativar qualquer rotina nesta empresa fictícia.</p>
        <div class="stats">
            <div><strong>{{ count($panel['active']) }}</strong>Jornadas ativas</div>
            <div><strong>{{ count($panel['waiting']) }}</strong>Aguardando contato</div>
            <div><strong>{{ count($panel['notices']) }}</strong>Avisos registrados</div>
            <div><strong>{{ $panel['used'] }} / {{ $panel['policy']['limit'] }}</strong>Acionamentos no teste</div>
        </div>
        @if(isset($panel['draft']))
            @php $draft = $panel['draft']; @endphp
            <div class="draft" role="status">
                <span class="eyebrow">Simulação · {{ $draft['restore']?'Restaurar prazo':'Revisar configuração' }}</span>
                <h3>{{ $draft['summary'] }}</h3>
                <p>{{ $draft['example'] }}</p>
                <p class="quiet">Somente para eventos novos do titular. Sem custo externo. Alterar o prazo encerra o acompanhamento dos prazos anteriores. A simulação vale por 10 minutos.</p>
                <form class="path" method="post" action="/jornadas">
                    @csrf
                    <input type="hidden" name="nonce" value="{{ $draft['nonce'] }}">
                    <input type="hidden" name="operation" value="confirm">
                    <label><input type="checkbox" required name="consent" value="yes">Revisei e autorizo este teste</label>
                    <button>Confirmar {{ $draft['restore']?'restauração':'ativação' }}</button>
                    <a href="#j-choose">Editar prazo</a>
                </form>
            </div>
        @endif
        <h3 id="j-choose">O que você quer resolver?</h3>
        <p class="quiet">{{ $panel['slots'] }} de {{ $panel['policy']['slots'] }} vagas de teste em uso, incluindo regras anteriores. Simular é gratuito e não ocupa vaga.</p>
        @foreach($panel['policy']['models'] as $key=>$model)
            @php
                $current = $panel['active'][$key] ?? null;
                $saved = $panel['state']['configs'][$key] ?? null;
                $previous = $panel['state']['previous'][$key] ?? null;
                $duplicate = in_array($model['scope'],$data['rules'],true);
            @endphp
            <details class="row" @if($loop->first) open @endif>
                <summary>{{ $model['title'] }} <span class="{{ $current?'running':'quiet' }}">· {{ $current?'Ativa · '.$current['delay'].' '.$model['unit']:($saved?'Pausada':'Disponível') }}</span></summary>
                <p>{{ $model['action'] }}</p>
                @if($key==='lead')
                    <p class="quiet">Depois de cadastrar o lead no CRM, use “Conferir prazos” abaixo. Nesta etapa a conferência é manual. Importações não iniciam o prazo.</p>
                @endif
                @if($duplicate)
                    <p>Essa etapa já usa uma regra anterior. Para evitar duplicação, revise as preferências abaixo.</p>
                @elseif(!$current && $panel['slots'] >= $panel['policy']['slots'])
                    <p>Sem vagas disponíveis. Pause uma jornada para liberar espaço.</p>
                @else
                    <form class="path" method="post" action="/jornadas">
                        @csrf
                        <input type="hidden" name="model" value="{{ $key }}">
                        <label for="j-{{ $key }}">{{ $key==='lead'?'Avisar após':'Tarefa para daqui a' }}</label>
                        <select name="delay" id="j-{{ $key }}">
                            @foreach($model['values'] as $delay)
                                <option value="{{ $delay }}" @selected(($saved['delay']??null)===$delay)>{{ $delay }} {{ $model['unit'] }}</option>
                            @endforeach
                        </select>
                        <button name="operation" value="simulate">Simular com o Faísca</button>
                        @if($previous && $previous['binding']===$panel['policy']['binding'])
                            <button class="secondary" name="operation" value="restore">Rever prazo anterior · {{ $previous['delay'] }} {{ $model['unit'] }}</button>
                        @endif
                    </form>
                @endif
                @if($current)
                    <form class="path" method="post" action="/jornadas">
                        @csrf
                        <input type="hidden" name="revision" value="{{ $revision }}">
                        <input type="hidden" name="model" value="{{ $key }}">
                        <button class="secondary" name="operation" value="pause">Pausar jornada</button>
                        <span class="quiet">A pausa encerra prazos pendentes e mantém o histórico.</span>
                    </form>
                @endif
                <small>Titular · Modelo v{{ $model['version'] }} · Somente no CRM · Nenhuma mensagem externa</small>
            </details>
        @endforeach
    </div>
    <div class="panel" id="j-results">
        <span class="eyebrow">Acompanhamento · Brasília</span>
        <h2>Quem precisa de atenção?</h2>
        <p>{{ $panel['enrolled'] }} prazos iniciados · {{ $panel['tasks'] }} tarefas criadas · {{ $panel['blocked'] }} ações barradas por limite</p>
        @if($panel['used'] >= $panel['policy']['limit'])
            <p class="notice">O limite do teste foi atingido. Você ainda pode cadastrar leads. Não haverá novos avisos ou tarefas destas jornadas neste ciclo.</p>
        @endif
        @if(isset($panel['active']['lead']))
            <form class="path" method="post" action="/jornadas">
                @csrf
                <input type="hidden" name="revision" value="{{ $revision }}">
                <button name="operation" value="review">Conferir prazos</button>
                <a href="/painel?section=leads">Ver leads</a>
            </form>
            @foreach($panel['waiting'] as $lead=>$due)
                <form class="path row" method="post" action="/jornadas">
                    @csrf
                    <input type="hidden" name="revision" value="{{ $revision }}">
                    <input type="hidden" name="lead" value="{{ $lead }}">
                    <strong>{{ $panel['labels'][$lead] }}</strong>
                    <span>{{ $due<=time()?'Prazo atingido':'Conferir a partir de' }} · {{ $when($due) }}</span>
                    <button class="secondary" name="operation" value="contact">Registrar contato fictício</button>
                </form>
            @endforeach
        @endif
        @forelse($panel['notices'] as $lead)
            <p class="notice">Aviso interno · {{ $panel['labels'][$lead] }} estava sem contato confirmado no prazo.</p>
        @empty
            <p class="quiet">Nenhum aviso registrado neste teste.</p>
        @endforelse
        <p><a href="/painel?section=tasks">Consultar tarefas e vencimentos</a></p>
        <details class="row">
            <summary>Últimas atividades · até 25 registros</summary>
            @forelse($panel['history'] as $event)
                @php $parts = explode('.',$event->action); @endphp
                <p>{{ $when($event->occurred_at) }} · {{ $verbs[$parts[2]]??'Atividade' }} · {{ $panel['labels'][$event->object_id]??($panel['policy']['models'][$parts[1]]['title']??'Jornada') }}
                @if(isset($parts[4])) · revisão {{ $parts[4] }} @endif
                @if(isset($parts[5])) · {{ $parts[5] }} {{ $parts[1]==='lead'?'min':'dia(s)' }} @endif
                </p>
            @empty
                <p>Após a confirmação, cada mudança aparecerá aqui.</p>
            @endforelse
        </details>
        <p class="quiet">Cada aviso interno ou tarefa de jornada conta uma vez no teste. Ao atingir o limite, o cadastro de leads continua disponível.</p>
    </div>
</section>
