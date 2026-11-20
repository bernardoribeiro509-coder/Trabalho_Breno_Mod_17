from database.connection import get_connection

try:
    connection = get_connection()

    if connection.is_connected():
        print("ligação a base de dados")

    connection.close()

except Exception as error:
    print("Erro: ", error)