import json
from pathlib import Path

from connection import get_connection

CAMINHO = Path(__file__).parent / "pontos.json"

with open(CAMINHO, "r", encoding="utf-8") as file:
    data = json.load(file)

campos = ["OBJECTID", "TPRS_DESC", "FRE_AB", "TOP_MOD_1", "PRSL_LOCAL"]
valores = [tuple(p["properties"].get(c) for c in campos) for p in data["features"]]

if not valores:
    raise SystemExit("O JSON não tem pontos. Nada foi alterado.")

LIGACOES = {"lotes_vidro": "fk_lote_ponto", "depositos": "fk_deposito_ponto"}

conn = get_connection()
cursor = conn.cursor()

try:
    # só avança se não houver registos que dependam dos pontos antigos
    for tabela in LIGACOES:
        cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
        total = cursor.fetchone()[0]
        if total:
            raise SystemExit(f"{tabela} tem {total} registos. Nada foi alterado.")

    cursor.execute("""
        SELECT TABLE_NAME, CONSTRAINT_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE REFERENCED_TABLE_SCHEMA = DATABASE()
          AND REFERENCED_TABLE_NAME = 'pontos_recolha'
    """)
    for tabela, nome in cursor.fetchall():
        cursor.execute(f"ALTER TABLE `{tabela}` DROP FOREIGN KEY `{nome}`")

    cursor.execute("DROP TABLE IF EXISTS pontos_recolha")
    cursor.execute("""
        CREATE TABLE pontos_recolha (
            OBJECTID   INT AUTO_INCREMENT PRIMARY KEY,
            TPRS_DESC  VARCHAR(100),
            FRE_AB     VARCHAR(100),
            TOP_MOD_1  VARCHAR(255),
            PRSL_LOCAL VARCHAR(255)
        )
    """)

    cursor.executemany("""
        INSERT INTO pontos_recolha
            (OBJECTID, TPRS_DESC, FRE_AB, TOP_MOD_1, PRSL_LOCAL)
        VALUES (%s, %s, %s, %s, %s)
    """, valores)
    conn.commit()

    for tabela, nome in LIGACOES.items():
        cursor.execute(f"""
            ALTER TABLE {tabela}
            ADD CONSTRAINT {nome}
            FOREIGN KEY (pontos_recolha_id)
            REFERENCES pontos_recolha(OBJECTID)
        """)

    cursor.execute("DROP TABLE IF EXISTS ponto_recolha_novo")
    print(f"{len(valores)} pontos guardados e ligações refeitas.")
finally:
    cursor.close()
    conn.close()
