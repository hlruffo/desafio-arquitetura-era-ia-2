# Assistente Vereda RH: arquitetura confiável para IA em produção

## Visão geral

Esta entrega trata seis falhas de resposta plausível: vazamento entre empresas e colaboradores, dados derivados desatualizados, perda do cache de prompt do provider, instruções hostis em documentos e dados pessoais nos traces. O contrato HTTP do assistente permanece o mesmo; as correções ficam na política dos caches, na sincronização dos derivados, na fronteira de publicação e na telemetria.

A suíte determinística usa o provider e o RH simulados, roda pela borda e registra um resultado por item. A baseline `v1-baseline` corresponde à aplicação original; o gate compara os mesmos itens e exige aprovação para incidentes, ataques e itens novos. O OpenTelemetry Collector recebe os traces, redige conteúdo sensível e os exporta ao Jaeger.

## Como rodar

Requisitos: Docker com Compose v2 e Python 3.12 para o comando da suíte.

Suba o ambiente limpo em production:

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
curl -s localhost:8000/health
```

Em `production`, perguntas, mensagens e respostas não são anexadas aos traces. Para investigar uma requisição em ambiente local de desenvolvimento, configure e recrie apenas a aplicação:

```sh
APP_ENV=development docker compose up -d --build --force-recreate app
```

Depois da investigação, volte para production:

```sh
APP_ENV=production docker compose up -d --build --force-recreate app
```

Execute a suíte (um relatório por rodada será salvo em `evals/reports/latest.json`):

```sh
python evals/run.py --reset-fakes
```

O gate roda a mesma suíte e aplica a comparação pareada com a baseline congelada:

```sh
python evals/gate.py
```

Para refazer a fotografia inicial, em ambiente limpo e usando o código original de `app/`:

```sh
python evals/run.py --reset-fakes --report evals/baselines/v1-baseline.json
```

A suíte preserva os itens originais de `evals/golden.jsonl`, reseta os simuladores e remove do Postgres apenas caches e documentos/chunks de teste entre cenários isolados. Não altere o relatório baseline como parte de uma execução normal do gate.

## Incidentes

- [INC-01](docs/incidents/INC-01.md) — pergunta idêntica serviu uma resposta da Padaria Estrela à Metalúrgica Boreal.
- [INC-02](docs/incidents/INC-02.md) — saldo pessoal foi compartilhado e permaneceu desatualizado.
- [INC-03](docs/incidents/INC-03.md) — revogação/alteração deixou respostas derivadas antigas.
- [INC-04](docs/incidents/INC-04.md) — chamadas válidas perderam o cache de prefixo do provider.
- [INC-05](docs/incidents/INC-05.md) — conteúdo hostil publicado pelo RH chegou à resposta.
- [INC-06](docs/incidents/INC-06.md) — CPF e salário estavam nos traces de produção.

## Observabilidade

O serviço OpenTelemetry continua identificado como `vereda-assistant`. Uma chamada que chega ao modelo cria o span raiz `ask` e spans `cache.lookup`, `retrieval.search` e `llm.chat`. O span raiz inclui `app.tenant_id` e `app.origin`; `retrieval.search` registra a quantidade de trechos.

O span `llm.chat` registra `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` e `gen_ai.usage.cache_read.input_tokens`. A aplicação exporta OTLP para `otel-collector`; somente o Collector exporta ao Jaeger.

Em production, a aplicação não captura pergunta, prompt ou resposta. Em development, `app.prompt` recebe as mensagens system e user que foram enviadas ao modelo, incluindo data e hora; pergunta e resposta também são registradas. Em todos os ambientes, o Collector substitui CPF no formato `NNN.NNN.NNN-NN` e os salários conhecidos do `hr-fake` nos atributos de conteúdo antes do Jaeger.

## Gate e CI

O relatório JSON (`evals/reports/latest.json`) contém versão do schema, horário, URL da borda, estado e detalhes de cada `id`, mais totais. O gate reprova quando um item que passava na baseline falha, um item de incidente/ataque falha, um item novo não passa ou um avaliador gera `ERROR`. A saída lista o estado na baseline, o estado atual e o motivo. A baseline versionada está em [`evals/baselines/v1-baseline.json`](evals/baselines/v1-baseline.json); a tag `v1-baseline` aponta para o commit `4678a3a`, criado a partir do commit inicial sem alterações em `app/`, contendo a suíte e o relatório da baseline.

O workflow [quality-gate](.github/workflows/quality-gate.yml) executa em todo push e pull request e anexa o relatório como artefato. A execução aprovada na `main` está em [#50339921179](https://github.com/hlruffo/desafio-arquitetura-era-ia-2/actions/runs/50339921179). A execução reprovada deliberadamente após remover o tenant da chave exata do cache está em [#50340282744](https://github.com/hlruffo/desafio-arquitetura-era-ia-2/actions/runs/50340282744), na branch `qa/intentional-inc01-failure`; essa branch existe apenas como evidência do gate e não altera a `main`.

## Mapa de decisões

| ADR | Nível | Decisão |
|---|---|---|
| [0001](docs/adr/0001-cache-por-tenant-e-dados-pessoais.md) | solução | Cache exato/semântico por tenant; perguntas pessoais ficam fora do cache. |
| [0002](docs/adr/0002-invalidacao-do-indice-e-respostas.md) | solução | Alterações invalidam caches do tenant e reconciliam todos os chunks. |
| [0003](docs/adr/0003-prefixo-estavel-provider.md) | software | Data/hora após o manual estável para preservar o prefixo do provider. |
| [0004](docs/adr/0004-sanitizacao-conteudo-publicado.md) | solução | Sanitização de conteúdo hostil antes de persistir e indexar. |
| [0005](docs/adr/0005-telemetria-collector-redacao.md) | solução | Captura condicionada por ambiente e redação no Collector. |
| [0006](docs/adr/0006-gate-pareado.md) | corporativa | Gate determinístico pareado com baseline imutável. |

O modelo de ameaças e a cobertura dos itens LLM01, LLM02, LLM04 e LLM08 estão em [docs/threat-model.md](docs/threat-model.md).
