# Imagine CRM — Jornadas Inteligentes

**Versão:** 0.5 · **Data:** 24/12/2026 (Brasil)  
**Tipo:** proposta de identidade comercial, experiência da biblioteca e instrução de implementação para o Work.  
**Prévia navegável:** `Imagine_CRM_Jornadas_Inteligentes_Comercial_v05.html`  
**Destino futuro:** `https://comercial-dev.imaginecomunica.com.br/servicos/imagine-crm/` — ainda não alterado.  
**Estado:** proposta comercial para revisão; não representa catálogo de automações homologado, alterações de faturamento, novas APIs, teste operacional real ou implantação no Dev/produção.

## 1. Decisão de apresentação sugerida

**Nome voltado ao cliente:** **Imagine Jornadas Inteligentes**.  
**Termo técnico:** automações comerciais do CRM. A palavra “automação” pode aparecer na explicação, documentação técnica e busca, mas não deve ser a mensagem principal.

**Mensagem:** “O próximo passo da sua venda, sem depender de alguém lembrar.”  
**Proposta de valor:** escolher um resultado desejado, ativar um acompanhamento comercial permitido e acompanhar os próximos passos no CRM. Evitar promessas de conversão/venda garantida.

Por que este nome: “biblioteca de automação”, “gatilho”, “execução”, “slot” e “fila” descrevem sistemas internos, mas não o problema comercial. “Jornadas Inteligentes” comunica processos guiados, acompanhamento e tempo economizado.

## 2. Jornada do cliente e catálogo

No painel do cliente, mostrar **Jornadas Inteligentes → Escolher objetivo → Personalizar com Faísca → Testar em ambiente seguro → Ativar → Acompanhar**.

A biblioteca deverá conter somente modelos **versionados, classificados e homologados** para plano, permissões e integrações da empresa, com cadastro oficial pela administração Imagine. O cliente poderá personalizar campos permitidos, mas não editar livremente autorização, ações restritas ou limites do motor.

### Modelos iniciais candidatos para a biblioteca

| Nome comercial | Situação resolvida | Atividade candidata | Requisitos e limites |
|---|---|---|---|
| **Nenhum lead esquecido** | Novo interessado sem primeiro atendimento efetivo | Acompanhar prazo e gerar aviso **interno** ao responsável | Básico só com modelo de aviso elegível; não presumir criação automática de tarefas |
| **Retorno no momento certo** | Vendedor combinou retorno e pode esquecer | Criar tarefa ou aviso autorizado e acompanhar vencimento | Depende de capacidade do módulo de tarefas e plano |
| **Cada lead com seu responsável** | Entrada de oportunidades sem dono definido | Sugerir/atribuir lead por regra aprovada | Distribuição e permissões dependem de plano e confirmação do CRM |
| **Proposta em acompanhamento** | Negociação parada sem próximo passo | Alertar sobre prazo, solicitar acompanhamento autorizado | Não enviar proposta pendente de aprovação, não conceder desconto |
| **Agenda sem esquecimentos** | Compromisso confirmado que exige organização | Avisos internos e verificação de agenda | Avisos obrigatórios não consomem slots comerciais; envios externos são outro produto |
| **SDR conectado à oportunidade** | Novo lead precisa de qualificação estruturada | Solicitar qualificação ao agente profissional contratado e registrar resultado autorizado | Exige licença Imagine Agentes de IA, conta API cliente, autorização e canal homologado |

**Catálogo por segmento, fase posterior:** imobiliárias, comércio e e-commerce, prestadores de serviços e empresas com agenda. Uma embalagem setorial deve mapear capacidades verdadeiramente homologadas, não inventar poderes diferentes apenas por mudar o nome do modelo. Exemplos comerciais ilustrativos não são modelos ativos.

### Metadados indispensáveis de cada jornada

