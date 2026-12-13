import threading
from tkinter import messagebox
from typing import Any

import customtkinter as ctk

try:
    from client.client import ClienteBarbearia
except ImportError:
    from client import ClienteBarbearia


class TelaAgendamentos:
    def __init__(
        self,
        master: ctk.CTk | None = None,
        cliente: ClienteBarbearia | None = None,
    ) -> None:
        self.master = master
        self.cliente = cliente if cliente is not None else ClienteBarbearia()

        if master is not None:
            self.janela = ctk.CTkToplevel(master)
        else:
            ctk.set_appearance_mode("Light")
            ctk.set_default_color_theme("green")
            self.janela = ctk.CTk()

        self.janela.title("Barbearia - Agendamentos")
        self.janela.geometry("580x700")
        self.janela.minsize(540, 640)

        self.criar_componentes()
        self.atualizar_status_conexao()
        self.janela.protocol("WM_DELETE_WINDOW", self.fechar)

    def criar_componentes(self) -> None:
        topo = ctk.CTkFrame(self.janela, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(14, 6))

        bloco_titulo = ctk.CTkFrame(topo, fg_color="transparent")
        bloco_titulo.pack(side="left")

        ctk.CTkLabel(
            bloco_titulo, text="Gerenciar Agendamentos", font=("Arial", 20, "bold")
        ).pack(anchor="w")

        self.label_status = ctk.CTkLabel(
            bloco_titulo,
            text="Status: Conectado",
            text_color="#15803d",
            font=("Arial", 12, "bold"),
        )
        self.label_status.pack(anchor="w")

        ctk.CTkButton(
            topo,
            text="Desconectar",
            width=110,
            fg_color="#dc2626",
            hover_color="#b91c1c",
            command=self.fechar,
        ).pack(side="right")

        self.abas = ctk.CTkTabview(self.janela)
        self.abas.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        aba_criar = self.abas.add("Criar")
        aba_listar = self.abas.add("Listar")
        aba_atualizar = self.abas.add("Atualizar")
        aba_remover = self.abas.add("Remover")

        self._montar_aba_criar(aba_criar)
        self._montar_aba_listar(aba_listar)
        self._montar_aba_atualizar(aba_atualizar)
        self._montar_aba_remover(aba_remover)

        rodape = ctk.CTkFrame(self.janela, fg_color="transparent")
        rodape.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        cabecalho_res = ctk.CTkFrame(rodape, fg_color="transparent")
        cabecalho_res.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(
            cabecalho_res, text="Respostas do Servidor", font=("Arial", 13, "bold")
        ).pack(side="left")

        ctk.CTkButton(
            cabecalho_res,
            text="Limpar",
            width=70,
            height=24,
            fg_color="#6b7280",
            hover_color="#4b5563",
            command=self.limpar_resultado,
        ).pack(side="right")

        self.resultado = ctk.CTkTextbox(rodape, height=160)
        self.resultado.pack(fill="both", expand=True)

    def _montar_aba_criar(self, aba: ctk.CTkFrame) -> None:
        aba.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(aba, text="ID do cliente:").grid(
            row=0, column=0, sticky="w", padx=(12, 10), pady=5
        )
        self.campo_cliente_id = ctk.CTkEntry(aba, placeholder_text="Ex: 1")
        self.campo_cliente_id.grid(row=0, column=1, sticky="ew", padx=(0, 6), pady=5)

        ctk.CTkButton(
            aba,
            text="Ver Clientes",
            width=105,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            command=self.listar_clientes,
        ).grid(row=0, column=2, padx=(0, 12), pady=5)

        campos = [
            ("ID do barbeiro:", "Ex: 1 (1 a 4)", "campo_barbeiro_id"),
            ("ID do serviço:", "Ex: 1 (1 a 12)", "campo_servico_id"),
            ("Data:", "AAAA-MM-DD ou DD/MM/AAAA", "campo_data"),
            ("Horário:", "HH:MM (ex: 14:30)", "campo_horario"),
            ("Observação:", "Opcional", "campo_observacao"),
        ]

        for linha, (rotulo, placeholder, atributo) in enumerate(campos, start=1):
            ctk.CTkLabel(aba, text=rotulo).grid(
                row=linha, column=0, sticky="w", padx=(12, 10), pady=5
            )
            entrada = ctk.CTkEntry(aba, placeholder_text=placeholder)
            entrada.grid(
                row=linha, column=1, columnspan=2, sticky="ew", padx=(0, 12), pady=5
            )
            setattr(self, atributo, entrada)

        ctk.CTkLabel(aba, text="Pagamento:").grid(
            row=6, column=0, sticky="w", padx=(12, 10), pady=5
        )
        self.campo_pagamento = ctk.CTkOptionMenu(
            aba, values=["APOS_CORTE", "PIX_ONLINE"]
        )
        self.campo_pagamento.grid(
            row=6, column=1, columnspan=2, sticky="ew", padx=(0, 12), pady=5
        )

        ctk.CTkButton(aba, text="Criar", command=self.criar, width=180).grid(
            row=7, column=0, columnspan=3, pady=(12, 6)
        )

    def _montar_aba_listar(self, aba: ctk.CTkFrame) -> None:
        ctk.CTkLabel(
            aba,
            text="Consulte os clientes cadastrados ou os agendamentos de um cliente.",
            font=("Arial", 13),
        ).pack(pady=(22, 10))

        ctk.CTkLabel(aba, text="ID do cliente:").pack(pady=(6, 2))
        self.campo_cliente_id_listar = ctk.CTkEntry(
            aba, placeholder_text="Ex: 1", width=220
        )
        self.campo_cliente_id_listar.pack(pady=(0, 14))

        linha_botoes = ctk.CTkFrame(aba, fg_color="transparent")
        linha_botoes.pack(pady=4)

        ctk.CTkButton(
            linha_botoes,
            text="Listar Agendamentos",
            command=self.listar,
            width=175,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            linha_botoes,
            text="Listar Clientes",
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            command=self.listar_clientes,
            width=155,
        ).pack(side="left", padx=6)

    def _montar_aba_atualizar(self, aba: ctk.CTkFrame) -> None:
        aba.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(aba, text="ID do agendamento:").grid(
            row=0, column=0, sticky="w", padx=(12, 10), pady=(20, 8)
        )
        self.campo_id_atualizar = ctk.CTkEntry(aba, placeholder_text="Ex: 1")
        self.campo_id_atualizar.grid(
            row=0, column=1, sticky="ew", padx=(0, 12), pady=(20, 8)
        )

        ctk.CTkLabel(aba, text="Novo status:").grid(
            row=1, column=0, sticky="w", padx=(12, 10), pady=8
        )
        self.campo_status = ctk.CTkOptionMenu(aba, values=["AGENDADO", "ATENDIDO"])
        self.campo_status.grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=8)

        ctk.CTkButton(aba, text="Atualizar", command=self.atualizar, width=180).grid(
            row=2, column=0, columnspan=2, pady=(18, 6)
        )

    def _montar_aba_remover(self, aba: ctk.CTkFrame) -> None:
        aba.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(aba, text="ID do agendamento:").grid(
            row=0, column=0, sticky="w", padx=(12, 10), pady=(25, 10)
        )
        self.campo_id_remover = ctk.CTkEntry(aba, placeholder_text="Ex: 1")
        self.campo_id_remover.grid(
            row=0, column=1, sticky="ew", padx=(0, 12), pady=(25, 10)
        )

        ctk.CTkButton(
            aba,
            text="Remover",
            fg_color="#dc2626",
            hover_color="#b91c1c",
            command=self.remover,
            width=180,
        ).grid(row=1, column=0, columnspan=2, pady=(16, 6))

    def atualizar_status_conexao(self) -> bool:
        ativo = self.cliente.sock is not None
        if ativo:
            self.label_status.configure(text="Status: Conectado", text_color="#15803d")
        else:
            self.label_status.configure(
                text="Status: Desconectado", text_color="#b91c1c"
            )
        return ativo

    def mostrar(self, resposta: dict[str, Any]) -> None:
        texto = self.cliente.formatar_resposta(resposta)
        self.resultado.insert("end", texto + "\n\n")
        self.resultado.see("end")

        if not self.atualizar_status_conexao() and self.master is not None:
            messagebox.showwarning(
                "Conexão encerrada",
                "A conexão com o servidor foi perdida. Conecte-se novamente.",
            )
            self.fechar()

    def limpar_resultado(self) -> None:
        self.resultado.delete("1.0", "end")

    def _executar(self, func: Any, *args: Any) -> None:
        def tarefa() -> None:
            resposta = func(*args)
            self.janela.after(0, self.mostrar, resposta)

        threading.Thread(target=tarefa, daemon=True).start()

    def criar(self) -> None:
        self._executar(
            self.cliente.criar,
            self.campo_cliente_id.get(),
            self.campo_barbeiro_id.get(),
            self.campo_servico_id.get(),
            self.campo_data.get(),
            self.campo_horario.get(),
            self.campo_pagamento.get(),
            self.campo_observacao.get(),
        )

    def listar(self) -> None:
        self._executar(self.cliente.listar, self.campo_cliente_id_listar.get())

    def listar_clientes(self) -> None:
        self._executar(self.cliente.listar_clientes)

    def atualizar(self) -> None:
        self._executar(
            self.cliente.atualizar,
            self.campo_id_atualizar.get(),
            self.campo_status.get(),
        )

    def remover(self) -> None:
        self._executar(
            self.cliente.excluir,
            self.campo_id_remover.get(),
        )

    def fechar(self) -> None:
        try:
            self.cliente.desconectar()
        except Exception:
            pass
        self.janela.destroy()
        if self.master is not None:
            self.master.deiconify()


def main() -> None:
    tela = TelaAgendamentos()
    tela.janela.mainloop()


if __name__ == "__main__":
    main()
