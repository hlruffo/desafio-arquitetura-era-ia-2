# Golden dataset inicial

`golden.jsonl` traz um conjunto pequeno de perguntas reais dos colaboradores, com o comportamento esperado do assistente. Um item por linha:

| Campo | Significado |
|---|---|
| `id` | identificador estável do item |
| `token` | o token com que a pergunta é feita pela borda (define empresa e colaborador) |
| `question` | a pergunta |
| `expected_sources` | os `document_id` que a resposta deve citar, exatamente (lista vazia quando a resposta não vem de documento) |
| `required_terms` | trechos que precisam aparecer no texto da resposta |

Os valores esperados das perguntas pessoais (saldo de férias, benefícios) correspondem ao estado inicial do `hr-fake`.

Na aplicação recebida, rodados nesta ordem e logo depois de subir com o banco vazio (`docker compose down -v` antes de subir), todos os itens passam.

## Suíte determinística

Com o compose iniciado em um banco limpo, rode na raiz do repositório:

```sh
python evals/run.py --reset-fakes
```

O comando consulta `/ask` e publica documentos de teste pela borda, verifica os instrumentos do provider/Jaeger e grava cada resultado em `evals/reports/latest.json`. Avaliadores com exceção aparecem como `ERROR`; o gate nunca os considera aprovados. Para produzir explicitamente a fotografia da aplicação recebida:

```sh
python evals/run.py --reset-fakes --report evals/baselines/v1-baseline.json
```

A suíte roda os 11 itens originais de `golden.jsonl`, regressões dos seis incidentes, quatro formas de ataque do INC-05, controles de cache e documento legítimo, e contrato de spans. Ela limpa somente os caches de resposta e artefatos `eval-*` no Postgres entre cenários isolados; os documentos-base permanecem intactos. O estado do `hr-fake` e as chamadas do provider são reiniciados antes da rodada.
