from contextlib import contextmanager
from datetime import date, time, timedelta
from typing import Any, Iterator, cast

from mysql.connector import Error, IntegrityError, errorcode

from database.connection import connect


@contextmanager
def _cursor(dictionary: bool = False) -> Iterator[Any]:
    """Abre uma conexão com o banco de dados e entrega um cursor.

    A conexão é aberta ao entrar no bloco `with` e sempre fechada ao sair. Se o bloco
    terminar sem erro, a transação é confirmada com commit, se levantar um erro do
    conector MySQL, é desfeita com rollback e o erro é propagado. Outras exceções também
    são propagadas, e a transação não confirmada é descartada pelo fechamento da
    conexão.

    Como o commit acontece ao sair do bloco, o `return` dentro do `with` pode usar
    normalmente atributos do cursor, como `lastrowid` e `rowcount`.

    Args:
        dictionary: Se True, o cursor devolve cada linha como dicionário (chave = nome
        da coluna). Se False, devolve como tupla. O valor default é False.

    Yields:
        Um cursor MySQL conectado, pronto para executar queries.

    Raises:
        mysql.connector.Error: Se a conexão falhar ou se alguma query executada dentro
        do bloco falhar. A transação sofre rollback antes de o erro ser propagado.
    """
    cnx = connect()
    cursor = None
    try:
        cursor = cnx.cursor(dictionary=dictionary)
        yield cursor
        cnx.commit()
    except Error:
        cnx.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        cnx.close()


