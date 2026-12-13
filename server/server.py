import json
import logging
import os
import socket
import sys
import threading
from datetime import date, datetime, timedelta
from typing import Any

from dotenv import load_dotenv
from mysql.connector import Error as MySQLError

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import repository.agendamento_repository as repository
import repository.cliente_repository as cliente_repository

logger = logging.getLogger(__name__)

MAX_LINE_BYTES = 4096
MAX_OBSERVATION_MESSAGE_LENGTH = 255
VALID_PAYMENTS = ("APOS_CORTE", "PIX_ONLINE")
VALID_STATUS = ("AGENDADO", "ATENDIDO")


def build_error_message_response(message: str) -> dict[str, str]:
    """Monta a resposta padrão de erro.

    Args:
        message: Mensagem que descreve o erro ocorrido.

    Returns:
        Dicionário com `status` igual a "erro" e a `mensagem` informada.
    """
    return {"status": "erro", "mensagem": message}


def build_success_message_response(message: str) -> dict[str, str]:
    """Monta a resposta padrão de sucesso contendo apenas uma mensagem.

    Args:
        message: Mensagem que descreve o resultado da operação.

    Returns:
        Dicionário com `status` igual a "ok" e a `mensagem` informada.
    """
    return {"status": "ok", "mensagem": message}


def build_success_list_response(data: list[dict[str, Any]]) -> dict[str, Any]:
    """Monta a resposta de sucesso para uma lista de registros.

    Cada registro é convertido por `to_json_safe` para que possa ser serializado
    como JSON.

    Args:
        data: Lista de registros retornados pelo banco de dados.

    Returns:
        Dicionário com `status` igual a "ok" e a lista de registros em `dados`.
    """
    values = []

    for d in data:
        values.append(to_json_safe(d))

    return {"status": "ok", "dados": values}


def build_sucess_record_response(id_: int) -> dict[str, Any]:
    """Busca um agendamento e monta a resposta de sucesso com o registro.

    Args:
        id_: ID do agendamento que será buscado.

    Returns:
        Dicionário com `status` igual a "ok" e o registro em `dados`. Se o
        agendamento não existir, retorna a resposta de erro correspondente.

    Raises:
        mysql.connector.Error: Quando ocorre um erro ao consultar o banco de dados.
    """
    data = repository.buscar_agendamento_por_id(id_)

    if data is None:
        return build_error_message_response(f"Agendamento {id_} não foi encontrado.")

    return {"status": "ok", "dados": to_json_safe(data)}


def get_data(request: dict) -> tuple[dict | None, str | None]:
    """Extrai o campo `dados` de uma requisição.

    Args:
        request: Requisição já convertida de JSON para dicionário.

    Returns:
        Tupla `(dados, erro)`. Em caso de sucesso, `erro` é None. Se o campo estiver
        ausente ou não for um objeto, `dados` é None e `erro` contém a mensagem.
    """
    data = request.get("dados")

    if not isinstance(data, dict):
        return None, "Campo 'dados' ausente ou inválido"

    return data, None


