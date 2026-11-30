from database.connection import get_connection


def consultar(sql, valores=()):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(sql, valores)
    linhas = cursor.fetchall()
    connection.close()
    return linhas


def executar(sql, valores=()):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(sql, valores)
    connection.commit()
    connection.close()
    return cursor.lastrowid
