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


Arquivo gerado automaticamente pelo assistente — mantenha no repositório para referência.

## GCP Setup Checklist (passo-a-passo, sem firula)
Siga estas etapas na ordem. Execute comandos no PowerShell depois de instalar o `gcloud` SDK.

1. Criar conta Google Cloud
	- Crie uma conta Google (se ainda não tiver) e acesse https://console.cloud.google.com/

2. Ativar faturamento (Billing)
	- Em Console → Billing → Create billing account.
	- Associe o billing account ao projeto depois de criado.

3. Criar projeto GCP
	- Console: IAM & Admin → Create Project → dê um nome (ex: `amazon-ads-pipeline`).
	- Ou via CLI:
```powershell
gcloud projects create my-amazon-ads-pipeline --name="amazon-ads-pipeline"
gcloud config set project my-amazon-ads-pipeline
```

4. Ativar APIs necessárias
	- No Console: APIs & Services → Library → procure e ative: BigQuery API, Cloud Storage, Cloud Run, Secret Manager API, Cloud Build API, Cloud Composer API (se usar), IAM API.
	- Ou via CLI:
```powershell
gcloud services enable bigquery.googleapis.com storage.googleapis.com run.googleapis.com secretmanager.googleapis.com cloudbuild.googleapis.com
```

5. Instalar e autenticar `gcloud` localmente
```powershell
# Baixar e instalar Cloud SDK se necessário
# Depois:
gcloud init
# ou para autenticar sem reconfigurar projeto
gcloud auth login
gcloud config set project my-amazon-ads-pipeline
```

6. Criar Service Account para aplicações (para Cloud Run / Cloud Build)
	- Nome sugerido: `ads-pipeline-sa`.
```powershell
gcloud iam service-accounts create ads-pipeline-sa --display-name="ads pipeline SA"
```

7. Conceder papéis (roles) à Service Account
	- Roles mínimas recomendadas:
	  - `roles/bigquery.dataEditor` (carregar dados)
	  - `roles/bigquery.jobUser` (executar jobs)
	  - `roles/storage.admin` (ler/gravar GCS)
	  - `roles/secretmanager.secretAccessor` (ler segredos)
	  - `roles/run.admin` (implantar Cloud Run)
	  - `roles/iam.serviceAccountUser` (Cloud Run usar SA)
```powershell
gcloud projects add-iam-policy-binding my-amazon-ads-pipeline --member="serviceAccount:ads-pipeline-sa@my-amazon-ads-pipeline.iam.gserviceaccount.com" --role="roles/storage.admin"
# repita para cada role necessária
```

8. Criar e armazenar credenciais/segredos
	- No Secret Manager, crie segredos para: `AMAZON_CLIENT_ID`, `AMAZON_CLIENT_SECRET`, `AMAZON_REFRESH_TOKEN`.
```powershell
# exemplo: criar secret e adicionar versão
echo -n "<value>" | gcloud secrets create AMAZON_CLIENT_SECRET --data-file=- --replication-policy="automatic"
```
	- Conceda `secretAccessor` para `ads-pipeline-sa`:
```powershell
gcloud secrets add-iam-policy-binding AMAZON_CLIENT_SECRET --member="serviceAccount:ads-pipeline-sa@my-amazon-ads-pipeline.iam.gserviceaccount.com" --role="roles/secretmanager.secretAccessor"
```

9. Criar bucket GCS para raw data
```powershell
gsutil mb -p my-amazon-ads-pipeline -l us-central1 gs://my-amazon-ads-raw-data
```

10. Criar dataset no BigQuery
```powershell
bq --location=US mk --dataset my-amazon-ads-pipeline:ads_dataset
```

11. (Opcional) Criar chave JSON para uso local (somente para desenvolvimento)
	- Gere uma chave da `ads-pipeline-sa` e salve localmente **com segurança**.
```powershell
gcloud iam service-accounts keys create ~/ads-pipeline-sa-key.json --iam-account=ads-pipeline-sa@my-amazon-ads-pipeline.iam.gserviceaccount.com
# exporte para uso local (não comite):
$Env:GOOGLE_APPLICATION_CREDENTIALS = "C:\Users\<you>\ads-pipeline-sa-key.json"
```

12. Conceder permissões ao Cloud Run (quando for implantar)
	- Ao criar serviço no Cloud Run, atribua `ads-pipeline-sa` como Service Account do serviço.

13. Cloud Build / CI
	- Configure `cloudbuild.yaml` para usar a service account do projeto ou especifique permissões necessárias.

14. Validar configurações básicas
	- Teste upload para GCS com a SA / credenciais locais.
```powershell
python -c "from google.cloud import storage; client=storage.Client(); print(list(client.list_buckets())[:5])"
```

15. Checklist final antes de deploy
	- Billing ativo e associado ao projeto
	- APIs ativadas
	- Service Account criada com roles corretos
	- Segredos criados no Secret Manager e acessíveis pela SA
	- Bucket GCS criado e teste de upload OK
	- Dataset BigQuery criado e permissões ok

Observações rápidas para junior
- Nunca comite `ads-pipeline-sa-key.json`. Adicione ao `.gitignore` se usar localmente.
- Use `gcloud` e `gsutil` para operações rápidas; prefira Secret Manager para segredos em ambiente cloud.
- Comece testando localmente com a chave da SA, depois remova e passe a usar a SA do Cloud Run em produção.

