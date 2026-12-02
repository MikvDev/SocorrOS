
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from app.models.database import listar_os_cliente


def mostrar_area_cliente(window, usuario):

    for widget in window.winfo_children():
        widget.destroy()

    def carregar_ordens():
        for widget in ctnOrdens.winfo_children():
            widget.destroy()

        try:
            ordens = listar_os_cliente(usuario["id"])

            lblQuantidade.configure(
                text=f"{len(ordens)} ordem(ns) de serviço"
            )

            if not ordens:
                lblVazio = ctk.CTkLabel(
                    ctnOrdens,
                    text="Você ainda não possui ordens de serviço.",
                    font=("DM Sans", 14),
                    text_color="gray"
                )
                lblVazio.pack(pady=40)
                return

            for os in ordens:
                criar_card_os(os)

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                f"Não foi possível carregar suas ordens:\n{erro}"
            )

    def criar_card_os(os):

        cores_status = {
            "Pendente": "#D97706",
            "Em andamento": "#2563EB",
            "Concluido": "#16A34A",
            "Entregue": "#16A34A"
        }

        
       
        
        cor = cores_status.get(os["situacao"], "gray")

        card = ctk.CTkFrame(
            ctnOrdens,
            corner_radius=12,
            border_width=1,
            border_color=("gray80", "gray30")
        )
        card.pack(fill="x", padx=5, pady=8)

        ctnTopo = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        ctnTopo.pack(fill="x", padx=20, pady=(15, 5))
        # labels
        lblNumero = ctk.CTkLabel(
            ctnTopo,
            text=f"OS #{os['numero']}",
            font=("Plus Jakarta Sans", 15, "bold")
        )
        lblNumero.pack(side="left")

        lblStatus = ctk.CTkLabel(
            ctnTopo,
            text=os["situacao"],
            text_color=cor,
            font=("DM Sans", 12, "bold")
        )
        lblStatus.pack(side="right")


        lblEquipamento = ctk.CTkLabel(
            card,
            text=os["equipamento"],
            font=("Plus Jakarta Sans", 16, "bold")
        )
        lblEquipamento.pack(anchor="w", padx=20, pady=(8, 2))

        lblModelo = ctk.CTkLabel(
            card,
            text=os["marca_modelo"],
            font=("DM Sans", 12),
            text_color="gray"
        )
        lblModelo.pack(anchor="w", padx=20)

        lblDescricao = ctk.CTkLabel(
            card,
            text=f"Descrição: {os['descricao']}",
            font=("DM Sans", 12),
            wraplength=480,
            justify="left"
        )
        lblDescricao.pack(anchor="w", padx=20, pady=(12, 5))

        lblValor = ctk.CTkLabel(
            card,
            text=f"Valor: R$ {os['valor']:.2f}",
            font=("DM Sans", 13, "bold")
        )
        lblValor.pack(anchor="w", padx=20, pady=(5, 15))

    # Container principal
    ctnPrincipal = ctk.CTkFrame(
        window,
        fg_color="transparent"
    )
    ctnPrincipal.pack(
        fill="both",
        expand=True,
        padx=35,
        pady=30
    )
    
    # Cabeçalho
    titulo = ctk.CTkLabel(
        ctnPrincipal,
        text="Minhas ordens de serviço",
        font=("Plus Jakarta Sans", 22, "bold")
    )
    titulo.pack(anchor="center", pady=(5, 5))

    subtitulo = ctk.CTkLabel(
        ctnPrincipal,
        text=f"Olá, {usuario['nome']}! Acompanhe seus serviços.",
        font=("DM Sans", 13),
        text_color="gray"
    )
    subtitulo.pack(anchor="center")
    
    # icones 
              
    window.icon_recarregar = tk.PhotoImage(file="app/assets/rotate-cw.png")
    # botoes
    btnRecarregar = ctk.CTkButton(
    ctnPrincipal,
    text=" Atualizar ordens",
    fg_color="transparent",
    height=35,
    hover_color=("#D3D3D3", "#3A3A3A"), 
    font=("Plus Jakarta Sans", 12, "bold"),
    image=window.icon_recarregar,
    command=carregar_ordens,
    compound="left"
)

    btnRecarregar.pack(anchor="w", pady=10)
    lblQuantidade = ctk.CTkLabel(
        ctnPrincipal,
        text="Carregando ordens...",
        font=("DM Sans", 12)
    )
    lblQuantidade.pack(anchor="w", pady=(20, 10))

    # Lista de ordens
    ctnOrdens = ctk.CTkScrollableFrame(
        ctnPrincipal,
        corner_radius=10
    )
    ctnOrdens.pack(fill="both", expand=True, pady=5)

    carregar_ordens()
