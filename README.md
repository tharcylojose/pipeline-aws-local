# ☁️ Pipeline de Tratamento de Dados Cloud — AWS S3 + DynamoDB via LocalStack

[![CI Pipeline](https://github.com/tharcylojose/pipeline-aws-local/actions/workflows/ci.yml/badge.svg)](https://github.com/tharcylojose/pipeline-aws-local/actions/workflows/ci.yml)
[![Portfólio Live](https://img.shields.io/badge/Terminal_Vivo_%26_SQL_Wasm-tharcylojose.github.io-06B6D4)](https://tharcylojose.github.io/#execucao)

Pipeline **ETL** em **Python** e **Pandas** simulando uma arquitetura serverless de nuvem nos padrões da **AWS**, rodando 100% em container **Docker** via **LocalStack** e integrado com o SDK oficial **Boto3**.

---

## 🖥️ Projeto Rodando na Prática (Execução Real em Docker)

![Execução Real LocalStack AWS S3 e DynamoDB](docs/aws-localstack-live.png)

---

## 🏗️ Arquitetura do Fluxo ETL

```text
gerar_dados_sujos.py (gera lotes CSV com inconsistências reais de produção)
        ↓  [SDK Boto3]
Amazon S3 — Bucket "dados-brutos" (camada Raw)
        ↓  [tratar_dados.py — lógica estilo AWS Lambda + Pandas]
 Amazon S3 — Bucket "dados-tratados" (camada Processed / Clean)
        +
Amazon DynamoDB — Tabela NoSQL "resumo_arquivos" (auditoria e linhagem de execução)
        ↓
consultar_resultado.py (consulta histórico no DynamoDB e inspeciona CSV limpo)
```

## 🧹 Regras de Qualidade e Transformação (`Pandas`)

- **Higienização textual:** remoção de espaços excedentes em nomes (`.str.strip()`).
- **Padronização de identificadores:** normalização de e-mails para caixa baixa (`.str.lower()`).
- **Tratamento de valores ausentes:** cidades vazias ou em branco convertidas para `"Não informado"`.
- **Imputação estatística:** idades ausentes preenchidas com a **mediana** da amostra (robusta a *outliers*).
- **Filtro de integridade:** salários negativos ou nulos descartados antes da carga na camada *processed*, registrando a contagem exata de linhas descartadas no **DynamoDB**.

---

## 🚀 Como Executar Localmente

```bash
# 1. Subir o LocalStack (S3 + DynamoDB na porta 4566)
docker compose up -d

# 2. Criar ambiente virtual e instalar dependências
python -m venv venv
venv\Scripts\activate     # Windows (ou source venv/bin/activate no Linux/macOS)
pip install -r requirements.txt

# 3. Provisionar buckets S3 + tabela DynamoDB e rodar o pipeline ETL completo
cd python
python criar_infra.py
python gerar_dados_sujos.py
python tratar_dados.py
python consultar_resultado.py
```

> **Portabilidade para AWS Real:** toda a comunicação utiliza **Boto3** desacoplado em `python/aws_local.py`. Para apontar para a nuvem AWS em produção, basta remover o `endpoint_url` local e configurar as credenciais IAM padrão.
