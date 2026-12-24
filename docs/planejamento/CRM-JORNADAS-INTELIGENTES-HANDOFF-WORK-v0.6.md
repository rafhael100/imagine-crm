# Imagine CRM — Handoff para o Work · Jornadas Inteligentes e página Comercial

**Versão:** v0.6 · **Data:** 24/12/2026 · **Repositório:** `rafhael100/imagine-crm`  
**Destino de implementação futuro:** https://comercial-dev.imaginecomunica.com.br/servicos/imagine-crm/  
**Referência visual:** `Imagine_CRM_Jornadas_Inteligentes_Comercial_v05.html`, prévia HTML da conversa de revisão.  
**Tarefa existente:** https://github.com/rafhael100/imagine-crm/issues/677

## 0. Natureza desta passagem e estado das decisões

O titular manifestou concordância com **a nova apresentação comercial e o conceito Imagine Jornadas Inteligentes**, inclusive: catálogo por objetivos, exemplos de resultado, cenários setoriais, explicações sob demanda e retirada dos números técnicos de execuções da lista de diferenciais principais dos cartões de planos.

**Esse aceite de abordagem e layout não significa aprovação definitiva de novos preços, quotas, disponibilidade por pacote, migrações, ativação de automações reais, contratação de fornecedores ou publicação em produção.** Os valores e capacidades abaixo são a proposta exibida na vitrine, em revisão de contratos/entitlements. Nenhuma alteração operacional foi efetuada ao publicar este documento.

Não substituir a página Comercial Dev por HTML standalone: a prévia é guia visual e comportamental, não artefato de deploy.

## 1. Objetivo executivo

Transformar o Imagine CRM de uma vitrine de "regras/execuções" em uma solução de **acompanhamento inteligente de vendas**. O cliente deve compreender, em menos de um minuto, quais problemas pode resolver: não esquecer um lead, agendar retorno, distribuir oportunidades, acompanhar proposta, organizar agenda e, mediante contratação própria, acionar um SDR de IA.

**Nome comercial:** Imagine Jornadas Inteligentes.  
**Mensagem-base:** "O próximo passo da sua venda, sem depender de alguém lembrar."  
**Frase de apoio:** "Escolha o que deseja melhorar, configure com o Faísca, teste e acompanhe cada etapa."  
**Termos técnicos** — regras, gatilhos, acionamentos, execuções, quotas e filas — ficam em ajuda, documentação, comparativos e contrato. Não ocultar capacidades ou cobranças.

## 2. Fontes de verdade a conferir antes da implementação

