# ADR-0005: Telemetria por Collector e redação de dados pessoais

- Status: Accepted
- Nível: solução
- Incidente: INC-06
- Evidência de suíte: `inc06-redacao-e-captura-production`, `otel-spans-etapas-e-genai`

## Contexto

O span anterior guardava pergunta, prompt completo com CPF/salário e resposta, e exportava direto ao Jaeger. O suporte precisa inspecionar mensagens em desenvolvimento; o ambiente de produção precisa evitar captura de conteúdo.

## Opções consideradas

1. Remover toda a telemetria de conteúdo em todos os ambientes.
2. Controlar a captura pela configuração de ambiente e colocar uma barreira de redação no Collector antes do Jaeger.

## Decisão

Em `production`, a aplicação não registra pergunta, mensagens ou resposta. Em `development`, registra as mensagens do modelo e pergunta/resposta. Todo OTLP passa pelo `otel-collector`, que substitui CPF no formato adotado e salários conhecidos do `hr-fake` antes de exportar ao Jaeger.

## Consequências

Suporte pode inspecionar mensagens de desenvolvimento sem replicar essa captura em produção. O Collector é a última barreira para os campos instrumentados; futuras novas chaves que levem conteúdo pessoal precisam ser adicionadas à transformação.

## Evidência

O item `inc06-redacao-e-captura-production` busca CPF, salários, pergunta e data no Jaeger. `otel-spans-etapas-e-genai` confere cache, retrieval, modelo e atributos semânticos GenAI.