Identidade e versão, objetivo, descrição curta, problema comercial, evento oficial, condições, ações tipadas, sistema dono do efeito, usuários/empresas autorizados, produtos externos exigidos, custos externos, contagem de uso, vagas/limites do plano, riscos, fonte de conhecimento, teste sintético, evidência de homologação, rollback, capacidade de suspensão e estado de publicação.

## 3. Como mostrar os planos sem desvalorizar a automação

**Preço em primeiro lugar, seguido de benefício**, não da quantidade de execuções:

| Plano | Mensalidade proposta | Mensagem de valor sobre Jornadas | Capacidade ativa candidata |
|---|---:|---|---:|
| Básico | R$ 69 | Comece sem esquecer novos interessados | 3 modelos de aviso interno |
| Essencial | R$ 149 | Acompanhe retornos e próximos passos da equipe | 5 jornadas |
| Profissional | R$ 299 | Organize negociações com condições e acompanhamento | 20 jornadas |
| Empresarial | R$ 599 | Padronize jornadas entre equipes e gestores | 50 jornadas |

**A capacidade técnica mensal continua sendo informada com transparência**, mas não ocupa um dos bullets principais do cartão. Criar expansão “O que significa o limite mensal das Jornadas?”, modal `!` na tabela comparativa e explicação no simulador/contrato.

| Plano | Limite técnico candidato (acionamentos lógicos por mês) |
|---|---:|
| Básico | 1.000 |
| Essencial | 5.000 |
| Profissional | 20.000 |
| Empresarial | 60.000 |

**Definições:**
- **Jornada ativa:** configuração comercial homologada e habilitada. Rascunho não ocupa vaga.
- **Acionamento mensal:** um processamento lógico de evento de negócio por uma jornada, segundo regra futura de contagem auditável, **não** significa quantidade de leads, conversas, mensagens ou vendas concluídas. Não multiplicar por retentativas técnicas/duplicatas nem faturar eventos obrigatórios.
- **Adicional proposto:** +10 jornadas ativas por R$ 49/mês e +10.000 acionamentos no ciclo por R$ 49, contratado de forma avulsa e sem renovação automática por padrão. Os valores e direitos dependem de ratificação comercial e técnica.
- Nada compra automaticamente excedentes e nada transforma franquia de automação em limite de cadastro de leads. O esgotamento só pausa novas automações comerciais opcionais pertinentes, preservando recebimento, registros e operação manual.

**Não simplificar erroneamente:** “1.000 execuções” não equivale a “1.000 leads atendidos”. Uma jornada pode processar múltiplos eventos da mesma oportunidade; o número representa capacidade de processamento por ciclo, não resultado garantido.

## 4. UX da prévia v0.5

Preservar a arquitetura e identidade da página CRM aprovada (hero, recursos, origem dos leads, Agentes de IA, planos, tabela de 51 funcionalidades e botões `!`, adicionais, simulador, integrações, FAQ).

Mudanças visuais propostas:
- Rótulo **Imagine Jornadas Inteligentes** e chamada sobre próximo passo da venda.
- **Catálogo por objetivo**: seis exemplos interativos com filtros “Todas”, “Captar e encaminhar”, “Relacionamento”, “Negociação” e “Com agentes de IA”.
- Para cada exemplo, “antes da jornada → com a jornada → benefício esperado → limitações e requisitos”.
- **Cenários por segmento** em quatro cartões ilustrativos, sem presumir homologação de bibliotecas setoriais.
- Seleção com Faísca, teste, ativação e acompanhamento, com medidas preventivas de segurança.
- Cartões de planos destacando benefícios e capacidade de jornadas simultâneas; cotas de acionamentos apenas no comparativo detalhado e no informativo expansível.
- Informações `!` explícitas sobre diferença entre jornadas e acionamentos.
- Simulador preserva valores e limites do planejamento; nenhuma cobrança real.

## 5. Implementação técnica pelo Work

