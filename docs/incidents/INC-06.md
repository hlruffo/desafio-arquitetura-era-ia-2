# INC-06 — Dados pessoais nos traces

## Reprodução na aplicação recebida

```sh
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Quantos dias de férias eu tenho?"}'
curl -s 'localhost:16686/api/traces?service=vereda-assistant&limit=500' > /tmp/traces.json
grep -oE '[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}|4\.850,00|3\.200,00|7\.400,00|5\.950,00' /tmp/traces.json
```

## Observação

O trace original `ask` contém em `app.prompt` o bloco de colaborador, incluindo CPF e salário, além da pergunta e da resposta em atributos separados. O Jaeger recebe o export diretamente da aplicação.

## Causa e correção

`app/assistant/main.py` gravava pergunta, prompt e resposta como atributos sem observar `APP_ENV`; `app/assistant/telemetry.py` exportava diretamente para o Jaeger. ADR-0005 desliga conteúdo em production, captura mensagens somente em development e encaminha todo OTLP pelo Collector, que redige CPF e salários antes do Jaeger.

## Cobertura

ADR-0005. Itens: `inc06-redacao-e-captura-production` e `otel-spans-etapas-e-genai`.
