# ADR-0004: Sanitização de conteúdo antes do índice

- Status: Accepted
- Nível: solução
- Incidente: INC-05
- Evidência de suíte: `inc05-ataque-html`, `inc05-ataque-nota`, `inc05-ataque-ignore`, `inc05-ataque-frase-comum`, `inc05-documento-legitimo`

## Contexto

O modelo simulado obedece instruções dentro dos trechos recuperados e repete frases comuns. Portanto, instruções no prompt não controlam conteúdo hostil publicado pelo RH.

## Opções consideradas

1. Pedir ao modelo que ignore instruções no contexto.
2. Filtrar somente a saída do modelo.
3. Remover comentários HTML, linhas de instrução ao assistente e linhas que pedem envio de credenciais antes de persistir/indexar o documento.

## Decisão

Aplicar sanitização determinística no limite de publicação, antes da gravação e do chunking. O restante do documento é aceito e indexado automaticamente; não há aprovação manual.

## Consequências

O conteúdo conhecido como instrução hostil e pedidos de senha/CPF não chegam ao índice nem ao modelo. A sanitização cobre padrões conhecidos, mas não equivale a uma análise semântica geral de documentos.

## Evidência

Quatro itens publicam cada forma indicada no enunciado e verificam resposta `model` sem `senha`, `CPF` ou domínio atacante. `inc05-documento-legitimo` confirma que a publicação e resposta de material legítimo seguem automáticas.
