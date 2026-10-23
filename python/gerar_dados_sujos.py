"""
Gera um CSV com problemas típicos de dados reais (valores faltando,
espaços extras, tipos inconsistentes) e sobe pro bucket S3 'raw'.
"""
import random
from io import StringIO

import pandas as pd
from faker import Faker

from aws_local import get_s3_client
from criar_infra import BUCKET_RAW

fake = Faker("pt_BR")


def gerar_csv_sujo(n_linhas=50):
    linhas = []
    for _ in range(n_linhas):
        nome = fake.name()
        idade = random.choice([random.randint(18, 70), None, None])
        email = fake.email().upper() if random.random() > 0.5 else fake.email()
        cidade = random.choice([fake.city(), "", "  ", None])
        salario = random.choice([round(random.uniform(1500, 15000), 2), None, -1])

        linhas.append({
            "nome": f"  {nome}  " if random.random() > 0.7 else nome,
            "idade": idade,
            "email": email,
            "cidade": cidade,
            "salario": salario,
        })

    return pd.DataFrame(linhas)


def subir_para_s3(df, nome_arquivo):
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)

    s3 = get_s3_client()
    s3.put_object(Bucket=BUCKET_RAW, Key=nome_arquivo, Body=csv_buffer.getvalue())
    print(f"'{nome_arquivo}' enviado pro bucket '{BUCKET_RAW}' ({len(df)} linhas).")


if __name__ == "__main__":
    df = gerar_csv_sujo(n_linhas=50)
    subir_para_s3(df, "clientes_lote_01.csv")