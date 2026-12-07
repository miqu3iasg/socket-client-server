import logging
import os
import socket

from dotenv import load_dotenv

logger = logging.getLogger(__name__)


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

    try:
        while True:
            data = conn.recv(1024)

            if not data:
                break

            logger.info("Dados recebidos de %s:%s: %r", *addr, data)
            conn.sendall(data)

    finally:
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

        logging.info("Servidor aguardando conexões em %s:%s", host, port)

        while True:
            conn, addr = server.accept()
            handle_client(conn, addr)

    finally:
        server.close()
        logging.info("Socket do servidor encerrado")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    load_dotenv()

    server_host = os.getenv("SERVER_HOST", "127.0.0.1")
    server_port = int(os.getenv("SERVER_PORT", "5000"))

    run_server(server_host, server_port)
