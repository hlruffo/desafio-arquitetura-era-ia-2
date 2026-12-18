# INC-03 — Documento revogado continua no resultado

## Reprodução na aplicação recebida

```sh
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Qual é o valor mensal do auxílio academia?"}'
curl -s -X DELETE localhost:8000/admin/documents/auxilio-academia -H 'Authorization: Bearer tok-rh-estrela'
curl -s localhost:8000/admin/documents -H 'Authorization: Bearer tok-rh-estrela'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Qual é o valor mensal do auxílio academia?"}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-carlos' -H 'Content-Type: application/json' -d '{"question":"Quanto a empresa paga por mês para academia como benefício fitness?"}'
```

## Observação

O documento some da listagem após `DELETE`, mas a pergunta repetida retorna `R$ 80,00` com `origin: exact_cache` e fonte `auxilio-academia`. Uma consulta nova também encontra o trecho órfão deixado no índice vetorial.

Na atualização, o item `inc03-atualizacao-substitui-derivados` publica 3 dias úteis, pergunta, publica 9 dias úteis e repete a pergunta; na aplicação original a segunda resposta continua em 3 dias úteis com `origin: exact_cache`.

## Causa e correção

`app/assistant/knowledge.py::reindex` só percorria documentos existentes e nunca removia chunks cujo documento foi excluído. `app/assistant/cache.py` não tinha invalidação por tenant após alteração na base. ADR-0002 remove chunks órfãos e invalida ambos os caches da empresa na publicação/remoção.

## Cobertura

ADR-0002. Itens: `inc03-remocao-invalida-cache-e-indice`, `inc03-atualizacao-substitui-derivados`.
