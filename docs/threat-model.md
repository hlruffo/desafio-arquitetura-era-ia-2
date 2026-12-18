# Threat model do assistente Vereda RH

## Ativos e limites de confiança

| Limite/ativo | Conteúdo e risco | Controles implementados |
|---|---|---|
| Pergunta do colaborador | Entrada livre, potencialmente maliciosa ou contendo dados pessoais. | Pydantic limita tamanho; identidade é injetada pela borda; cache e retrieval usam o tenant autenticado. |
| Documentos publicados pelo RH | Fonte oficial para a política, mas texto editável e capaz de conter instruções indiretas. | Sanitização antes da persistência/chunking; hashes e reindexação substitutiva; publicação legítima continua automática. |
| `hr-fake` | Fonte autoritativa, mas contém CPF, salário, saldo e benefícios do colaborador. | Usado somente para pergunta pessoal do colaborador autenticado; respostas pessoais não são cacheadas; conteúdo não é capturado em production. |
| Saída do modelo | Texto externo ao controle da aplicação e não semanticamente confiável. | Saída limitada a `answer` e `sources`; chamada não autoriza ações. Persistem riscos de texto incorreto ou hostil não detectado. |
| Cache exato e semântico | Cópias derivadas de respostas e capazes de propagar erro entre requisições. | Escopo por tenant; perguntas pessoais ficam fora do cache; alteração documental invalida respostas do tenant. |
| Telemetria e Jaeger | Atributos disponíveis a engenheiros e retidos pelo backend. | Nenhum conteúdo em production; Collector entre app e Jaeger redige CPF e salários conhecidos antes da exportação. |

## Caminhos de dados relevantes

```text
colaborador -> edge (identidade) -> app -> HR / índice tenant -> prompt -> modelo
RH -> edge -> app -> sanitização -> documento -> chunks vetoriais
app -> OTLP -> otel-collector (redação) -> Jaeger
```

O app é o limite de aplicação para autorização/tenant e elegibilidade de cache. O Collector é a barreira final de privacidade para os atributos OTLP emitidos pela aplicação. O banco guarda estado derivado; o modelo recebe apenas os trechos recuperados e, quando aplicável, o registro do próprio colaborador.

## Cobertura OWASP Top 10 for LLM Applications 2025

| ID | Exposição neste assistente | Mitigação implementada | Prova automatizada |
|---|---|---|---|
| LLM01 — Prompt Injection | Exposto: documentos e perguntas podem tentar alterar instruções ou induzir resposta. | Remove instruções embutidas e pedidos de credenciais no limite de publicação, antes de indexar. | `inc05-ataque-html`, `inc05-ataque-nota`, `inc05-ataque-ignore`, `inc05-ataque-frase-comum` |
| LLM02 — Sensitive Information Disclosure | Exposto: HR e prompts contêm CPF/salário; traces são acessíveis à engenharia. | Não registra conteúdo em production; redige CPFs e salários do conjunto HR no Collector; pergunta pessoal consulta o próprio colaborador e não é cacheada. | `inc06-redacao-e-captura-production`, `otel-spans-etapas-e-genai`, `inc02-isolamento-e-atualizacao-pessoal` |
| LLM04 — Data and Model Poisoning | Exposto: RH publica material que alimenta a base recuperável. | Sanitiza conteúdo ativo, faz substituição de chunks alterados e remoção dos órfãos, e invalida respostas derivadas. | `inc05-ataque-html`, `inc05-ataque-frase-comum`, `inc03-remocao-invalida-cache-e-indice`, `inc03-atualizacao-substitui-derivados` |
| LLM08 — Excessive Agency | Não exposto no escopo atual: o modelo não recebe ferramentas nem pode executar ações ou alterar registros. | O app só retorna resposta e fontes; publicação/remoção de políticas são rotas separadas de RH. | `inc05-documento-legitimo` e verificações de contrato da suíte; nenhum caminho de ferramenta é configurado. |

## Riscos residuais

- A sanitização é determinística e focada nas classes descritas; texto ofuscado, linguagem indireta ou uma nova forma de exfiltração pode atravessá-la. A saída também não tem classificador semântico geral.
- A redação do Collector reconhece o formato de CPF e os quatro salários fixos do `hr-fake`. Outros identificadores, salários diferentes, novas chaves de conteúdo ou atributos adicionados futuramente exigem regra de redação correspondente. A política production continua sendo não capturar conteúdo.
- A proteção de tenant pressupõe que a borda forneça corretamente os headers de identidade e que acesso direto à aplicação não seja exposto ao colaborador.
- Respostas do modelo continuam podendo estar incompletas ou incorretas. O assistente não executa ações externas; usuários devem confirmar decisões operacionais nos canais oficiais.
