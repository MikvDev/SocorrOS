
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from app.models.database import cadastrar_usuario, listar_clientes


def mostrar_tela_cadastro_usuario(window, voltar_login=None):

    for widget in window.winfo_children():
        widget.destroy()

    def limpar_campos():
        inputNome.delete(0, "end")
        inputEmail.delete(0, "end")
        inputSenha.delete(0, "end")
        inputConfirmarSenha.delete(0, "end")

    def realizar_cadastro():
        nome = inputNome.get().strip()
        email = inputEmail.get().strip().lower()
        senha = inputSenha.get()
        confirmar_senha = inputConfirmarSenha.get()

        if not nome or not email or not senha or not confirmar_senha:
            messagebox.showwarning(
                "Atenção",
                "Preencha todos os campos."
            )
            return

        if "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showwarning(
                "Atenção",
                "Digite um e-mail válido."
            )
            return

        if len(senha) < 8:
            messagebox.showwarning(
                "Atenção",
                "A senha deve possuir pelo menos 8 caracteres."
            )
            return

        if senha != confirmar_senha:
            messagebox.showwarning(
                "Atenção",
                "As senhas não coincidem."
            )
            inputConfirmarSenha.delete(0, "end")
            inputConfirmarSenha.focus()
            return

        try:
            sucesso = cadastrar_usuario(nome, email, senha)

            if sucesso:
                messagebox.showinfo(
                    "Cadastro realizado",
                    "Sua conta foi criada com sucesso!"
                )
                limpar_campos()

                if voltar_login:
                    voltar_login()

            else:
                messagebox.showwarning(
                    "Atenção",
                    "Não foi possível realizar o cadastro. "
                    "Verifique se o e-mail já está cadastrado."
                )

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                f"Ocorreu um erro ao cadastrar o usuário:\n{erro}"
            )

    def voltar():
        if voltar_login:
            voltar_login()
        else:
            messagebox.showinfo(
                "Navegação",
                "A tela de login ainda não foi conectada."
            )
    
    # Ícones
    window.icone_usuario = tk.PhotoImage(
        file="app/assets/user-round.png"
    )

    window.icone_voltar = tk.PhotoImage(
        file="app/assets/chevron-left.png"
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
        text="Criar conta",
        font=("Plus Jakarta Sans", 22, "bold")
    )

    subtitulo = ctk.CTkLabel(
        ctnPrincipal,
        text="Preencha os dados abaixo para se cadastrar.",
        font=("DM Sans", 13)
    )

    # Labels
    lblNome = ctk.CTkLabel(
        ctnFormulario,
        text="  Nome completo",
        font=("DM Sans", 13, "bold"),
        image=window.icone_usuario,
        compound="left"
    )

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
        
        image=window.icon_pwd,
        compound="left"
    )

    lblConfirmarSenha = ctk.CTkLabel(
        ctnFormulario,
        text="  Confirmar senha",
        font=("DM Sans", 13, "bold"),
        image=window.icon_pwd,
        compound="left"
    )

    # Inputs
    inputNome = ctk.CTkEntry(
        ctnFormulario,
        height=40,
        
        placeholder_text="Digite seu nome completo"
    )

    inputEmail = ctk.CTkEntry(
        ctnFormulario,
        height=40,
        placeholder_text="Digite seu e-mail",
        
    )

    inputSenha = ctk.CTkEntry(
        ctnFormulario,
        height=40,
        placeholder_text="Crie uma senha",
        show="*"
    )

    inputConfirmarSenha = ctk.CTkEntry(
        ctnFormulario,
        height=40,
        placeholder_text="Digite sua senha novamente",
        show="*"
    )

    # Botões
    btnCadastrar = ctk.CTkButton(
        ctnBotoes,
        text="Criar conta",
        height=40,
        font=("Plus Jakarta Sans", 12, "bold"),
        command=realizar_cadastro
    )

    btnLimpar = ctk.CTkButton(
        ctnBotoes,
        text="Limpar",
        height=40,
        font=("Plus Jakarta Sans", 12, "bold"),
        fg_color="gray",
        hover_color="gray35",
        command=limpar_campos
    )

    btnVoltar = ctk.CTkButton(
        ctnPrincipal,
        text="Voltar para o login",
        height=35,
        font=("DM Sans", 12, "bold"),
        image=window.icone_voltar,
        compound="left",
        fg_color="transparent",
        text_color=("gray20", "gray90"),
        hover_color=("gray85", "gray25"),
        command=voltar
    )

    # Posicionamento
    ctnPrincipal.pack(
        fill="both",
        expand=True,
        padx=45,
        pady=35
    )

    titulo.pack(anchor="center", pady=(15, 5))
    subtitulo.pack(anchor="center", pady=(0, 25))

    ctnFormulario.pack(fill="x", pady=5)
    ctnFormulario.grid_columnconfigure(0, weight=1)

    lblNome.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 5))
    inputNome.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 15))

    lblEmail.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 5))
    inputEmail.grid(row=3, column=0, sticky="ew", padx=4, pady=(0, 15))

    lblSenha.grid(row=4, column=0, sticky="w", padx=20, pady=(0, 5))
    inputSenha.grid(row=5, column=0, sticky="ew", padx=4, pady=(0, 15))

    lblConfirmarSenha.grid(row=6, column=0, sticky="w", padx=20, pady=(0, 5))
    inputConfirmarSenha.grid(row=7, column=0, sticky="ew", padx=4, pady=(0, 15))

    ctnBotoes.pack(fill="x", pady=20)
    ctnBotoes.grid_columnconfigure((0, 1), weight=1)

    btnCadastrar.grid(row=0, column=0, sticky="ew", padx=(0, 5))
    btnLimpar.grid(row=0, column=1, sticky="ew", padx=(5, 0))

    btnVoltar.pack(anchor="center", pady=10)

    inputNome.focus()
