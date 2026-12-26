# Jornadas Inteligentes · ensaio da #677

Base privada f12d57aa. A [vitrine](https://github.com/rafhael100/imagine-comercial/pull/842) depende do [Performance](https://github.com/rafhael100/imagine-comercial/pull/841). A vitrine não é fonte de permissões, termos ou valores de cobrança. Verificação após publicação autorizada em [Comercial Dev](https://comercial-dev.imaginecomunica.com.br/servicos/imagine-crm/) e, em etapa independente, [Automação do CRM privado](https://crm-dev.imaginecomunica.com.br/painel?section=automation#jornadas).

## Como funciona o teste

A opção fica desligada por padrão. O CRM privado exige o ambiente sintético, uma sessão válida, um vínculo ativo e o papel de titular. A concessão de laboratório CRM_PRIVATE_JOURNEYS_677 é local ao processo de testes e vem de fora do navegador. A validação inclui empresa, titular, finalidade, versão dos modelos, revisão da concessão, janela do trial, lista de modelos, plano, vagas e limite de teste. Um pedido ou o plano desejado não emite essa concessão. Revogar o acesso ou alterar o conteúdo da concessão impede novos efeitos. Não reaproveitar uma revisão de concessão revogada.

O Faísca conduz uma sequência de campos controlados, sem inferência paga. A prévia fica na sessão por dez minutos. O formulário exige CSRF, identificador da prévia e aceite. A revisão do conjunto impede reaplicar a mesma confirmação em sessões concorrentes. O cliente pode pausar ou simular novamente o prazo anterior. A restauração requer nova confirmação. Prazos antigos não são retomados. Avisos e tarefas já registrados ficam no histórico.

| Modelo v1 | Evento observado no laboratório | Efeito permitido |
|---|---|---|
| Nenhum lead esquecido | Criação oficial pelo titular no CRM privado | Aviso na conferência manual após o prazo, somente se continua Novo e sem contato registrado |
| Retorno no momento certo | Mudança para Qualificado | Tarefa no motor atual a partir de Essencial com concessão |
| Proposta em acompanhamento | Mudança para Proposta | Tarefa no motor atual a partir de Profissional com concessão. A etapa não comprova envio de proposta |
| Cada lead com seu responsável | Exige política de distribuição homologada | Bloqueado |
| Agenda sem esquecimentos | Exige agenda e canal homologados | Bloqueado |
| SDR de IA conectado à oportunidade | Exige contrato, ferramenta e confirmação | Bloqueado |

Uma configuração ocupa uma vaga. As duas regras anteriores compartilham a capacidade privada do teste. O motor recusa sobreposição da mesma etapa. O registro de aviso ou tarefa de jornada é a unidade de uso do laboratório e compartilha a transação da empresa. Não há débito financeiro. O ensaio usa o trial como ciclo e limites pequenos para testar exaustão. A apuração comercial mensal depende de contrato e homologação.

Os modelos consomem os eventos do Workspace. Nenhum HTTP 202, importação, simples edição ou acesso de leitura cadastra um novo lead em acompanhamento. O titular confere os prazos por POST. Não há worker, disparos externos, colunas novas, novos acessos de banco, modificação dos contratos ou do caminho de ingestão dos Sites.

## Reprodução em ambiente descartável

Na raiz, use PHP 8.4 com pdo_pgsql, dependências Composer do projeto, PostgreSQL 17 no PATH, OpenSSL e Python 3. Execute como usuário comum. O script sobe um banco temporário em loopback com autenticação SCRAM e porta dinâmica, verifica o diretório, carrega o esquema e os papéis existentes e remove o cluster ao sair. A prova da sessão é substituída por uma implementação de teste. Não valida login real, SSO, Redis ou MFA.

```sh
export CRM_TEST_OUTPUT="$(mktemp -d)"
bash tests/Journeys/isolated.sh
python3 tests/Journeys/layout.py
```

A segunda etapa usa Playwright e Chromium locais. CRM_TEST_OUTPUT deve ser privado. Não incluir o HTML sintético no Git pois contém campos de sessão de teste. O resultado de referência está em resultados.txt, com capturas mantidas separadamente. A suíte usa duas empresas, simula contato e adianta o relógio de criação dos leads na base descartável para verificar a condição de prazo.

## Limites e retorno

Sem implantação do CRM privado nesta etapa. Falta validar os contratos e limites definitivos, o serviço de concessões, a recepção confirmada de Sites com origem e campanha, o relógio automático, a concorrência entre processos e a integração autorizada com agenda, distribuição e IA. O aviso dentro do painel não representa mensagem enviada. Nenhum ganho de produtividade ou venda foi medido.

Para parar um teste, pause no painel ou retire a concessão do processo de laboratório. O histórico persiste. Para retornar o código, restaure a revisão anterior após pausar. O JSON mantém as regras anteriores em texto e um item estruturado que o filtro estrito anterior ignora. Preserve antes uma cópia das preferências se for usar o editor antigo, pois ele regrava a lista de regras. Não faça migração nem restaure um banco compartilhado para reverter este ensaio.
