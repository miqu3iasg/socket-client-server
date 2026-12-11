import threading
import customtkinter as ctk
from tkinter import messagebox
from client import ClienteBarbearia

# Valores padrão
IP_PADRAO = "127.0.0.1"
PORTA_PADRAO = "5000"


class TelaCliente:
    def __init__(self):
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("green")

        self.app = ctk.CTk()
        self.app.title("Barbearia - Área do Cliente")
        self.app.geometry("800x550")
        self.cliente = ClienteBarbearia()

        self.criar_componentes()
        self.app.protocol("WM_DELETE_WINDOW", self.fechar)

    # ---------- Componentes da tela ----------
    def criar_componentes(self):
        ctk.CTkLabel(self.app, text="Barbearia", font=("Arial", 30, "bold")).pack(pady=40)
        ctk.CTkLabel(self.app, text="Área do Cliente", font=("Arial", 20)).pack(pady=10)
        ctk.CTkLabel(self.app, text="Preencha os campos abaixo:", font=("Arial", 13)).pack(pady=10)

        self.campo_ip = ctk.CTkEntry(self.app, placeholder_text="Digite o IP do servidor", width=300)
        self.campo_ip.pack(pady=10)
        self.campo_ip.insert(0, IP_PADRAO)

        self.campo_porta = ctk.CTkEntry(self.app, placeholder_text="Digite a porta", width=300)
        self.campo_porta.pack(pady=10)
        self.campo_porta.insert(0, PORTA_PADRAO)

        self.botao = ctk.CTkButton(self.app, text="Conectar", command=self.conectar, width=300)
        self.botao.pack(pady=20)

    # ---------- Comportamento da interface ----------
    def ip_valido(self, ip):
        # Um IP tem 4 números separados por ponto, de 0 a 255
        partes = ip.split(".")
        if len(partes) != 4:
            return False
        for parte in partes:
            if not parte.isdigit() or int(parte) > 255:
                return False
        return True

    def conectar(self):
        ip = self.campo_ip.get().strip() or IP_PADRAO
        porta = self.campo_porta.get().strip() or PORTA_PADRAO

        if not self.ip_valido(ip):
            messagebox.showerror("Erro", "Digite um IP válido.")
            return

        # Só converte se forem números, e confere o intervalo
        if not porta.isdigit() or not 1 <= int(porta) <= 65535:
            messagebox.showerror("Erro", "Digite uma porta válida (1 a 65535).")
            return

        # Desabilita o botão e conecta em outra thread para a janela não travar
        self.botao.configure(state="disabled", text="Conectando...")
        threading.Thread(target=self.tentar_conectar, args=(ip, int(porta)), daemon=True).start()

    def tentar_conectar(self, ip, porta):
        # Roda na thread: não mexe na interface direto
        try:
            resposta = self.cliente.conectar(ip, porta)
        except Exception as erro:
            resposta = {"status": "erro", "mensagem": "Não foi possível conectar: " + str(erro)}

        # Pede para a janela principal mostrar o resultado
        self.app.after(0, self.mostrar_resultado, resposta)

    def mostrar_resultado(self, resposta):
        self.botao.configure(text="Conectar")

        if resposta["status"] == "ok":
            messagebox.showinfo("Sucesso", resposta["mensagem"])
        else:
            messagebox.showerror("Erro", resposta["mensagem"])
            self.botao.configure(state="normal")

    def fechar(self):
        # Se desconectar der erro, ignora e fecha a janela mesmo assim
        try:
            self.cliente.desconectar()
        except Exception:
            pass
        self.app.destroy()


def main():
    tela = TelaCliente()
    tela.app.mainloop()


if __name__ == "__main__":
    main()  