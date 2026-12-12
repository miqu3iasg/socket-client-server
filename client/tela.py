import customtkinter as ctk

# Ajuste este import conforme a pasta onde o arquivo ficar no projeto.
# Se tela.py e client.py estiverem na mesma pasta, funciona assim:
from client import ClienteBarbearia

cliente = ClienteBarbearia()


# escreve a resposta do servidor na caixa de texto
def mostrar(resposta):
    texto = cliente.formatar_resposta(resposta)
    resultado.insert("end", texto + "\n\n")


def conectar():
    resposta = cliente.conectar(campo_ip.get(), campo_porta.get())
    mostrar(resposta)


def criar():
    resposta = cliente.criar(
        campo_cliente_id.get(),
        campo_barbeiro_id.get(),
        campo_servico_id.get(),
        campo_data.get(),
        campo_horario.get(),
        campo_pagamento.get(),
        campo_observacao.get(),
    )
    mostrar(resposta)


def listar():
    resposta = cliente.listar()
    mostrar(resposta)


def atualizar():
    resposta = cliente.atualizar(campo_id_atualizar.get(), campo_status.get())
    mostrar(resposta)


def remover():
    resposta = cliente.excluir(campo_id_remover.get())
    mostrar(resposta)


# janela
janela = ctk.CTk()
janela.title("Barbearia")
janela.geometry("520x820")

# IP e porta
texto_ip = ctk.CTkLabel(janela, text="IP")
texto_ip.pack()
campo_ip = ctk.CTkEntry(janela)
campo_ip.insert(0, "127.0.0.1")
campo_ip.pack()
texto_porta = ctk.CTkLabel(janela, text="Porta")
texto_porta.pack()
campo_porta = ctk.CTkEntry(janela)
campo_porta.pack()
botao_conectar = ctk.CTkButton(janela, text="Conectar", command=conectar)
botao_conectar.pack()

# abas
abas = ctk.CTkTabview(janela)
abas.pack()
aba_criar = abas.add("Criar")
aba_listar = abas.add("Listar")
aba_atualizar = abas.add("Atualizar")
aba_remover = abas.add("Remover")

# tela criar
texto_cliente_id = ctk.CTkLabel(aba_criar, text="ID do cliente")
texto_cliente_id.pack()
campo_cliente_id = ctk.CTkEntry(aba_criar)
campo_cliente_id.pack()

texto_barbeiro_id = ctk.CTkLabel(aba_criar, text="ID do barbeiro")
texto_barbeiro_id.pack()
campo_barbeiro_id = ctk.CTkEntry(aba_criar)
campo_barbeiro_id.pack()

texto_servico_id = ctk.CTkLabel(aba_criar, text="ID do serviço")
texto_servico_id.pack()
campo_servico_id = ctk.CTkEntry(aba_criar)
campo_servico_id.pack()

texto_data = ctk.CTkLabel(aba_criar, text="Data (AAAA-MM-DD ou DD/MM/AAAA)")
texto_data.pack()
campo_data = ctk.CTkEntry(aba_criar)
campo_data.pack()

texto_horario = ctk.CTkLabel(aba_criar, text="Horário (HH:MM)")
texto_horario.pack()
campo_horario = ctk.CTkEntry(aba_criar)
campo_horario.pack()

texto_pagamento = ctk.CTkLabel(aba_criar, text="Pagamento (APOS_CORTE ou PIX_ONLINE)")
texto_pagamento.pack()
campo_pagamento = ctk.CTkEntry(aba_criar)
campo_pagamento.pack()

texto_observacao = ctk.CTkLabel(aba_criar, text="Observação (opcional)")
texto_observacao.pack()
campo_observacao = ctk.CTkEntry(aba_criar)
campo_observacao.pack()

botao_criar = ctk.CTkButton(aba_criar, text="Criar", command=criar)
botao_criar.pack()

# tela listar
botao_listar = ctk.CTkButton(aba_listar, text="Listar", command=listar)
botao_listar.pack()

# tela atualizar
texto_id_atualizar = ctk.CTkLabel(aba_atualizar, text="ID do agendamento")
texto_id_atualizar.pack()
campo_id_atualizar = ctk.CTkEntry(aba_atualizar)
campo_id_atualizar.pack()

texto_status = ctk.CTkLabel(aba_atualizar, text="Novo status (AGENDADO ou ATENDIDO)")
texto_status.pack()
campo_status = ctk.CTkEntry(aba_atualizar)
campo_status.pack()

botao_atualizar = ctk.CTkButton(aba_atualizar, text="Atualizar", command=atualizar)
botao_atualizar.pack()

# tela remover
texto_id_remover = ctk.CTkLabel(aba_remover, text="ID do agendamento")
texto_id_remover.pack()
campo_id_remover = ctk.CTkEntry(aba_remover)
campo_id_remover.pack()

botao_remover = ctk.CTkButton(aba_remover, text="Remover", command=remover)
botao_remover.pack()

# area de exibicao
resultado = ctk.CTkTextbox(janela, width=480, height=180)
resultado.pack()

janela.mainloop()