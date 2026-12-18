# ADR-0001: Escopo e elegibilidade do cache de respostas

- Status: Accepted
- Nível: solução
- Incidentes: INC-01, INC-02
- Evidência de suíte: `inc01-isolamento-tenant`, `cache-politica-mesmo-tenant`, `inc02-isolamento-e-atualizacao-pessoal`

## Contexto

As respostas dependem da empresa e as respostas pessoais dependem ainda do colaborador e do estado mutável do `hr-fake`. A chave anterior continha somente a pergunta normalizada. Desligar os caches eliminaria o vazamento, mas também removeria a economia observada para perguntas de política.

## Opções consideradas

1. Desligar os dois caches.
2. Acrescentar tenant e colaborador a toda chave, inclusive respostas pessoais.
3. Isolar os caches por tenant e não ler nem gravar respostas de perguntas pessoais.

## Decisão

Manter cache exato e semântico. A chave exata inclui tenant e pergunta normalizada; a consulta semântica filtra por tenant. Perguntas identificadas como pessoais consultam o RH em tempo real e ignoram os dois caches.

## Consequências

Políticas continuam reaproveitáveis por colaboradores da mesma empresa. Respostas de uma empresa não atravessam para outra. Dados pessoais não ficam armazenados em cache de resposta, então refletem cada colaborador e cada atualização do RH.

## Evidência

`inc01-isolamento-tenant` verifica a separação entre Estrela e Boreal; `cache-politica-mesmo-tenant` verifica o hit entre Ana e Carlos sem nova chamada `answer`; `inc02-isolamento-e-atualizacao-pessoal` verifica os saldos 18, 7 e a alteração para 16 dias.
