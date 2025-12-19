## Amazon Ads → BigQuery Data Pipeline

Resumo do projeto e próximo passos para desenvolvimento.

**Objetivo**: Extrair dados da Amazon Ads API e carregar no BigQuery usando Google Cloud (GCS, Cloud Run, Composer, Secret Manager).

**Linguagem**: Python

**Serviços GCP**:
- BigQuery
- Cloud Storage (GCS)
- Cloud Run
- Secret Manager
- Composer (opcional para orquestração)

**Estrutura de diretórios**:
```
project-root/
├── src/
│   ├── extractor.py          # script principal de extração (stub)
│   └── requirements.txt      # dependências
├── Dockerfile                # containerização
├── cloudbuild.yaml           # CI/CD (Cloud Build)
├── metadata.json             # documentação inicial de metadados
├── DEVELOPMENT_PLAN.md       # este arquivo
└── .gitignore
```

**Fluxo de trabalho (alto nível)**:
1. Autenticar na Amazon Ads API (OAuth2) usando as apps registradas.
2. Extrair janelas de dados: dois processos cobrindo 60 dias (últimos 30 dias e os 30 dias anteriores).
3. Salvar JSON bruto em GCS.
4. Carregar/parquetizar e gravar em BigQuery (jobs batch via load job).
5. Containerizar e implantar no Cloud Run; agendar/executar via Composer/Cloud Scheduler conforme necessário.

**Arquivo `src/extractor.py`**
- Contém scaffold com placeholders para: token OAuth, chamadas à API da Amazon, upload para GCS e job de carga no BigQuery.

**Como desenvolver localmente (rápido)**
1. Criar e ativar venv: `py -3 -m venv venv` e `.\venv\Scripts\Activate` (PowerShell)
2. Instalar dependências: `pip install -r src\requirements.txt`
3. Configurar variáveis de ambiente (ex.: `GCS_BUCKET`, `BQ_DATASET`, `BQ_TABLE`, `AMAZON_CLIENT_ID`, etc.)
4. Rodar `python src\extractor.py` para testar fluxo stub.

**Próximas tarefas (priorizadas)**
1. Implementar OAuth2 com refresh token (usar Secret Manager para credenciais).
2. Implementar chamadas reais à Amazon Ads (endpoints de relatórios/metrics).
3. Garantir schema e strategy de metadados (metadata.json) — definir tabelas, chaves, relacionamentos.
4. Adicionar testes unitários e linting.
5. Criar `Dockerfile` e `cloudbuild.yaml` para CI/CD.

**Notas de segurança**
- Nunca coloque `client_secret` ou `refresh_token` em código. Use `gcloud` Secret Manager em produção.

---

Arquivo gerado automaticamente pelo assistente — mantenha no repositório para referência.
