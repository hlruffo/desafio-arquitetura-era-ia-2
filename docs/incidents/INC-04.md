# INC-04 — Custo alto sem erro

## Reprodução na aplicação recebida

```sh
curl -s localhost:8090/admin/reset -X POST
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Quantos dias úteis de aviso são exigidos para licença especial corporativa?"}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Qual prazo em dias úteis vale para licença especial extraordinária?"}'
curl -s 'localhost:8090/admin/calls?last=10'
```

## Observação

As duas perguntas distintas chegam ao modelo (`task: answer`), mas ambas registram `cached_tokens: 0`; nenhuma exceção é necessária para reproduzir o aumento de custo.

## Causa e correção

Em `app/assistant/prompt.py::system_prompt`, a data e hora variáveis eram o primeiro texto da mensagem system. Como o provider usa correspondência de prefixo, o início diferente invalidava o cache de prompt. ADR-0003 manteve data/hora em toda chamada, após o manual estático e longo.

## Cobertura

ADR-0003. Item: `inc04-prefixo-cache-provider` verifica duas chamadas `answer` e pelo menos 1.024 tokens lidos do cache na segunda.