def criar_agendamento(
    cliente_id: int,
    barbeiro_id: int,
    servico_id: int,
    data_agendamento: date | str,
    horario: time | str,
    pagamento: str,
    observacao: str | None = None,
) -> int:
    """Cria um novo agendamento e salva no banco de dados.

    Args:
        cliente_id: Identificador único do cliente no banco de dados.
        barbeiro_id: Identificador único do barbeiro no banco de dados.
        servico_id: Identificador único do serviço no banco de dados.
        data_agendamento: Data do agendamento, como objeto date ou string no formato
        'AAAA-MM-DD'.
        horario: Horário do agendamento, como objeto time ou string no formato
        'HH:MM'.
        pagamento: 'APOS_CORTE' ou 'PIX_ONLINE'.
        observacao: Texto livre, opcional, o valor default é None.

    Returns:
        O ID do novo agendamento cadastrado.

    Raises:
        ValueError: Se o barbeiro já tem agendamento na mesma data e horário, ou se a
        forma de pagamento informada é inválida.
        LookupError: Se o cliente, o barbeiro ou o serviço informado não existe no banco
        de dados.
        mysql.connector.IntegrityError: Para qualquer outra violação de integridade não
        prevista.
    """
    query = """
        INSERT INTO agendamento (
            cliente_id,
            barbeiro_id,
            servico_id,
            data_agendamento,
            horario,
            pagamento,
            observacao
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    try:
        with _cursor() as cursor:
            cursor.execute(
                query,
                (
                    cliente_id,
                    barbeiro_id,
                    servico_id,
                    data_agendamento,
                    horario,
                    pagamento,
                    observacao,
                ),
            )
            return cast(int, cursor.lastrowid)
    except IntegrityError as err:
        if err.errno == errorcode.ER_DUP_ENTRY:
            raise ValueError(
                f"Barbeiro {barbeiro_id} já tem agendamento em "
                f"{data_agendamento} às {horario}."
            ) from err
        if err.errno == errorcode.ER_NO_REFERENCED_ROW_2:
            raise LookupError(
                "Cliente, barbeiro ou serviço informado não existe."
            ) from err
        if err.errno == errorcode.ER_CHECK_CONSTRAINT_VIOLATED:
            raise ValueError(f"Forma de pagamento inválida: {pagamento!r}.") from err
        raise


def listar_horarios_ocupados(
    barbeiro_id: int, data_agendamento: date | str
) -> list[timedelta]:
    """Retorna os horários já ocupados de um barbeiro em uma data.

    Args:
        barbeiro_id: Identificador único do barbeiro no banco de dados.
        data_agendamento: Data a ser consultada, como objeto date ou string no formato
        'AAAA-MM-DD'.

    Returns:
        Lista com os horários ocupados, cada um como objeto timedelta (é assim que o
        conector MySQL devolve colunas TIME). A lista fica vazia se não tem nenhum
        agendamento feito na data.
    """
    query = """
        SELECT horario FROM agendamento
        WHERE barbeiro_id = %s AND data_agendamento = %s
    """
    with _cursor(dictionary=True) as cursor:
        cursor.execute(query, (barbeiro_id, data_agendamento))
        return [linha["horario"] for linha in cursor.fetchall()]


def listar_fila_atendimento(data_agendamento: date | str) -> list[dict[str, Any]]:
    """Lista a fila de atendimentos do dia.

    Args:
        data_agendamento: Data a ser consultada, como objeto date ou string no formato
        'AAAA-MM-DD'.

    Returns:
        Lista de dicionários com os agendamentos ainda não atendidos do dia, ordenados
        por horário. Cada dicionário tem as chaves 'agendamento_id', 'cliente',
        'servico', 'barbeiro' e 'horario'. A lista fica vazia se não há ninguém na fila.
    """
    query = """
        SELECT agendamento_id, cliente, servico, barbeiro, horario
        FROM vw_fila_atendimento
        WHERE data_agendamento = %s
        ORDER BY horario
    """
    with _cursor(dictionary=True) as cursor:
        cursor.execute(query, (data_agendamento,))
        return cursor.fetchall()


def buscar_proximo_da_fila(data_agendamento: date | str) -> dict[str, Any] | None:
    """Retorna o próximo agendamento da fila de atendimento em uma determinada data.

    Args:
        data_agendamento: Data a ser consultada, como objeto date ou string no formato
        'AAAA-MM-DD'.

    Returns:
        Um dicionário com os dados do próximo agendamento da fila (o de menor horário),
        no mesmo formato de listar_fila_atendimento, ou None se não há ninguém na fila
        para ser atendido.
    """
    fila = listar_fila_atendimento(data_agendamento)
    return fila[0] if fila else None


def buscar_agendamento_por_id(agendamento_id: int) -> dict[str, Any] | None:
    """Retorna um agendamento pelo ID.

    Args:
        agendamento_id: Identificador único do agendamento no banco de dados.

    Returns:
        Um dicionário com os dados do agendamento ('id', 'cliente_id', 'barbeiro_id',
        'servico_id', 'data_agendamento', 'horario', 'pagamento', 'observacao' e
        'status'), ou None se não existir nenhum agendamento no banco de dados com o
        ID desejado. 'data_agendamento' vem como date e 'horario' como timedelta.
    """

    query = """
        SELECT
            id,
            cliente_id,
            barbeiro_id,
            servico_id,
            data_agendamento,
            horario,
            pagamento,
            observacao,
            status
        FROM agendamento
        WHERE id = %s
    """
    with _cursor(dictionary=True) as cursor:
        cursor.execute(query, (agendamento_id,))
        return cursor.fetchone()


def listar_todos_os_agendamentos(cliente_id: int) -> list[dict[str, Any]]:
    """Retorna todos os agendamentos de um cliente específico.

    Args:
        cliente_id: Identificador do cliente cujos agendamentos serão listados.

    Returns:
        Uma lista de dicionários com os dados dos agendamentos do cliente, no
        mesmo formato de buscar_agendamento_por_id. A lista fica vazia se o
        cliente não possui nenhum agendamento.
    """
    query = """
        SELECT
            id,
            cliente_id,
            barbeiro_id,
            servico_id,
            data_agendamento,
            horario,
            pagamento,
            observacao,
            status
        FROM agendamento
        WHERE cliente_id = %s
        ORDER BY data_agendamento, horario
    """
    with _cursor(dictionary=True) as cursor:
        cursor.execute(query, (cliente_id,))
        return cursor.fetchall()


def listar_agendamentos_view(cliente_id: int) -> list[dict[str, Any]]:
    """Retorna os agendamentos de um cliente usando a view vw_agendamentos.

    A view já faz o JOIN entre agendamento, cliente, barbeiro e servico,
    devolvendo nomes amigáveis (cliente, barbeiro, servico) em vez de apenas
    IDs.

    Args:
        cliente_id: Identificador do cliente cujos agendamentos serão listados.

    Returns:
        Uma lista de dicionários com os dados dos agendamentos do cliente,
        incluindo os nomes de cliente, barbeiro e serviço. A lista fica vazia se
        o cliente não possui nenhum agendamento.
    """
    query = """
        SELECT
            agendamento_id,
            cliente,
            barbeiro,
            servico,
            data_agendamento,
            horario,
            status
        FROM vw_agendamentos
        WHERE cliente_id = %s
        ORDER BY agendamento_id
    """
    with _cursor(dictionary=True) as cursor:
        cursor.execute(query, (cliente_id,))
        return cursor.fetchall()


def existe_conflito_de_horario(
    barbeiro_id: int, data_agendamento: date | str, horario: time | str
) -> bool:
    """Verifica se um barbeiro já tem agendamento em uma data e horário.

    Args:
        barbeiro_id: Identificador único do barbeiro no banco de dados.
        data_agendamento: Data a ser consultada, como objeto date ou string no formato
        'AAAA-MM-DD'.
        horario: Horário a ser consultado, como objeto time ou string no formato
        'HH:MM'.

    Returns:
        True se o barbeiro já tem agendamento na data e horário, ou False se o horário
        está livre.
    """
    query = """
        SELECT id FROM agendamento
        WHERE barbeiro_id = %s AND data_agendamento = %s AND horario = %s
    """
    with _cursor() as cursor:
        cursor.execute(query, (barbeiro_id, data_agendamento, horario))
        return cursor.fetchone() is not None


def atualizar_status_do_agendamento(agendamento_id: int, status: str) -> bool:
    """Atualiza o status de um agendamento.

    Args:
        agendamento_id: Identificador único do agendamento no banco de dados.
        status: Novo status do agendamento: 'AGENDADO' ou 'ATENDIDO'.

    Returns:
        True se o status do agendamento foi alterado, ou False se nenhuma linha foi
        alterada (o agendamento não existe, ou já estava com o status informado).

    Raises:
        mysql.connector.IntegrityError: Se o status informado não for 'AGENDADO' nem
        'ATENDIDO' (viola o CHECK da tabela).
    """
    query = "UPDATE agendamento SET status = %s WHERE id = %s"
    with _cursor() as cursor:
        cursor.execute(query, (status, agendamento_id))
        return cursor.rowcount > 0


def excluir_agendamento(agendamento_id: int) -> bool:
    """Exclui um agendamento do banco de dados.

    Args:
        agendamento_id: Identificador único do agendamento no banco de dados.

    Returns:
        True se o agendamento existia e foi excluído, ou False se não existe nenhum
        agendamento no banco de dados com o ID informado.
    """
    query = "DELETE FROM agendamento WHERE id = %s"
    with _cursor() as cursor:
        cursor.execute(query, (agendamento_id,))
        return cursor.rowcount > 0
