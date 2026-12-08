import logging
import os
import time

import mysql.connector
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

mysql_host = os.getenv("MYSQL_HOST")
mysql_database = os.getenv("MYSQL_DATABASE")
mysql_user = os.getenv("MYSQL_USER")
mysql_password = os.getenv("MYSQL_PASSWORD")
mysql_port = int(os.getenv("MYSQL_PORT", 3306))

CONFIG = {
    "user": mysql_user,
    "password": mysql_password,
    "port": mysql_port,
    "host": mysql_host,
    "database": mysql_database,
    "charset": "utf8mb4",
    "connection_timeout": 2,
}


def connect(config: dict | None = None, attempts: int = 2, delay: float = 0.5):
    """Conecta ao MySQL, tentando novamente com backoff exponencial.

    Args:
        config: Dicionário de configuração do conector. Se None, usa CONFIG.
        attempts: Número total de tentativas de conexão.
        delay: Base do backoff exponencial, em segundos. A espera após a tentativa n é
        delay * 2 ** (n - 1) (com delay=0.5: 0.5s, 1s, 2s...).

    Returns:
        A conexão MySQL aberta.

    Raises:
        ValueError: Se faltar alguma variável obrigatória no .env.
        mysql.connector.Error: Se todas as tentativas falharem.
    """
    if config is None:
        config = CONFIG

    missing = []
    for key in ("user", "password", "database"):
        if not config.get(key):
            missing.append(key)

    if missing:
        raise ValueError(
            f"Configuração do MySQL incompleta, faltando: {', '.join(missing)}"
        )

    for attempt in range(1, attempts + 1):
        try:
            return mysql.connector.connect(**config)
        except (mysql.connector.Error, IOError) as err:
            if attempt == attempts:
                logger.error("Falha ao conectar, encerrando conexão: %s", err)
                raise

            wait = delay * 2 ** (attempt - 1)
            logger.info(
                "Falha na conexão: %s. Tentando novamente (%d/%d) em %.1f...",
                err,
                attempt,
                attempts,
                wait,
            )
            time.sleep(wait)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    cnx = connect()
    logger.info("Conectado ao MySQL versão %s", cnx.server_info)
    cnx.close()