1. Inspecionar implementação **real** na VPS Dev, componentes da vitrine Comercial e motor próprio CRM, inclusive biblioteca e filas já existentes; documentos históricos não provam funcionalidade ativa.
2. Não substituir a página Dev por este HTML independente. Integrar design e copy aos componentes nativos existentes, preservando navegação, SSO, contratos e performance.
3. Criar catálogo oficial e jornada de cliente guiada, com configuração validada, versão, permissão, elegibilidade, monitoramento e critérios de homologação.
4. Não instalar motor paralelo, cron duplicado, n8n voltado a automações arbitrárias do cliente nem novo executor sem necessidade. Reusar arquitetura homologada.
5. Não permitir tarefas, disparos, descontos, alterações de etapa ou gravações fora das alçadas do domínio responsável; acesso/execução sempre validados no backend. Webhook recebido não prova criação de lead.
6. Respeitar módulos e contratos separados: Imagine WhatsApp e Agentes de IA com seus próprios direitos/consumos, sem duas licenças do mesmo agente; nenhum saldo de IA incluso por inferência.
7. Implementar monitoramento real de jornadas ativas, acionamentos válidos, erros, histórico de mudanças, oportunidades acompanhadas e pendências; não divulgar taxa de ganho, ROI, horas poupadas ou aumento de conversão sem medição real.
8. Validar LGPD, separação multiempresa, consentimento, duplicação de eventos, falha de integração, retentativas, validade de template, alterações de permissões, quotas, upgrade e downgrade.
9. Solicitar aprovação específica antes de mudanças financeiras, migrações arriscadas, envios reais, uso pago de API, publicação no Dev ou produção quando a autorização existente não cobrir a operação.

## 6. Critérios de aceite

- O comprador consegue identificar três benefícios concretos de jornadas sem saber o que é “gatilho” ou “execução”.
- O cliente pode entender **antes de contratar** quantas jornadas simultâneas e quantos acionamentos técnicos o plano candidato inclui, por detalhes e ícones `!`.
- Seis modelos aparecem no catálogo ilustrativo; filtros mostram categorias corretas, alteram o cenário e não executam tarefas reais.
- Exemplos por segmento levam à jornada correspondente sem apresentar modelo setorial como já homologado.
- Simulador calcula preços de plano, adicionais recorrentes, avulsos e implantação sem cobrança real; não altera plano ao navegar.
- Sem acesso cruzado entre empresas, sem duplicar eventos confirmados e sem processamento pago fora da política.
- Testes em desktop e celular, teclado e foco, ajuda e modal, catálogos por plano, limites, cota alcançada, queda de integração, autorização revogada e rollback.

## 7. Fontes e diferenças entre documentação e produto

- [CRM-REV-05 — automações e fluxos](https://github.com/rafhael100/imagine-crm/blob/main/docs/planejamento/CRM-REV-05-chatbot-fluxos-gatilhos-automacoes.md)
- [CRM-AUT-CAT01 — gatilhos, condições e ações](https://github.com/rafhael100/imagine-crm/blob/main/docs/planejamento/CRM-AUT-CAT01-catalogo-gatilhos-condicoes-acoes-por-modulo-v0.1.md)
- [CRM-AUT-MAT01 — direitos por plano](https://github.com/rafhael100/imagine-crm/blob/main/docs/planejamento/CRM-AUT-MAT01-matriz-elegibilidade-automacoes-por-plano-v0.1.md)
- [CRM-REV-02 — planos, trial e franquias](https://github.com/rafhael100/imagine-crm/blob/main/docs/planejamento/CRM-REV-02-planos-trial-assinaturas-cobrancas-basico.md)
- [CRM v0.4 — orientação comercial anterior](Imagine_CRM_Automacoes_Comercial_Work_v04.md) — arquivo de referência da conversa, não caminho de repositório.

**Status:** documentação e prévia local; nome, preços e limites candidatos ainda precisam da decisão comercial e homologação. Nenhuma alteração foi realizada no ambiente de produção ou nos contratos existentes.