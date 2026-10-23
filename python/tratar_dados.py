"""
Lê um CSV sujo do bucket 'raw', trata os dados, sobe a versão limpa
pro bucket 'processed', e grava um resumo no DynamoDB.
"""
from datetime import datetime, timezone
from io import StringIO

import pandas as pd

from aws_local import get_dynamodb_resource, get_s3_client
from criar_infra import BUCKET_PROCESSED, BUCKET_RAW, TABELA_RESUMO


def baixar_csv_do_s3(nome_arquivo):
    s3 = get_s3_client()
    resposta = s3.get_object(Bucket=BUCKET_RAW, Key=nome_arquivo)
    conteudo = resposta["Body"].read().decode("utf-8")
    return pd.read_csv(StringIO(conteudo))


def tratar_dataframe(df):
    linhas_antes = len(df)

    # 1. Tirar espaços em branco extras dos nomes
    df["nome"] = df["nome"].str.strip()

    # 2. Padronizar emails em minúsculas
    df["email"] = df["email"].str.lower().str.strip()

    # 3. Cidade vazia/espaços/nula -> "Não informado"
    df["cidade"] = df["cidade"].replace(r"^\s*$", None, regex=True)
    df["cidade"] = df["cidade"].fillna("Não informado")

    # 4. Idade nula -> preenchida com a MEDIANA
    mediana_idade = df["idade"].median()
    df["idade"] = df["idade"].fillna(mediana_idade).astype(int)

    # 5. Salário negativo -> vira nulo, depois linha é removida
    df.loc[df["salario"] < 0, "salario"] = None
    df = df.dropna(subset=["salario"])

    linhas_depois = len(df)
    linhas_removidas = linhas_antes - linhas_depois

    return df, linhas_antes, linhas_depois, linhas_removidas


def subir_csv_tratado(df, nome_arquivo):
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    s3 = get_s3_client()
    s3.put_object(Bucket=BUCKET_PROCESSED, Key=nome_arquivo, Body=csv_buffer.getvalue())


def gravar_resumo_dynamodb(nome_arquivo, linhas_antes, linhas_depois, linhas_removidas):
    dynamodb = get_dynamodb_resource()
    tabela = dynamodb.Table(TABELA_RESUMO)
    tabela.put_item(Item={
        "nome_arquivo": nome_arquivo,
        "linhas_antes": linhas_antes,
        "linhas_depois": linhas_depois,
        "linhas_removidas": linhas_removidas,
        "processado_em": datetime.now(timezone.utc).isoformat(),
    })


def processar_arquivo(nome_arquivo):
    print(f"Baixando '{nome_arquivo}' do bucket '{BUCKET_RAW}'...")
    df = baixar_csv_do_s3(nome_arquivo)

    print("Tratando os dados...")
    df_limpo, antes, depois, removidas = tratar_dataframe(df)

    print(f"Subindo versão tratada pro bucket '{BUCKET_PROCESSED}'...")
    subir_csv_tratado(df_limpo, nome_arquivo)

    print("Gravando resumo no DynamoDB...")
    gravar_resumo_dynamodb(nome_arquivo, antes, depois, removidas)

    print(f"Concluído: {antes} linhas -> {depois} linhas ({removidas} removidas).")


if __name__ == "__main__":
    processar_arquivo("clientes_lote_01.csv")