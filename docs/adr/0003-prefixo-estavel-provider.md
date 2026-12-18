# ADR-0003: Prefixo estável para prompt caching do provider

- Status: Accepted
- Nível: software
- Incidente: INC-04
- Evidência de suíte: `inc04-prefixo-cache-provider`

## Contexto

Desde 12/08, cada chamada recebe data e hora atuais. Esse valor foi colocado no início do system prompt, mudando o primeiro caractere entre chamadas e quebrando o cache de prefixo do provider.

## Opções consideradas

1. Remover data e hora.
2. Manter o conteúdo dinâmico antes do manual.
3. Manter o manual longo e estável no início, adicionando data e hora ao final do system prompt.

## Decisão

Preservar a data/hora em toda chamada, após o texto estático do manual. O prefixo estável excede 1.024 tokens e precede a informação dinâmica.

## Consequências

As respostas continuam recebendo a data/hora atual e chamadas próximas podem reaproveitar o prefixo de entrada em cache no provider.

## Evidência

`inc04-prefixo-cache-provider` faz duas perguntas distintas que chegam ao modelo e verifica `cached_tokens >= 1024` na segunda chamada do endpoint `/admin/calls`.
