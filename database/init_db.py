from pathlib import Path

from database.connection import get_connection

def init_database():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        schema_path = Path(__file__).parent/"schema.sql"

        with open(schema_path, "r", encoding="utf-8") as file:
            sql_script = file.read()

        statements = sql_script.split(";")

        for statement in statements:
            statement = statement.strip()

            if statement:
                cursor.execute(statement)

        print("Base de dados ligada com sucesso")

        cursor.execute("SHOW TABLES")

        tables = cursor.fetchall()

        for table in tables:
            print("-", tables[0])

    except Exception as error:
        print("Erro ao inicializar a BD: ", error)

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

if __name__ == "__main__":
    init_database()