import json
import logging
import socket
from datetime import datetime
from typing import Any, TextIO

logger = logging.getLogger(__name__)

PAGAMENTOS_VALIDOS = ("APOS_CORTE", "PIX_ONLINE")
STATUS_VALIDOS = ("AGENDADO", "ATENDIDO")


class ClienteBarbearia:
    def __init__(self) -> None:
        self.sock: socket.socket | None = None
        self.leitor: TextIO | None = None
        self.host: str | None = None
        self.port: int | None = None

    def conectar(self, host: str, port: int | str) -> dict[str, Any]:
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
            self.host = ip
            self.port = porta_int
            logger.info("Conectado ao servidor em %s:%s", ip, porta_int)
            return {"status": "ok", "mensagem": f"Conectado a {ip}:{porta_int}"}

        except (TimeoutError, ConnectionRefusedError, OSError) as exc:
            logger.warning("Falha ao conectar em %s:%s - %s", ip, porta_int, exc)
            self._limpar_socket()
            return {
                "status": "erro",
                "mensagem": "Servidor desligado ou inacessível. Verifique o IP e a porta.",
            }

    def _limpar_socket(self) -> None:
        if self.leitor:
            try:
                self.leitor.close()
            except OSError:
                pass
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None
        self.leitor = None

    def _reconectar(self) -> bool:
        if not self.host or not self.port:
            return False
        resposta = self.conectar(self.host, self.port)
        return resposta.get("status") == "ok"

    def _enviar_uma_vez(self, mensagem: str) -> tuple[dict[str, Any] | None, bool]:
        if not self.sock or not self.leitor:
            return None, True

        try:
            self.sock.sendall(mensagem.encode("utf-8"))
            linha = self.leitor.readline()
            if not linha:
                self._limpar_socket()
                return None, True
            return json.loads(linha), False
        except (TimeoutError, ConnectionResetError, BrokenPipeError, OSError) as exc:
            logger.error("Erro de comunicação TCP: %s", exc)
            self._limpar_socket()
            return None, True
        except json.JSONDecodeError as exc:
            logger.error("Resposta JSON inválida do servidor: %s", exc)
            return {
                "status": "erro",
                "mensagem": "Resposta inválida recebida do servidor.",
            }, False

    def _enviar_requisicao(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.sock or not self.leitor:
            return {"status": "erro", "mensagem": "Conecte-se ao servidor primeiro."}

        mensagem = json.dumps(payload, ensure_ascii=False) + "\n"
        resposta, caiu = self._enviar_uma_vez(mensagem)

        if caiu and self._reconectar():
            resposta, caiu = self._enviar_uma_vez(mensagem)

        if caiu or resposta is None:
            return {"status": "erro", "mensagem": "Conexão perdida com o servidor."}

        return resposta

    def _validar_id(
        self, valor: int | str, nome_campo: str = "ID"
    ) -> tuple[int | None, str | None]:
        try:
            id_int = int(str(valor).strip())
            if id_int <= 0:
                return None, f"O campo '{nome_campo}' deve ser maior que zero."
            return id_int, None
        except ValueError:
            return None, f"Informe um número inteiro válido para '{nome_campo}'."

    def _normalizar_data(self, data_str: str) -> tuple[str | None, str | None]:
        texto = str(data_str).strip()
        if not texto:
            return None, "O campo 'data_agendamento' não pode ficar vazio."

        for formato in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                data_obj = datetime.strptime(texto, formato)
                return data_obj.strftime("%Y-%m-%d"), None
            except ValueError:
                continue

        return None, "Data inválida. Use AAAA-MM-DD ou DD/MM/AAAA."

    def _normalizar_horario(self, horario_str: str) -> tuple[str | None, str | None]:
        texto = str(horario_str).strip()
        if not texto:
            return None, "O campo 'horario' não pode ficar vazio."

        for formato in ("%H:%M", "%H:%M:%S"):
            try:
                hora_obj = datetime.strptime(texto, formato)
                return hora_obj.strftime("%H:%M"), None
            except ValueError:
                continue

        return None, "Horário inválido. Use o formato HH:MM (ex: 14:30)."

    def listar(self, cliente_id: int | str) -> dict[str, Any]:
        c_id, erro_c = self._validar_id(cliente_id, "cliente_id")
        if erro_c or c_id is None:
            return {"status": "erro", "mensagem": erro_c or "cliente_id inválido."}
        return self._enviar_requisicao(
            {"acao": "listar", "dados": {"cliente_id": c_id}}
        )

    def listar_clientes(self) -> dict[str, Any]:
        return self._enviar_requisicao({"acao": "listar_clientes"})

    def criar(
        self,
        cliente_id: int | str,
        barbeiro_id: int | str,
        servico_id: int | str,
        data_agendamento: str,
        horario: str,
        pagamento: str,
        observacao: str | None = None,
    ) -> dict[str, Any]:
        c_id, erro_c = self._validar_id(cliente_id, "cliente_id")
        if erro_c or c_id is None:
            return {"status": "erro", "mensagem": erro_c or "cliente_id inválido."}

        b_id, erro_b = self._validar_id(barbeiro_id, "barbeiro_id")
        if erro_b or b_id is None:
            return {"status": "erro", "mensagem": erro_b or "barbeiro_id inválido."}

        s_id, erro_s = self._validar_id(servico_id, "servico_id")
        if erro_s or s_id is None:
            return {"status": "erro", "mensagem": erro_s or "servico_id inválido."}

        data_iso, erro_data = self._normalizar_data(data_agendamento)
        if erro_data or data_iso is None:
            return {"status": "erro", "mensagem": erro_data or "Data inválida."}

        hora_fmt, erro_hora = self._normalizar_horario(horario)
        if erro_hora or hora_fmt is None:
            return {"status": "erro", "mensagem": erro_hora or "Horário inválido."}

        pag_norm = str(pagamento).strip().upper()
        if pag_norm not in PAGAMENTOS_VALIDOS:
            return {
                "status": "erro",
                "mensagem": "Pagamento inválido. Use 'APOS_CORTE' ou 'PIX_ONLINE'.",
            }

        obs_limpa = str(observacao).strip() if observacao is not None else ""
        dados: dict[str, Any] = {
            "cliente_id": c_id,
            "barbeiro_id": b_id,
            "servico_id": s_id,
            "data_agendamento": data_iso,
            "horario": hora_fmt,
            "pagamento": pag_norm,
            "observacao": obs_limpa if obs_limpa else None,
        }
        return self._enviar_requisicao({"acao": "criar", "dados": dados})

    def atualizar(self, id_agendamento: int | str, status: str) -> dict[str, Any]:
        id_int, erro_id = self._validar_id(id_agendamento, "id")
        if erro_id or id_int is None:
            return {"status": "erro", "mensagem": erro_id or "ID inválido."}

        status_norm = str(status).strip().upper()
        if status_norm not in STATUS_VALIDOS:
            return {
                "status": "erro",
                "mensagem": "Status inválido. Use 'AGENDADO' ou 'ATENDIDO'.",
            }

        return self._enviar_requisicao(
            {"acao": "atualizar", "id": id_int, "dados": {"status": status_norm}}
        )

    def excluir(self, id_agendamento: int | str) -> dict[str, Any]:
        id_int, erro_id = self._validar_id(id_agendamento, "id")
        if erro_id or id_int is None:
            return {"status": "erro", "mensagem": erro_id or "ID inválido."}
        return self._enviar_requisicao({"acao": "excluir", "id": id_int})

    def desconectar(self) -> None:
        if self.sock:
            try:
                self.sock.sendall((json.dumps({"acao": "sair"}) + "\n").encode("utf-8"))
            except OSError:
                pass
            logger.info("Conexão encerrada pelo cliente")
        self._limpar_socket()

    @staticmethod
    def formatar_resposta(resposta: dict[str, Any]) -> str:
        if resposta.get("status") == "erro":
            return f"[ERRO] {resposta.get('mensagem', 'Falha desconhecida.')}"

        dados = resposta.get("dados")
        if isinstance(dados, list):
            if not dados:
                return "Nenhum registro encontrado."
            linhas: list[str] = []
            for item in dados:
                if "nome" in item and "data_agendamento" not in item:
                    linhas.append(f"ID: {item.get('id')} | Nome: {item.get('nome')}")
                    continue

                reg_id = item.get("id") or item.get("agendamento_id")
                cliente = item.get("cliente") or f"Cliente #{item.get('cliente_id')}"
                barbeiro = (
                    item.get("barbeiro") or f"Barbeiro #{item.get('barbeiro_id')}"
                )
                servico = item.get("servico") or f"Serviço #{item.get('servico_id')}"
                data_ag = item.get("data_agendamento", "")
                hora_ag = item.get("horario", "")
                status = item.get("status", "")
                pag = item.get("pagamento")

                linha = (
                    f"ID: {reg_id} | {cliente} | {servico} | {barbeiro} | "
                    f"{data_ag} às {hora_ag}"
                )
                if pag:
                    linha += f" | Pagamento: {pag}"
                if status:
                    linha += f" | Status: {status}"
                linhas.append(linha)
            return "\n".join(linhas)

        if isinstance(dados, dict):
            return f"[OK] Operação concluída: {dados}"

        return f"[OK] {resposta.get('mensagem', 'Operação concluída com sucesso.')}"
