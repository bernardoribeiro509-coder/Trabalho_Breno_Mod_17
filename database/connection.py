import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent  # pasta principal do projeto
load_dotenv(BASE_DIR / ".env")  # carrega as passwords do ficheiro .env


def get_connection():
    # cria uma ligação segura (SSL) à base de dados TiDB
    return mysql.connector.connect(
        host=os.getenv("TIDB_HOST"),
        port=int(os.getenv("TIDB_PORT")),
        user=os.getenv("TIDB_USER"),
        password=os.getenv("TIDB_PASSWORD"),
        database=os.getenv("TIDB_DATABASE"),
        ssl_ca=str(BASE_DIR / "certificates" / "isrgrootx1.pem"),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )
