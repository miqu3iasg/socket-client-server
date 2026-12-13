import threading
from tkinter import messagebox
from typing import Any

import customtkinter as ctk

try:
    from client.client import ClienteBarbearia
    from client.tela import TelaAgendamentos
except ImportError:
    from tela import TelaAgendamentos

    from client import ClienteBarbearia

IP_PADRAO = "127.0.0.1"
PORTA_PADRAO = "5000"


class TelaCliente:
    def __init__(self) -> None:
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("green")

        self.app = ctk.CTk()
        self.app.title("Barbearia - Área do Cliente")
        self.app.geometry("500x420")
        self.app.resizable(False, False)
        self.cliente = ClienteBarbearia()

        self.criar_componentes()
        self.app.protocol("WM_DELETE_WINDOW", self.fechar)

    def criar_componentes(self) -> None:
        ctk.CTkLabel(self.app, text="Barbearia", font=("Arial", 30, "bold")).pack(
            pady=(35, 5)
        )
        ctk.CTkLabel(self.app, text="Área do Cliente", font=("Arial", 18)).pack(
            pady=(0, 15)
        )
        ctk.CTkLabel(
            self.app,
            text="Informe os dados do servidor para conectar:",
            font=("Arial", 13),
        ).pack(pady=(0, 10))

        self.campo_ip = ctk.CTkEntry(
            self.app, placeholder_text="Digite o IP do servidor", width=300
        )
        self.campo_ip.pack(pady=8)
        self.campo_ip.insert(0, IP_PADRAO)

        self.campo_porta = ctk.CTkEntry(
            self.app, placeholder_text="Digite a porta", width=300
        )
        self.campo_porta.pack(pady=8)
        self.campo_porta.insert(0, PORTA_PADRAO)

        self.botao = ctk.CTkButton(
            self.app, text="Conectar", command=self.conectar, width=300
        )
        self.botao.pack(pady=20)

    def ip_valido(self, ip: str) -> bool:
        if ip == "localhost":
            return True
        partes = ip.split(".")
        if len(partes) != 4:
            return False
        for parte in partes:
            if not parte.isdigit() or not 0 <= int(parte) <= 255:
                return False
        return True

    def conectar(self) -> None:
        ip = self.campo_ip.get().strip() or IP_PADRAO
        porta = self.campo_porta.get().strip() or PORTA_PADRAO

        if not self.ip_valido(ip):
            messagebox.showerror("Erro", "Digite um IP válido.")
            return

        if not porta.isdigit() or not 1 <= int(porta) <= 65535:
            messagebox.showerror("Erro", "Digite uma porta válida (1 a 65535).")
            return

        self.botao.configure(state="disabled", text="Conectando...")
        threading.Thread(
            target=self.tentar_conectar, args=(ip, int(porta)), daemon=True
        ).start()

    def tentar_conectar(self, ip: str, porta: int) -> None:
        try:
            resposta = self.cliente.conectar(ip, porta)
        except Exception as erro:
            resposta = {
                "status": "erro",
                "mensagem": "Não foi possível conectar: " + str(erro),
            }

        self.app.after(0, self.mostrar_resultado, resposta)

    def mostrar_resultado(self, resposta: dict[str, Any]) -> None:
        self.botao.configure(text="Conectar", state="normal")

        if resposta.get("status") == "ok":
            self.app.withdraw()
            TelaAgendamentos(self.app, self.cliente)
        else:
            messagebox.showerror("Erro", resposta.get("mensagem", "Falha na conexão."))

    def fechar(self) -> None:
        try:
            self.cliente.desconectar()
        except Exception:
            pass
        self.app.destroy()


def main() -> None:
    tela = TelaCliente()
    tela.app.mainloop()


if __name__ == "__main__":
    main()
