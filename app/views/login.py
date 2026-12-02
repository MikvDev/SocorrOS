
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from app.models.database import autenticar_usuario


def mostrar_tela_login(window):

    for widget in window.winfo_children():
        widget.destroy()

    def abrir_cadastro():
        from app.views.cadastroUsuario import mostrar_tela_cadastro_usuario
        mostrar_tela_cadastro_usuario(window, voltar_login)

    def voltar_login():
        mostrar_tela_login(window)

    def realizar_login():
        email = inputEmail.get().strip().lower()
        senha = inputSenha.get()

        if not email or not senha:
            messagebox.showwarning(
                "Atenção",
                "Preencha o e-mail e a senha."
            )
            return

        try:
            usuario = autenticar_usuario(email, senha)

            if usuario is None:
                messagebox.showerror(
                    "Falha no login",
                    "E-mail ou senha incorretos."
                )
                inputSenha.delete(0, "end")
                inputSenha.focus()
                return

            messagebox.showinfo(
                "Login realizado",
                f"Bem-vindo(a), {usuario['nome']}!"
            )

            if usuario["cargo"] == "funcionario":
                from app.views.cadastroOS import mostrar_tela_cadastro
                mostrar_tela_cadastro(window)

            elif usuario["cargo"] == "cliente":
             from app.views.areaCliente import mostrar_area_cliente
             mostrar_area_cliente(window, usuario)

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                f"Não foi possível realizar o login:\n{erro}"
            )

    # Ícones
    window.icone_usuario = tk.PhotoImage(
        file="app/assets/user-round.png"
    )
    window.icon_email = tk.PhotoImage(
        file="app/assets/mail.png"
    )
    window.icon_pwd = tk.PhotoImage(
        file="app/assets/lock-keyhole.png",
        
    )

    # Frames
    ctnPrincipal = ctk.CTkFrame(
        window,
        corner_radius=10,
        fg_color="transparent"
    )

    ctnFormulario = ctk.CTkFrame(
        ctnPrincipal,
        corner_radius=10,
        fg_color='transparent'
    )

    ctnBotoes = ctk.CTkFrame(
        ctnPrincipal,
        fg_color="transparent"
    )

    # Títulos
    titulo = ctk.CTkLabel(
        ctnPrincipal,
        text="Bem-vindo ao SocorrOS",
        font=("Plus Jakarta Sans", 22, "bold")
    )

    subtitulo = ctk.CTkLabel(
        ctnPrincipal,
        text="Entre com suas credenciais para continuar.",
        font=("DM Sans", 13)
    )

    # Labels
    lblEmail = ctk.CTkLabel(
        ctnFormulario,
        text="  E-mail",
        font=("DM Sans", 13, "bold"),
        compound="left",
        image=window.icon_email
    )

    lblSenha = ctk.CTkLabel(
        ctnFormulario,
        text="  Senha",
        font=("DM Sans", 13, "bold"),
        compound="left",
        image=window.icon_pwd,
        
    )

    # Inputs
    inputEmail = ctk.CTkEntry(
        ctnFormulario,
        height=40,
        placeholder_text="Digite seu e-mail"
    )

    inputSenha = ctk.CTkEntry(
        ctnFormulario,
        height=40,
        placeholder_text="Digite sua senha",
        show="*"
    )

    # Botões
    btnEntrar = ctk.CTkButton(
        ctnBotoes,
        text="Entrar",
        height=40,
        font=("Plus Jakarta Sans", 12, "bold"),
        command=realizar_login
    )

    btnCadastrar = ctk.CTkButton(
        ctnBotoes,
        text="Criar conta",
        height=40,
        font=("Plus Jakarta Sans", 12, "bold"),
        fg_color="gray",
        hover_color="gray35",
        command=abrir_cadastro
    )
    
    # Posicionamento
    ctnPrincipal.pack(
        fill="both",
        expand=True,
        padx=45,
        pady=75
    )

    titulo.pack(anchor="center", pady=(15, 5))
    subtitulo.pack(anchor="center", pady=(0, 25))

    ctnFormulario.pack(fill="x", pady=5)
    ctnFormulario.grid_columnconfigure(0, weight=1)

    lblEmail.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 5))
    inputEmail.grid(row=1, column=0, sticky="ew", padx=5, pady=(0, 20))

    lblSenha.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 5))
    inputSenha.grid(row=3, column=0, sticky="ew", padx=5, pady=(0, 20))

    ctnBotoes.pack(fill="x", pady=20)
    ctnBotoes.grid_columnconfigure((0, 1), weight=1)

    btnEntrar.grid(row=0, column=0, sticky="ew", padx=(0, 20))
    btnCadastrar.grid(row=0, column=1, sticky="ew", padx=(20, 0))

    inputEmail.focus()
