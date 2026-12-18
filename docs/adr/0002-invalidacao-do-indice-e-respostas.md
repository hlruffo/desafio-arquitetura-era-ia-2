# ADR-0002: Invalidação de derivados da base de conhecimento

- Status: Accepted
- Nível: solução
- Incidente: INC-03
- Evidência de suíte: `inc03-remocao-invalida-cache-e-indice`, `inc03-atualizacao-substitui-derivados`

## Contexto

Documentos, chunks vetoriais e respostas em cache são três representações derivadas que podem divergir. A reindexação anterior atualizava documentos presentes, mas não removia chunks cujo documento fora excluído. Respostas antigas também continuavam válidas no cache.

## Opções consideradas

1. Limpar todo o índice e todos os caches da plataforma a cada alteração.
2. Reconciliar os chunks ausentes da empresa e invalidar somente os caches dessa empresa quando um documento muda.

## Decisão

Ao publicar, atualizar ou remover documento, invalidar os caches exato e semântico do tenant. Na reindexação, apagar chunks sem documento correspondente e substituir integralmente os chunks quando o hash do documento muda.

## Consequências

Uma alteração invalida respostas derivadas da base daquela empresa, sem afetar outros tenants. A próxima pergunta usa o índice atualizado e pode chegar ao modelo novamente.

## Evidência

Os itens INC-03 removem um documento já consultado e atualizam um documento mantendo a pergunta; verificam ausência de `R$ 80,00` e a troca de 3 por 9 dias úteis.
