import json
import logging
import socket
from typing import Any, TextIO

logger = logging.getLogger(__name__)


class ClienteBarbearia:
    """Gerencia a comunicação TCP e o protocolo JSON do cliente da barbearia."""

    def __init__(self) -> None:
        """Inicializa o cliente sem conexão ativa."""
        self.sock: socket.socket | None = None
        self.leitor: TextIO | None = None

    def conectar(self, host: str, port: int | str) -> dict[str, Any]:
        """Estabelece conexão TCP com o servidor.

        Args:
            host: Endereço IP do servidor.
            port: Porta TCP em que o servidor está escutando.

        Returns:
            Dicionário com status ('ok' ou 'erro') e mensagem descritiva.
        """
        ip = str(host).strip()
        if not ip:
            return {"status": "erro", "mensagem": "Informe o IP do servidor."}

        try:
            porta_int = int(str(port).strip())
            if not (1 <= porta_int <= 65535):
                return {
                    "status": "erro",
                    "mensagem": "A porta deve estar entre 1 e 65535.",
                }
        except ValueError:
            return {
                "status": "erro",
                "mensagem": "A porta precisa ser um número válido.",
            }

        try:
            self.desconectar()
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(5.0)
            self.sock.connect((ip, porta_int))
            self.leitor = self.sock.makefile("r", encoding="utf-8")
            logger.info("Conectado ao servidor em %s:%s", ip, porta_int)
            return {"status": "ok", "mensagem": f"Conectado a {ip}:{porta_int}"}

        except (TimeoutError, ConnectionRefusedError, OSError) as exc:
            logger.warning("Falha ao conectar em %s:%s - %s", ip, porta_int, exc)
            self.sock = None
            self.leitor = None
            return {
                "status": "erro",
                "mensagem": "Servidor desligado ou inacessível. Verifique o IP e a porta.",
            }

    def _enviar_requisicao(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Serializa o pedido em JSON (uma linha) e aguarda a resposta do servidor.

        Args:
            payload: Dicionário contendo a ação e os dados da operação.

        Returns:
            Dicionário decodificado da resposta JSON do servidor ou erro tratado.
        """
        if not self.sock or not self.leitor:
            return {"status": "erro", "mensagem": "Conecte-se ao servidor primeiro."}

        try:
            mensagem = json.dumps(payload, ensure_ascii=False) + "\n"
            self.sock.sendall(mensagem.encode("utf-8"))

            linha = self.leitor.readline()
            if not linha:
                self.desconectar()
                return {"status": "erro", "mensagem": "O servidor encerrou a conexão."}

            return json.loads(linha)

        except (TimeoutError, ConnectionResetError, BrokenPipeError, OSError) as exc:
            logger.error("Erro de comunicação TCP: %s", exc)
            self.desconectar()
            return {"status": "erro", "mensagem": "Conexão perdida com o servidor."}
        except json.JSONDecodeError as exc:
            logger.error("Resposta JSON inválida do servidor: %s", exc)
            return {
                "status": "erro",
                "mensagem": "Resposta inválida recebida do servidor.",
            }

    def _validar_agendamento(
        self, cliente: str, servico: str, data: str, hora: str
    ) -> tuple[dict[str, str] | None, str | None]:
        """Valida se os campos obrigatórios do agendamento foram preenchidos."""
        dados = {
            "cliente": str(cliente).strip(),
            "servico": str(servico).strip(),
            "data": str(data).strip(),
            "hora": str(hora).strip(),
        }
        for campo, valor in dados.items():
            if not valor:
                return None, f"O campo '{campo}' não pode ficar vazio."
        return dados, None

    def _validar_id(self, id_agendamento: int | str) -> tuple[int | None, str | None]:
        """Valida se o identificador numérico do registro é positivo."""
        try:
            id_int = int(str(id_agendamento).strip())
            if id_int <= 0:
                return None, "O ID deve ser um número maior que zero."
            return id_int, None
        except ValueError:
            return None, "Informe um ID numérico válido."

    def listar(self) -> dict[str, Any]:
        """Solicita a listagem de todos os agendamentos cadastrados."""
        return self._enviar_requisicao({"acao": "listar"})

    def criar(self, cliente: str, servico: str, data: str, hora: str) -> dict[str, Any]:
        """Envia solicitação para cadastrar um novo agendamento."""
        dados, erro = self._validar_agendamento(cliente, servico, data, hora)
        if erro or dados is None:
            return {"status": "erro", "mensagem": erro or "Dados inválidos."}
        return self._enviar_requisicao({"acao": "criar", "dados": dados})

    def atualizar(
        self,
        id_agendamento: int | str,
        cliente: str,
        servico: str,
        data: str,
        hora: str,
    ) -> dict[str, Any]:
        """Envia solicitação para atualizar um agendamento existente."""
        id_int, erro_id = self._validar_id(id_agendamento)
        if erro_id or id_int is None:
            return {"status": "erro", "mensagem": erro_id or "ID inválido."}

        dados, erro_dados = self._validar_agendamento(cliente, servico, data, hora)
        if erro_dados or dados is None:
            return {"status": "erro", "mensagem": erro_dados or "Dados inválidos."}

        return self._enviar_requisicao(
            {"acao": "atualizar", "id": id_int, "dados": dados}
        )

    def excluir(self, id_agendamento: int | str) -> dict[str, Any]:
        """Envia solicitação para excluir um agendamento pelo ID."""
        id_int, erro_id = self._validar_id(id_agendamento)
        if erro_id or id_int is None:
            return {"status": "erro", "mensagem": erro_id or "ID inválido."}
        return self._enviar_requisicao({"acao": "excluir", "id": id_int})

    def desconectar(self) -> None:
        """Notifica o encerramento ao servidor e fecha os recursos do socket."""
        if self.sock:
            try:
                self.sock.sendall((json.dumps({"acao": "sair"}) + "\n").encode("utf-8"))
            except OSError:
                pass
            try:
                if self.leitor:
                    self.leitor.close()
                self.sock.close()
            except OSError:
                pass
            logger.info("Conexão encerrada pelo cliente")
        self.sock = None
        self.leitor = None

    @staticmethod
    def formatar_resposta(resposta: dict[str, Any]) -> str:
        """Converte o dicionário de resposta do servidor em texto legível para a tela.

        Args:
            resposta: Dicionário retornado pelas operações do cliente.

        Returns:
            Texto formatado pronto para exibição na interface gráfica.
        """
        if resposta.get("status") == "erro":
            return f"[ERRO] {resposta.get('mensagem', 'Falha desconhecida.')}"

        dados = resposta.get("dados")
        if isinstance(dados, list):
            if not dados:
                return "Nenhum agendamento cadastrado."
            linhas = [
                f"ID: {item.get('id')} | Cliente: {item.get('cliente')} | "
                f"Serviço: {item.get('servico')} | {item.get('data')} às {item.get('hora')}"
                for item in dados
            ]
            return "\n".join(linhas)

        if isinstance(dados, dict):
            return f"[OK] Registro salvo: {dados}"

        return f"[OK] {resposta.get('mensagem', 'Operação concluída com sucesso.')}"
