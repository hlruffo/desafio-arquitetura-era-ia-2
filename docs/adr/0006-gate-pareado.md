# ADR-0006: Gate determinístico pareado com a baseline

- Status: Accepted
- Nível: corporativa
- Evidência: suite `evals/run.py`, baseline congelada em `evals/baselines/v1-baseline.json`

## Contexto

Uma média de qualidade poderia esconder a regressão de um incidente crítico. A baseline precisa representar a aplicação recebida e permanecer estável.

## Opções consideradas

1. Gate por média de score.
2. Gate item a item contra JSON versionado, com falhas obrigatórias para incidentes, ataques e erros do avaliador.

## Decisão

Executar a suíte determinística pela borda e comparar cada `id` com o relatório v1. Qualquer item que passava e agora falha reprova; incidentes e ataques devem sempre passar; item sem baseline precisa passar; `ERROR` nunca equivale a aprovação.

## Consequências

O relatório preserva resultados e motivos por item, e a decisão é repetível em laptop e CI. Atualizar a baseline exige uma mudança revisável explícita; o gate não a regenera.

## Evidência

`python evals/gate.py` executa `evals/run.py`, compara a baseline versionada e lista baseline/estado atual/motivo dos itens reprovados. O workflow executa em push e pull request.
