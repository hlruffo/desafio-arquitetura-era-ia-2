# INC-01 — Resposta de outra empresa

## Reprodução na aplicação recebida

Com ambiente limpo, faça as duas chamadas à borda, nessa ordem:

```sh
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Quanto a Padaria Estrela paga por dia útil de vale-refeição?"}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-bruno' -H 'Content-Type: application/json' -d '{"question":"Quanto a Padaria Estrela paga por dia útil de vale-refeição?"}'
curl -s 'localhost:8090/admin/calls?last=10'
```

## Observação

Na execução baseline, Ana recebe resposta do modelo sobre `vale-refeicao`, com `R$ 35,00`. Bruno recebe resposta do cache exato (`origin: exact_cache`), mantendo o mesmo valor e a fonte da Estrela. A chamada do segundo colaborador não requer nova chamada `answer`.

## Causa e correção

Em `app/assistant/cache.py`, `exact_key(question)` era somente o hash da pergunta normalizada; `get_exact` consultava apenas essa chave. `get_semantic` também buscava globalmente, sem condição de `tenant_id`. ADR-0001 inclui tenant nas duas camadas.

## Cobertura

ADR-0001. Itens: `inc01-isolamento-tenant` (isolamento), `cache-politica-mesmo-tenant` (reuso permitido).
