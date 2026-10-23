import boto3


ENDPOINT = "http://localhost:4566"
REGIAO = "us-east-1"

CREDENCIAIS_FAKE = {
    "aws_access_key_id": "test",
    "aws_secret_access_key": "test",
    "region_name": REGIAO,
}

def get_s3_client():
    """Cliente pra falar com o S3 (armazenamento de arquivos)."""
    return boto3.client("s3", endpoint_url=ENDPOINT, **CREDENCIAIS_FAKE)

def get_dynamodb_resource():
    """Recurso pra falar com o DynamoDB (banco NoSQL)."""
    return boto3.resource("dynamodb", endpoint_url=ENDPOINT, **CREDENCIAIS_FAKE)
