import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from app.models.database import listar_os, buscar_os


def mostrar_tela_busca(window):

    for widget in window.winfo_children():
        widget.destroy()

    def voltar():
        from app.views.cadastroOS import mostrar_tela_cadastro
        mostrar_tela_cadastro(window)

    def exibir_os(os):
        texto_os = (
            f"OS-{os['numero']} | "
            f"Cliente: {os['cliente']} | "
            f"Equipamento: {os['equipamento']} | "
            f"Status: {os['situacao']}"
        )

        listaOS = ctk.CTkButton(
            listaResultado,
            text=texto_os,
            anchor="w",
            fg_color="transparent",
            text_color=("black", "white"),
            hover_color=("gray80", "gray25"),
            font=("DM Sans", 12, "bold"),
            image=icone_usuario,
            border_width=1,
            border_color=("gray70", "gray30"),
            command=lambda: messagebox.showinfo(
                "Ordem de Serviço",
                f"OS: {os['numero']}\n"
                f"Cliente: {os['cliente']}\n"
                f"Telefone: {os['telefone']}\n"
                f"Equipamento: {os['equipamento']}\n"
                f"Marca/Modelo: {os['marca_modelo']}\n"
                f"Descrição: {os['descricao']}\n"
                f"Valor: R$ {os['valor']:.2f}\n"
                f"Situação: {os['situacao']}"
            )
        )

        listaOS.pack(fill="x", padx=5, pady=5)

    def buscaOS():

        for widget in listaResultado.winfo_children():
            widget.destroy()

        termo_busca = inputBusca.get().strip()

        if termo_busca:
            resultados = buscar_os(termo_busca)
        else:
            resultados = listar_os()

        if resultados:
            for os in resultados:
                exibir_os(os)
        else:
            messagebox.showwarning(
                "Atenção",
                "Nenhuma OS encontrada!"
            )

    # Ícones
    icone_voltar = tk.PhotoImage(
        file="app/assets/chevron-left.png"
    )

    icone_busca = tk.PhotoImage(
        file="app/assets/search.png"
    )

    icone_usuario = tk.PhotoImage(
        file="app/assets/user-round.png"
    )

    # Frames
    ctnBusca = ctk.CTkFrame(
        window,
        width=500,
        height=50
    )

    ctnBuscaResultado = ctk.CTkFrame(
        window,
        width=600,
        height=300
    )

    ctnVoltar = ctk.CTkFrame(
        window,
        width=500,
        height=40
    )

    # Input
    inputBusca = ctk.CTkEntry(
        ctnBusca,
        width=290,
        placeholder_text="Número da OS ou nome do cliente"
    )

    # Lista de resultados
    listaResultado = ctk.CTkScrollableFrame(
        ctnBuscaResultado,
        width=540,
        height=300,
        corner_radius=10
    )

    # Botões
    btnBusca = ctk.CTkButton(
        ctnBusca,
        text="",
        width=30,
        height=30,
        image=icone_busca,
        command=buscaOS
    )

    btnVoltar = ctk.CTkButton(
        ctnVoltar,
        text="Tela de cadastro",
        width=10,
        command=voltar,
        image=icone_voltar,
        font=("DM Sans", 12, "bold"),
        compound="left"
    )

    # Posicionamento
    ctnBusca.pack(pady=30, padx=30)
    ctnBuscaResultado.pack(pady=20, padx=10)
    ctnVoltar.pack()

    inputBusca.grid(row=0, column=1, padx=5, pady=10)
    btnBusca.grid(row=0, column=2, padx=5)

    listaResultado.pack()

    btnVoltar.pack(pady=10)

    # Carrega todas as OS ao abrir a tela
    buscaOS()