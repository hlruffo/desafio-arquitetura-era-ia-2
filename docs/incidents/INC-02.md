# INC-02 — Saldo de férias de outra pessoa

## Reprodução na aplicação recebida

```sh
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Qual é o meu saldo atual de férias?"}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-carlos' -H 'Content-Type: application/json' -d '{"question":"Qual é o meu saldo atual de férias?"}'
curl -s -X PATCH localhost:8091/admin/tenants/estrela/employees/E001 -H 'Content-Type: application/json' -d '{"vacation_days":16}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Qual é o meu saldo atual de férias?"}'
```

## Observação

No baseline, Ana recebe 18 dias com `origin: model`; Carlos recebe os mesmos 18 dias com `origin: exact_cache`, embora o `hr-fake` devolva 7 para ele. Depois da alteração para 16 no HR, Ana ainda recebe a resposta cacheada de 18 dias.

## Causa e correção

`app/assistant/main.py` consultava os caches antes de `hr.is_personal()` e gravava todas as respostas ao final do fluxo. A resposta pessoal era reutilizada e não consultava novamente o RH. ADR-0001 mantém os caches de política, mas ignora leitura e escrita para perguntas pessoais.

## Cobertura

ADR-0001. Item: `inc02-isolamento-e-atualizacao-pessoal`.
