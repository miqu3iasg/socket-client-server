from typing import Any

from database.connection import connect


def listar_clientes() -> list[dict[str, Any]]:
    """Lista todos os clientes cadastrados.

    Args:
        None.

    Returns:
        Uma lista de dicionários com 'id' e 'nome' de cada cliente,
        ordenados por ID. A lista fica vazia se não houver clientes
        cadastrados.
    """
    query = """
        SELECT id, nome
        FROM cliente
        ORDER BY id
    """
    with connect() as cnx:
        cursor = cnx.cursor(dictionary=True)
        try:
            cursor.execute(query)
            return cursor.fetchall()
        finally:
            cursor.close()