def to_json_safe(value: dict[str, Any]) -> dict[str, Any]:
    """Converte os valores de um registro para tipos serializáveis em JSON.

    Valores `timedelta` (usados pelo MySQL para colunas de hora) são convertidos
    para texto no formato HH:MM e valores `date` para texto no formato ISO. Os
    demais valores são mantidos como estão.

    Args:
        value: Registro retornado pelo banco de dados.

    Returns:
        Novo dicionário com os mesmos campos e valores compatíveis com `json.dumps`.
    """
    # É necessário fazer isso porque o json.dumps não converde date/timedelta que é formato
    # retornado pelo mysql depois das operações no banco.
    output: dict[str, Any] = {}
    for key, value in value.items():
        if isinstance(value, timedelta):
            total_seconds = int(value.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            output[key] = f"{hours:02d}:{minutes:02d}"
        elif isinstance(value, date):
            output[key] = value.isoformat()
        else:
            output[key] = value
    return output


def validate_id(value: Any, field: str = "ID") -> tuple[int | None, str | None]:
    """Valida se um valor é um ID inteiro positivo.

    Booleanos são rejeitados, mesmo sendo subclasse de `int`.

    Args:
        value: Valor recebido na requisição.
        field: Nome do campo, usado na mensagem de erro. Com o valor padrão "ID",
            a mensagem de erro é genérica.

    Returns:
        Tupla `(id, erro)`. Em caso de sucesso, `erro` é None. Caso contrário,
        `id` é None e `erro` contém a mensagem.
    """
    if isinstance(value, bool):
        valid = False

    elif not isinstance(value, int):
        valid = False

    elif value <= 0:
        valid = False

    else:
        valid = True

    if not valid:
        if field == "ID":
            return None, "ID inválido."

        return None, f"O campo '{field}' é inválido."

    return value, None


def validate_agendamento_date(value: Any) -> tuple[str | None, str | None]:
    """Valida a data do agendamento.

    Args:
        value: Texto com a data no formato AAAA-MM-DD.

    Returns:
        Tupla `(data, erro)`. Em caso de sucesso, `data` é o texto normalizado no
        formato AAAA-MM-DD e `erro` é None. Caso contrário, `data` é None e `erro`
        contém a mensagem.
    """
    if not isinstance(value, str) or not value.strip():
        return None, "O campo 'data_agendamento' não pode ficar vazio."

    try:
        data = datetime.strptime(value.strip(), "%Y-%m-%d")
    except ValueError:
        return None, "Data inválida. Use AAAA-MM-DD."

    return data.strftime("%Y-%m-%d"), None


def validate_agendamento_time(value: Any) -> tuple[str | None, str | None]:
    """Valida o horário do agendamento.

    Args:
        value: Texto com o horário no formato HH:MM.

    Returns:
        Tupla `(horario, erro)`. Em caso de sucesso, `horario` é o texto
        normalizado no formato HH:MM e `erro` é None. Caso contrário, `horario` é
        None e `erro` contém a mensagem.
    """
    if not isinstance(value, str) or not value.strip():
        return None, "O campo 'horario' não pode ficar vazio."
    try:
        hora = datetime.strptime(value.strip(), "%H:%M")
    except ValueError:
        return None, "Horário inválido. Use o formato HH:MM."
    return hora.strftime("%H:%M"), None


def validate_choice(
    value: Any, field: str, valids: tuple[str, ...]
) -> tuple[str | None, str | None]:
    """Valida se um texto está entre as opções permitidas.

    A comparação ignora espaços nas extremidades e diferença entre maiúsculas e
    minúsculas.

    Args:
        value: Valor recebido na requisição.
        field: Nome do campo, usado nas mensagens de erro.
        valids: Opções permitidas, em letras maiúsculas.

    Returns:
        Tupla `(opcao, erro)`. Em caso de sucesso, `opcao` é o valor normalizado
        em maiúsculas e `erro` é None. Caso contrário, `opcao` é None e `erro`
        contém a mensagem.
    """
    if not isinstance(value, str) or not value.strip():
        return None, f"O campo '{field}' não pode ficar vazio."

    v = value.strip().upper()

    if v not in valids:
        return None, f"Campo '{field}' inválido. Use: {', '.join(valids)}."

    return v, None


def validate_observation(value: Any) -> tuple[str | None, str | None]:
    """Valida a observação do agendamento, que é opcional.

    Args:
        value: Valor recebido na requisição. Pode ser None ou texto.

    Returns:
        Tupla `(observacao, erro)`. Se o valor for None ou um texto vazio,
        `observacao` é None e `erro` também. Se for válido, `observacao` é o texto
        sem espaços nas extremidades. Caso contrário, `observacao` é None e `erro`
        contém a mensagem.
    """
    if value is None:
        return None, None

    if not isinstance(value, str):
        return None, "O campo 'observacao' deve ser texto."

    text = value.strip()
    if text == "":
        return None, None

    if len(text) > MAX_OBSERVATION_MESSAGE_LENGTH:
        return (
            None,
            f"O campo 'observacao' excede {MAX_OBSERVATION_MESSAGE_LENGTH} caracteres.",
        )

    return text, None


def validate_create_agendamento_data(
    data: dict,
) -> tuple[dict[str, Any] | None, str | None]:
    """Valida todos os campos necessários para criar um agendamento.

    Os campos são validados em sequência e a validação para no primeiro erro.

    Args:
        data: Conteúdo do campo `dados` da requisição, com as chaves `cliente_id`,
            `barbeiro_id`, `servico_id`, `data_agendamento`, `horario`,
            `pagamento` e, opcionalmente, `observacao`.

    Returns:
        Tupla `(campos, erro)`. Em caso de sucesso, `campos` é um dicionário com os
        valores validados e normalizados e `erro` é None. Caso contrário, `campos`
        é None e `erro` contém a mensagem.
    """
    cliente_id, mensagem = validate_id(data.get("cliente_id"), "cliente_id")
    if mensagem:
        return None, mensagem

    barbeiro_id, mensagem = validate_id(data.get("barbeiro_id"), "barbeiro_id")
    if mensagem:
        return None, mensagem

    servico_id, mensagem = validate_id(data.get("servico_id"), "servico_id")
    if mensagem:
        return None, mensagem

    data_agendamento, mensagem = validate_agendamento_date(data.get("data_agendamento"))
    if mensagem:
        return None, mensagem

    horario, mensagem = validate_agendamento_time(data.get("horario"))
    if mensagem:
        return None, mensagem

    pagamento, mensagem = validate_choice(
        data.get("pagamento"), "pagamento", VALID_PAYMENTS
    )
    if mensagem:
        return None, mensagem

    observacao, mensagem = validate_observation(data.get("observacao"))
    if mensagem:
        return None, mensagem

    campos = {
        "cliente_id": cliente_id,
        "barbeiro_id": barbeiro_id,
        "servico_id": servico_id,
        "data_agendamento": data_agendamento,
        "horario": horario,
        "pagamento": pagamento,
        "observacao": observacao,
    }
    return campos, None


def process_request(line: str, addr: tuple[str, int] | None = None) -> dict | None:
    """Interpreta uma requisição JSON e executa a ação solicitada.

    As ações suportadas, informadas no campo `acao`, são: "sair", "listar",
    "criar", "atualizar" e "excluir".

    Args:
        line: Linha de texto contendo a requisição em formato JSON.
        addr: Endereço IP e porta do cliente conectado, usado para logar quem
            enviou a requisição.

    Returns:
        Dicionário com a resposta que será enviada ao cliente, ou None quando a
        ação for "sair" e a conexão deve ser encerrada.

    Raises:
        mysql.connector.Error: Quando ocorre um erro no banco de dados. O erro é
            tratado por `handle_line`.
    """
    try:
        request = json.loads(line)
    except json.JSONDecodeError:
        return build_error_message_response("JSON inválido.")

    if not isinstance(request, dict):
        return build_error_message_response("Requisição inválida.")

    action = request.get("acao")
    if addr:
        logger.info("IP=%s Ação=%s", addr[0], action)
    else:
        logger.info("Ação recebida!")

    if action == "sair":
        return None

    if action == "listar":
        data, message = get_data(request)
        if message:
            return build_error_message_response(message)
        cliente_id, message = validate_id(data.get("cliente_id"), "cliente_id")
        if message:
            return build_error_message_response(message)
        values = repository.listar_agendamentos_view(cliente_id)
        return build_success_list_response(values)

    if action == "listar_clientes":
        values = cliente_repository.listar_clientes()
        return build_success_list_response(values)

    if action == "criar":
        data, message = get_data(request)
        if message:
            return build_error_message_response(message)
        fields, message = validate_create_agendamento_data(data)
        if message:
            return build_error_message_response(message)
        try:
            new_agendamento_id = repository.criar_agendamento(**fields)
        except (ValueError, LookupError) as err:
            return build_error_message_response(str(err))
        return build_sucess_record_response(new_agendamento_id)

    if action == "atualizar":
        id_, message = validate_id(request.get("id"))
        if message:
            return build_error_message_response(message)
        data, message = get_data(request)
        if message:
            return build_error_message_response(message)
        status, message = validate_choice(data.get("status"), "status", VALID_STATUS)
        if message:
            return build_error_message_response(message)
        if repository.buscar_agendamento_por_id(id_) is None:
            return build_error_message_response(
                f"Agendamento não encontrando com o id: {id_}"
            )
        repository.atualizar_status_do_agendamento(id_, status)
        return build_sucess_record_response(id_)

    if action == "excluir":
        id_, message = validate_id(request.get("id"))
        if message:
            return build_error_message_response(message)
        if not repository.excluir_agendamento(id_):
            return build_error_message_response(
                f"Agendamento não encontrado com o id: {id_}"
            )
        return build_success_message_response(f"Agendamento {id_} excluído com sucesso")

    return build_error_message_response(f"Ação desconhecida: '{action}'.")


def handle_line(raw: bytes, addr: tuple[str, int]) -> dict | None:
    """Decodifica uma linha recebida do cliente e a processa com segurança.

    Erros de banco de dados e erros inesperados são registrados no log e
    convertidos em uma resposta de erro, para que a conexão não seja derrubada.

    Args:
        raw: Linha recebida do cliente, em bytes, codificada em UTF-8.
        addr: Endereço IP e porta do cliente conectado.

    Returns:
        Dicionário com a resposta que será enviada ao cliente, ou None quando a
        conexão deve ser encerrada.
    """
    try:
        line = raw.decode("utf-8").strip()
        return process_request(line, addr)
    except MySQLError:
        logger.exception("Erro no banco de dados")
        return build_error_message_response("Erro interno do server")
    except Exception:
        logger.exception("Erro inesperado ao processar requisição")
        return build_error_message_response("Erro interno no server")


def send_json(conn: socket.socket, payload: dict) -> None:
    """Serializa e envia uma resposta JSON ao cliente.

    Args:
        conn: Socket utilizado na comunicação.
        payload: Dicionário que será enviado como JSON.
    """
    message = json.dumps(payload, ensure_ascii=False) + "\n"
    conn.sendall(message.encode("utf-8"))


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
    """Gerencia a comunicação com um cliente conectado ao servidor.

    Recebe os dados enviados pelo cliente e devolve eles como resposta. A comunicação é
    encerrada quando o cliente fecha a conexão.

    Args:
        conn: Socket utilizado para a comunicação com o cliente.
        addr: Endereço IP e porta do cliente conectado.

    Raises:
        OSError: Quando ocorre um erro durante a comunicação com o cliente.
    """
    logger.info("Cliente conectado: %s:%s", *addr)
    # O TCP é um fluxo de bytes sem fronteira entre mensagens. O protocolo aqui é um
    # json por linha terminando com \n no final adicionado no send_json, e o makefile
    # permite ler o que chega linha por linha.
    # Veja: https://docs.python.org/3/howto/sockets.html
    reader = conn.makefile("rb")
    try:
        while True:
            # Lê até MAX_LINE_BYTES + 1 bytes. Esse byte extra serve para identificar
            # se a mensagem ultrapassou o limite permitido
            raw = reader.readline(MAX_LINE_BYTES + 1)

            if not raw:
                break

            if not raw.endswith(b"\n"):
                if len(raw) > MAX_LINE_BYTES:
                    send_json(
                        conn, build_error_message_response("Mensagem grande demais")
                    )
                else:
                    logger.warning("Cliente caiu no meio da mensagem")
                break

            response = handle_line(raw, addr)

            if response is None:
                break

            send_json(conn, response)
            logger.info("Resposta: %s", response.get("status"))

    except ConnectionResetError:
        logger.warning("Conexão resetada pelo cliente %s:%s", *addr)
    except BrokenPipeError:
        logger.warning("Pipe quebrado com cliente %s:%s", *addr)
    except OSError as err:
        logger.warning("Erro de comunicação com %s:%s: %s", *addr, err)

    finally:
        reader.close()
        conn.close()
        logger.info("Cliente desconectado: %s:%s", *addr)


def run_server(host: str, port: int) -> None:
    """Inicializa o servidor e aguarda conexões de clientes.

    Cria um socket TCP, configura suas opções, associa ele ao endereço especificado e
    aguarda conexões de clientes indefinidamente.

    Args:
        host: Endereço IP no qual o servidor vai ficar disponível.
        port: Porta na qual o servidor irá aguardar as conexões.

    Raises:
        OSError: Quando ocorre um erro durante a criação, configuração ou inicialização
        do socket do servidor.
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # Rodar o servidor com certa frequência para fazer testes sem um intervalo entre
        # as execuções pode causar o erro "OSError: [Errno 98] Address already in use".
        # Para resolver isso, a própria documentação mostra uma configuração nas opções
        # do socket que permite ao kernel reutilizar o endereço local sem precisar aguardar
        # pelo timeout natural.
        # Veja: https://docs.python.org/3/library/socket.html#:~:text=socket.SO_REUSEADDR
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen()
        logger.info("Servidor aguardando conexões em %s:%s", host, port)

        while True:
            try:
                conn, addr = server.accept()
            except socket.timeout:
                continue
            # Cada cliente é atendido em uma thread própria, assim um cliente não
            # bloqueia os outros. Com daemon=True, as threads não impedem o servidor de
            # encerrar, mesmo que ainda existam clientes conectados.
            # Veja: https://docs.python.org/3/library/threading.html#thread-objects
            threading.Thread(
                target=handle_client,
                args=(conn, addr),
                name=f"cliente-{addr[0]}:{addr[1]}",
                daemon=True,
            ).start()

    except KeyboardInterrupt:
        logger.info("Encerrando servidor")
    finally:
        server.close()
        logger.info("Socket do servidor encerrado")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    load_dotenv()

    server_host = os.getenv("SERVER_HOST", "0.0.0.0")
    server_port = int(os.getenv("SERVER_PORT", "5000"))

    run_server(server_host, server_port)
