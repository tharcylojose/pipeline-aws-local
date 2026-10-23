"""
Consulta o DynamoDB pra ver o histórico de processamentos, e baixa o
CSV tratado do bucket 'processed' pra mostrar o antes/depois.
"""
from io import StringIO

import pandas as pd

from aws_local import get_dynamodb_resource, get_s3_client
from criar_infra import BUCKET_PROCESSED, TABELA_RESUMO


def listar_resumos():
    dynamodb = get_dynamodb_resource()
    tabela = dynamodb.Table(TABELA_RESUMO)
    resposta = tabela.scan()
    return resposta["Items"]


def mostrar_csv_tratado(nome_arquivo):
    s3 = get_s3_client()
    resposta = s3.get_object(Bucket=BUCKET_PROCESSED, Key=nome_arquivo)
    conteudo = resposta["Body"].read().decode("utf-8")
    return pd.read_csv(StringIO(conteudo))


if __name__ == "__main__":
    print("Resumos gravados no DynamoDB:\n")
    for item in listar_resumos():
        print(f"- {item['nome_arquivo']}: {item['linhas_antes']} -> {item['linhas_depois']} linhas "
              f"({item['linhas_removidas']} removidas) em {item['processado_em']}")

    print("\nPrimeiras linhas do CSV tratado:\n")
    df = mostrar_csv_tratado("clientes_lote_01.csv")
    print(df.head(10).to_string(index=False))