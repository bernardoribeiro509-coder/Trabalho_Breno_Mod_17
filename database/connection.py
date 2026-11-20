import os # le as configs do sistema
from pathlib import Path

import mysql.connector # comunica com o TiDB
from dotenv import load_dotenv # carrega a pass do .env

BASE_DIR = Path(__file__).resolve().parent.parent # caminho para a pasta principal

load_dotenv(BASE_DIR/ ".env") # carrega as variaveis do ficheiro .env
print("Caminho do projeto: ", BASE_DIR)
print("Ficheiro .env existe: ", (BASE_DIR/ ".env").is_file())
print("Variaveis carregadas:",{
    key:bool(os.getenv(key))
    for key in [
        "TIDB_HOST",
        "TIDB_PORT",
        "TIDB_USER",
        "TIDB_PASSWORD",
        "TIDB_DATABASE"
    ]
})

def get_connection():
    # cria e devolve uma ligação segura á base de dados

    host = os.getenv("TIDB_HOST")
    port = os.getenv("TIDB_PORT")
    user = os.getenv("TIDB_USER")
    password = os.getenv("TIDB_PASSWORD")
    database = os.getenv("TIDB_DATABASE")

    #verifica se as configs existem ou não
    if not all([host, port, user, password, database]):
        raise ValueError("Faltam configurações no ficheiro .env")

    # localiza o certificado SSL
    certificate = BASE_DIR/ "certificates" /"isrgrootx1.pem"

    if not certificate.is_file():
        raise FileNotFoundError(
            f"Certificado SSL não encontrado: {certificate}"
        )

    connection = mysql.connector.connect(
        host=host,
        port=int(port),
        user=user,
        password=password,
        database=database,
        ssl_ca=str(certificate),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    return connection