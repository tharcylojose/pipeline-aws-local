from botocore.exceptions import ClientError

from aws_local import get_dynamodb_resource, get_s3_client

BUCKET_RAW = "dados-brutos"
BUCKET_PROCESSED = "dados-tratados"
TABELA_RESUMO = "resumo_arquivos"

def criar_buckets():
    s3 = get_s3_client()
    for nome_bucket in (BUCKET_RAW, BUCKET_PROCESSED):
        try:
            s3.create_bucket(Bucket=nome_bucket)
            print(f"Bucket '{nome_bucket}' criado.")
        except ClientError as e:
            if "BucketAlreadyOwnedByYou" in str(e):
                print(f"Bucket '{nome_bucket}' já existia.")
            else:
                raise

def criar_tabela_dynamodb():
    dynamodb = get_dynamodb_resource()
    try:
        tabela = dynamodb.create_table(
            TableName=TABELA_RESUMO,
            KeySchema=[{"AttributeName": "nome_arquivo", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "nome_arquivo", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        tabela.wait_until_exists()
        print(f"Tabela '{TABELA_RESUMO}' criada.")
    except ClientError as e:
        if "ResourceInUseException" in str(e):
            print(f"Tabela '{TABELA_RESUMO}' já existia.")
        else:
            raise

        
if __name__ == "__main__":
    criar_buckets()
    criar_tabela_dynamodb()
    print("Infraestrutura pronta.")