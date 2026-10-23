# Pipeline de Tratamento de Dados — S3 + Lambda (conceito) + DynamoDB, local via LocalStack

Projeto de portfólio simulando um pipeline de dados nos moldes da AWS, rodando 100% local — sem conta AWS, sem cartão de crédito.

## Conceitos AWS que este projeto ensina

### Amazon S3
Serviço de armazenamento de arquivos da AWS, organizado em buckets. Usamos dois: `dados-brutos` (onde os arquivos sujos chegam) e `dados-tratados` (onde a versão limpa fica).

### AWS Lambda (conceito)
Serviço de computação serverless. O código de `tratar_dados.py` representa a lógica que rodaria dentro de uma função Lambda real, disparada automaticamente quando um arquivo chega no S3.

### Amazon DynamoDB
Banco de dados NoSQL gerenciado da AWS. Guardamos um resumo de cada processamento: linhas antes, depois, e quantas foram removidas.

### LocalStack
Ferramenta open-source que simula os serviços AWS localmente via Docker, sem custo e sem conta na AWS.

## Arquitetura

gerar_dados_sujos.py gera CSV com problemas e sobe pro bucket "dados-brutos". Depois, tratar_dados.py simula uma função Lambda: lê, limpa, trata, sobe pro bucket "dados-tratados" e grava um resumo na tabela DynamoDB "resumo_arquivos". Por fim, consultar_resultado.py mostra o antes/depois.

## Tratamentos aplicados

- Espaços extras no nome: removidos com `.strip()`, comum em dados de formulário
- Email com maiúsculas misturadas: padronizado com `.lower()`, pois email não é case-sensitive
- Cidade vazia ou só espaços: vira "Não informado", padronizando formas diferentes de "sem dado"
- Idade faltando: preenchida com a mediana, mais robusta que média contra outliers
- Salário negativo: linha removida, por ser fisicamente impossível

## Como rodar

docker compose up -d

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

cd python

python criar_infra.py

python gerar_dados_sujos.py

python tratar_dados.py

python consultar_resultado.py