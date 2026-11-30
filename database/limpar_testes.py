from connection import get_connection

conn = get_connection()
cursor = conn.cursor()

try:
    # encomendas que têm itens ligados a lotes
    cursor.execute("SELECT DISTINCT encomenda_id FROM itens_encomenda")
    ids = [linha[0] for linha in cursor.fetchall()]
    marcas = ", ".join(["%s"] * len(ids))

    # mostrar o que vai ser apagado
    for tabela in ["lotes_vidro", "depositos", "itens_encomenda"]:
        cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
        print(f"{tabela}: {cursor.fetchone()[0]} registos")

    total_faturas = 0
    if ids:
        cursor.execute(f"SELECT COUNT(*) FROM faturas WHERE encomenda_id IN ({marcas})", ids)
        total_faturas = cursor.fetchone()[0]
    print(f"encomendas: {len(ids)} (IDs: {ids})")
    print(f"faturas: {total_faturas}")

    if input("Escreve APAGAR para continuar: ") != "APAGAR":
        print("Cancelado. Nada foi apagado.")
    else:
        # a ordem respeita as chaves estrangeiras
        if ids:
            cursor.execute(f"DELETE FROM faturas WHERE encomenda_id IN ({marcas})", ids)
        cursor.execute("DELETE FROM itens_encomenda")
        if ids:
            cursor.execute(f"DELETE FROM encomendas WHERE id IN ({marcas})", ids)
        cursor.execute("DELETE FROM depositos")
        cursor.execute("DELETE FROM lotes_vidro")
        conn.commit()
        print("Dados de teste apagados.")
except Exception:
    conn.rollback()
    raise
finally:
    cursor.close()
    conn.close()