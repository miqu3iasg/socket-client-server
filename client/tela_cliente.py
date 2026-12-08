import customtkinter as ctk
from tkinter import messagebox
from client import ClienteBarbearia
#Configuração.aparencia
ctk.set_appearance_mode('ligth')
ctk.set_default_color_theme("green")
#Criação.da.janela.principal
app = ctk.CTk()
app.title('Barbearia - Área do Cliente')
app.geometry('800x550')

cliente = ClienteBarbearia()

def conectar():
    ip = campo_ip.get().strip()
    porta = campo_porta.get().strip()

    if ip == "":
        ip = "127.0.0.1"

    if porta == "":
        porta = "5000"

        try:
            porta = int(porta)
        except ValueError:
            messagebox.showerror("Erro, Digite uma porta válida.")
            return

    resposta = cliente.conectar(ip, porta)

    if resposta["status"] == "ok":
        messagebox.showinfo("Sucesso", resposta["mensagem"])
        botao.configure(state="disabled")
    else:
        messagebox.showerror("Erro", resposta["mensagem"])


titulo = ctk.CTkLabel(

    app,
    text="Barbearia",
    font=("Arial", 30, "bold")
)
titulo.pack(pady=40)

subtitulo = ctk.CTkLabel(
    app,
    text="Área do Cliente",
    font=("Arial", 20)
)
subtitulo.pack(pady=10)

campo_ip = ctk.CTkEntry(
    app,
    placeholder_text="Digite o IP do servidor",
    width=300
)
campo_ip.pack(pady=10)
campo_ip.insert(0, "127.0.0.1")

campo_porta = ctk.CTkEntry(
    app,
    placeholder_text="Digite a porta",
    width=300
)
campo_porta.pack(pady=10)
campo_porta.insert(0, "5000")

botao = ctk.CTkButton(
    app,
    text="Conectar",
    command=conectar,
    width=300
)
botao.pack(pady=20)

def fechar():
    cliente.desconectar()
    app.destroy()


app.protocol("WM_DELETE_WINDOW", fechar)


app.mainloop()