- [CRM — Jornadas Inteligentes, especificação comercial v0.5](CRM-JORNADAS-INTELIGENTES-BIBLIOTECA-COMERCIAL-WORK-v0.5.md).
- [CRM-REV-05 — automações e fluxos](CRM-REV-05-chatbot-fluxos-gatilhos-automacoes.md).
- [CRM-AUT-CAT01 — catálogo de gatilhos, condições e ações](CRM-AUT-CAT01-catalogo-gatilhos-condicoes-acoes-por-modulo-v0.1.md).
- [CRM-AUT-MAT01 — elegibilidade por planos](CRM-AUT-MAT01-matriz-elegibilidade-automacoes-por-plano-v0.1.md).
- [CRM-REV-02 — planos e assinatura](CRM-REV-02-planos-trial-assinaturas-cobrancas-basico.md).
- [CRM-REV-03 — leads, contatos, origem e portabilidade](CRM-REV-03-leads-contatos-campos-historicos-portabilidade.md).
- [IN-124 — Sites e formulário de leads](IN-124-integracao-inteligente-formularios-leads.md).
- [CRM-REV-06 — vendas, oportunidades, propostas e metas](CRM-REV-06-vendas-funis-propostas-catalogo.md).
- [CRM-REV-07 — agenda, profissionais e unidade](CRM-REV-07-agenda-profissionais-unidades-agendamentos.md).
- [Imagine Agentes de IA — catálogo e integração](https://github.com/rafhael100/imagine-ai-agents/blob/main/docs/comercial/Imagine-Agentes-IA-Templates-Profissionais-e-Ativacao-Work-v0.1.md).

O repositório possui documentação histórica e decisões com status documental. O Work precisa verificar **código implantado na VPS Dev, componentes atuais, fluxos e testes** antes de concluir que algo já está pronto ou não existe.

## 3. Layout e experiência Comercial Dev

**Preservar layout aprovado**: identidade Imagine (laranja #F9941D, claro/neutro e textos escuros), hero, dashboard ilustrativo, recursos, origem dos leads, integrações, destaque para Agentes de IA, cartões de planos, comparação completa, adicionais, simulador e FAQ.

Incorporar na página real (sem quebrar navegação/hashes/links e com responsividade):
1. Destaque de **Jornadas Inteligentes** logo na proposta de valor e nos recursos.
2. Uma apresentação objetiva: o que a empresa fazia antes, o que a jornada faz e o benefício esperado. Exemplos claramente ilustrativos, sem promessa de conversão.
3. **Catálogo por objetivo**, com seis cenários iniciais elegíveis quando homologados:
   - Nenhum lead esquecido — alerta interno para lead sem primeiro atendimento efetivo;
   - Retorno no momento certo — lembrete/tarefa elegível;
   - Cada lead com seu responsável — distribuição condicionada à política e ao plano;
   - Proposta em acompanhamento — prazos e alertas de proposta;
   - Agenda sem esquecimentos — avisos e próximos passos;
   - SDR conectado à oportunidade — aciona agente especializado **contratado separadamente** e ferramentas autorizadas.
4. Filtros por objetivo: Todas; Captar e encaminhar; Relacionamento; Negociação; Com Agentes de IA.
5. Quatro cartões setoriais ilustrativos: imobiliárias, comércio, serviços e negócios com agenda; todo modelo setorial depende de capacidade realmente homologada.
6. **Faísca** como assistente guiado na experiência futura: Escolher objetivo → Personalizar → Testar → Ativar → Acompanhar. Na página Comercial isso é demonstração; não executar ações reais.
7. Preservar **tabela detalhada de 51 recursos** e os botões `!` para explicar o que está incluído, contratado separadamente ou ainda não homologado; manter boa navegação no celular e acessibilidade (teclado, foco, leitura de tela).
8. Preservar simulador de proposta e adicionais. O simulador não pode criar cobranças reais.

## 4. Como vender benefícios nos cartões sem esconder capacidade

| Plano proposto | Mensalidade/mês | Usuários incluídos | Jornada em destaque | Referência de jornadas comerciais ativas |
|---|---:|---:|---|---:|
| Básico | R$ 69 | 1 | Não esquecer interessados — modelos de aviso interno | 3 modelos prontos, sujeitos à homologação |
| Essencial | R$ 149 | 3 | Acompanhamento de retornos e tarefas | 5 |
| Profissional | R$ 299 | 8 | Negociações, condições e acompanhamento | 20 |
| Empresarial | R$ 599 | 20 | Padronização e governança de equipes | 50 |

Os limites técnicos candidatos de **1.000/5.000/20.000/60.000 acionamentos lógicos por ciclo**, respectivamente, devem continuar **claramente visíveis antes de contratar** em comparativo, ajuda `!`, simulador e contrato. Nunca dizer que são "quantidade de leads atendidos" nem "vendas concluídas". A contagem deve ser definida/auditada no backend, evitando cobrar tentativas técnicas repetidas ou processos obrigatórios do sistema.

**Jornada ativa = configuração comercial publicada e ativa elegível.** Rascunhos não consomem slot. Avisos obrigatórios de agenda/segurança/operacional não consomem slots comerciais.

**Adicionais em estudo:** mais 10 jornadas ativas por R$ 49/mês; mais 10.000 acionamentos por R$ 49 no ciclo, não recorrentes automaticamente por padrão. Contratação por aceite; não elevar plano/cota ou criar cobrança sozinho. Acesso à API, conectores externos, canal WhatsApp e agentes de IA não surgem só por ter cota de jornada.

Preservar a separação leads/contatos (sem teto comercial rígido) versus anexos (1/5/20/50 GB) versus usuários ativos (1/3/8/20). Não transformar volume de leads em cobrança por execução de jornada.

## 5. Jornada real no painel CRM

Construir a partir do **motor de automações próprio do CRM**, aproveitando mecanismos já existentes:
1. Catálogo oficial com nome comercial, ID, versão, descrição, evento de negócio, ações permitidas, requisitos, contrato/canal dependente e status de homologação.
2. Só apresentar à empresa os modelos elegíveis pelo plano, produto, papel, finalidade e integrações.
3. Configuração assistida pelo Faísca em campos aprovados (prazo, equipe, responsável, etapa, regra e canal elegível).
4. Simulação sintética que mostre qual evento dispararia, condição e **ação efetivamente autorizada**, com custo externo quando aplicável; sem gravar dados ou enviar mensagens reais.
5. Publicação controlada e reversível, versão fixa, pausa, histórico e rollback. Mudança de template não ativa novos poderes silenciosamente.
6. Acompanhamento: jornadas ativas, eventos válidos, avisos emitidos, tarefas confirmadas, falhas, ações negadas, pendências e consumo técnico.

**Básico:** modelos internos permitidos, sem editor arbitrário e sem presumir tarefas comerciais avançadas. **Planos superiores:** editor e ações conforme matriz técnica homologada, não deduzir disponibilidade apenas da copy.

## 6. Integrações e agentes de IA — fronteiras

O CRM centraliza fatos de leads e oportunidades. Imagine Sites pode encaminhar formulários com origem/UTM/campanha quando efetivamente coletados; sem informação suficiente, usar "Origem não identificada". Nunca atribuir campanha inventada.

O CRM poderá conectar módulos homologados de Imagine WhatsApp e Imagine Agentes de IA, mas contrato, mensagens, tarifas Meta, credenciais de provedor e licenças de agente **são próprios**. Conexão nativa Imagine sem taxa duplicada. A IA não se faz passar por ação confirmada do CRM; CRM valida e registra resultados.

API pública CRM e conectores externos devem respeitar direitos por plano e contratos próprios. A disponibilidade de integração no catálogo não significa implementação real.

**Motor CRM continua dono das jornadas comerciais.** Não criar motor paralelo via n8n ou delegar diretamente comandos livres ao modelo. Outros produtos podem reaproveitar o **padrão de UX por resultado**, preservando motores, dados e alçadas próprios.

## 7. Segurança e testes

Revalidar autenticação/tenant/plano/permissões no backend em cada etapa e antes de cada efeito externo; escopos mínimos, consentimento, LGPD, proteção de credenciais, confirmação oficial do módulo responsável e auditoria.

Critérios mínimos de homologação:
- Catálogo de seis casos, filtros e exemplos sempre coerentes, sem ação real na prévia comercial.
- Explicações de limites por usuário/jornada/acionamento legíveis, com todos os estados do plano.
- Faísca orienta o fluxo, sem elevar direitos.
- Multiempresa: nenhum dado da empresa A vaza à empresa B.
- Novo lead do Site só dispara jornada após confirmação oficial no CRM (não apenas HTTP 202).
- Evento duplicado/retentativa não duplica tarefa nem consumo comercial.
- Cota de acionamentos e vagas esgotada suspende somente novas automações comerciais pertinentes; recebimento de leads e operações obrigatórias continuam.
- Cancelamento, downgrade e revogação preservam histórico e impedem novas execuções não autorizadas.
- Mensagens externas exigem canal contratado, finalidade permitida, consentimento e verificação da condição de atendimento.
- Testar teclado, modal `!`, filtros, simulador, viewport mobile/tablet/desktop, links e contexto de login.
- Evidências reais de execução; métricas de eficiência e horas poupadas podem ser ilustrativas, nunca apresentadas como ganho comprovado.

## 8. Ordem de execução recomendada

**Fase 0:** inventariar a versão efetiva no Dev, componentes, schemas, direitos, planos, cópias de segurança, histórico e bloqueios.

**Fase 1:** aplicar copy e visual da v0.5 na rota já aprovada do Imagine Comercial, em ambiente de desenvolvimento e sob autorização adequada; não substituir por protótipo standalone. Validar navegação, acessibilidade e simulador.

**Fase 2:** construir/adequar catálogo profissional de jornadas e assistência Faísca; cadastrar templates seguros, versionados e elegíveis; validar estados e permissões.

**Fase 3:** implementar teste sintético, publicação controlada e observabilidade. Homologar primeiro uma jornada interna segura (lead confirmado → aviso interno), sem WhatsApp/IA pagos.

**Fase 4:** ampliar gradualmente para retorno, proposta, distribuição e agenda conforme contratos de cada módulo. Depois integrar SDR de IA contratado e canais autorizados.

**Fase 5:** levar padrão de apresentação de resultados às vitrines dos demais produtos Imagine, após autorização e revisão individual.

## 9. Limites de autorização e entrega

Este documento é **passagem para execução futura**, não autorização irrestrita para acessar contas reais, produzir custos, usar credenciais não fornecidas, reiniciar a VPS completa, realizar migrações destrutivas, enviar mensagens reais, publicar em produção, aumentar limites ou aplicar preços propostos ao faturamento.

O Work pode inspecionar e aproveitar o que está disponível no ambiente Dev autorizado e preparar código e testes locais/isolados dentro dos acessos existentes. Deve obter autorização específica para mudanças sensíveis não cobertas.

**Entregar a cada fase:** resumo do escopo concluído, commit/PR, ambiente e URL de verificação, testes reproduzíveis e resultados, evidências em desktop/mobile, pendências técnicas, políticas de segurança, rollback e próximos passos. Distinguir **previsto**, **implementado**, **testado** e **publicado**.

**Estado desta passagem:** direção da UX aprovada em conversa; valores/limites comerciais ainda propostos; implementação/homologação/produção ainda não confirmadas nesta atualização.
