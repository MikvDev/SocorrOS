import tkinter as tk
from tkinter import messagebox

from app.models.database import cadastrar_os, init_db, listar_clientes
from app.models.OrdemServico import OrdemServico, StrSituacao
import customtkinter as ctk
from app.models.OrdemServico import OrdemServico


def mostrar_tela_cadastro(window):
    for widget in window.winfo_children():
        widget.destroy()

    # Funções da janela 
    def tela_busca():
        from app.views.busca import mostrar_tela_busca
        mostrar_tela_busca(window)

    def limpar_janela():
        inputEquipamentoCliente.delete(0, "end")
        inputNomeCliente.delete(0, "end")
        inputMarcaDispositivo.delete(0, "end")
        inputTelefoneCliente.delete(0, "end")
        inputProblemaDispositivo.delete(0, "end")
        inputValorOS.delete(0, "end")

    def cadastroOS():
        clienteSelecionado = inputNomeCliente.get()
        equipamento = inputEquipamentoCliente.get().strip()
        marcaDispositivo = inputMarcaDispositivo.get().strip()
        telefone = inputTelefoneCliente.get().strip()
        problemaDispositivo = inputProblemaDispositivo.get().strip()
        valorOS = inputValorOS.get().strip()

        if (
            clienteSelecionado not in clientes_por_opcao
            or equipamento == ""
            or marcaDispositivo == ""
            or telefone == ""
            or problemaDispositivo == ""
            or valorOS == ""
        ):
            messagebox.showwarning(
                "Atenção",
                "Preencha todos os campos e selecione um cliente."
            )
            return

        try:
            valorOS = float(valorOS)

            if valorOS < 0:
                messagebox.showwarning(
                    "Atenção",
                    "O valor do dispositivo não pode ser menor que 0!"
                )
                return

            cliente = clientes_por_opcao[clienteSelecionado]

            nomeCliente = cliente["nome"]
            id_cliente = cliente["id"]

            situacao = StrSituacao(inputSituacao.get())

            novaOS = OrdemServico(
                nomeCliente,
                telefone,
                equipamento,
                marcaDispositivo,
                problemaDispositivo,
                valorOS,
                situacao
            )

            numero = cadastrar_os(novaOS, id_cliente)
            novaOS.numero = numero

            messagebox.showinfo(
                "Sucesso!",
                f"OS-{numero} cadastrada!"
            )

            limpar_janela()

        except ValueError:
            messagebox.showwarning(
                "Atenção",
                "Digite um valor numérico válido."
            )
    clientes = listar_clientes()
    
    clientes_por_opcao = {
        f"{cliente['nome']} ({cliente['email']})": cliente
        for cliente in clientes
    }
    
    opcoes_clientes = [
        "Selecione um cliente"
    ] + list(clientes_por_opcao.keys())
    
    # Situações disponíveis
    situacoes = [
        situacao.value for situacao in StrSituacao
    ]
    # Ícones
    window.icone_usuario = tk.PhotoImage(file="app/assets/user-round.png")
    window.icone_busca = tk.PhotoImage(file="app/assets/search.png")
    window.icone_cadastro = tk.PhotoImage(file="app/assets/layers-arrow-down.png")
    window.icone_lixo = tk.PhotoImage(file="app/assets/trash.png")
    window.icone_relogio = tk.PhotoImage(file="app/assets/clock-exclamation-point.png")

    # Frames
    ctnFormualario = ctk.CTkFrame(window, corner_radius=10, fg_color="transparent")
    ctnFormualario.grid_columnconfigure((0, 1), weight=1)
    ctnBtns = ctk.CTkFrame(window, width=500, height=100, corner_radius=10)

    # Labels
    titulo = ctk.CTkLabel(window, text="Nova ordem de serviço", font=("Plus Jakarta Sans", 20, "bold"))
    
    subtituloCliente = ctk.CTkLabel(ctnFormualario, text="Informações do Cliente", font=("Plus Jakarta Sans", 16, "bold"))
    lblNomeCliente = ctk.CTkLabel(ctnFormualario, text='Cliente:', font=("Plus Jakarta Sans", 14, "bold"), image=window.icone_usuario, compound="left", padx=8)
    lblTelefoneCliente = ctk.CTkLabel(ctnFormualario, text='Telefone:', font=("Plus Jakarta Sans", 14, "bold"), image=window.icone_usuario, compound="left", padx=8)
    
    subtituloDetalhes = ctk.CTkLabel(ctnFormualario, text="Detalhes do Equipamento", font=("Plus Jakarta Sans", 16, "bold"))
    lblEquipamentoCliente = ctk.CTkLabel(ctnFormualario, text='Equipamento:', font=("Plus Jakarta Sans", 14, "bold"), image=window.icone_usuario, compound="left", padx=8)
    lblMarcaDispositivo = ctk.CTkLabel(ctnFormualario, text='Marca/Modelo:', font=("Plus Jakarta Sans", 14, "bold"), image=window.icone_usuario, compound="left", padx=8)
    lblValorOS = ctk.CTkLabel(ctnFormualario, text='Valor:', font=("Plus Jakarta Sans", 14, "bold"), image=window.icone_usuario, compound="left", padx=8)
    lblProblemaDispositivo = ctk.CTkLabel(ctnFormualario, text='Problema:', font=("Plus Jakarta Sans", 14, "bold"), image=window.icone_usuario, compound="left", padx=8)
    
    lblSituacaoDispositvo = ctk.CTkLabel(ctnFormualario, text='Situação inicial: Pendente', font=("DM Sans", 12), image=window.icone_relogio, padx=8, compound="right")

    # Inputs
    inputNomeCliente = ctk.CTkComboBox(ctnFormualario,height=35,values=opcoes_clientes,state="readonly")

    inputNomeCliente.set("Selecione um cliente")
    inputTelefoneCliente = ctk.CTkEntry(ctnFormualario, height=35, placeholder_text="Digite o telefone do cliente")
    inputEquipamentoCliente = ctk.CTkEntry(ctnFormualario, height=35, placeholder_text="Digite o equipamento")
    inputMarcaDispositivo = ctk.CTkEntry(ctnFormualario, height=35, placeholder_text="Digite a marca/modelo")
    inputValorOS = ctk.CTkEntry(ctnFormualario, height=35, placeholder_text="Digite o valor")
    inputProblemaDispositivo = ctk.CTkEntry(ctnFormualario, height=60, placeholder_text="Digite o problema")
    inputSituacao = ctk.CTkComboBox(
    ctnFormualario,height=35,values=situacoes,state="readonly")

    inputSituacao.set(StrSituacao.PENDENTE.value)
    # Botões
    btnCadastrarOS = ctk.CTkButton(ctnBtns, text='Cadastrar', command=cadastroOS, font=("Plus Jakarta Sans", 12, "bold"), image=window.icone_cadastro, compound="right")
    btnLimparCampos = ctk.CTkButton(ctnBtns, text='Limpar', command=limpar_janela, font=("Plus Jakarta Sans", 12, "bold"), image=window.icone_lixo, compound="right")
    btnPaginaBusca = ctk.CTkButton(ctnBtns, text="Buscar", command=tela_busca, font=("Plus Jakarta Sans", 12, "bold"), image=window.icone_busca, compound="right")

    # POSICIONAMENTO
    titulo.pack(anchor="w", padx=30, pady=(20, 10))
    ctnFormualario.pack(fill="x", padx=30, pady=5)

    # Informações do Cliente
    subtituloCliente.grid(row=0, column=0, columnspan=2, sticky="w", pady=(5, 10))

    lblNomeCliente.grid(row=1, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
    inputNomeCliente.grid(row=2, column=0, sticky="ew", padx=(0, 10), pady=(0, 15))

    lblTelefoneCliente.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=(0, 4))
    inputTelefoneCliente.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=(0, 15))

    # Detalhes do Equipamento
    subtituloDetalhes.grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 10))

    lblEquipamentoCliente.grid(row=4, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
    inputEquipamentoCliente.grid(row=5, column=0, sticky="ew", padx=(0, 10), pady=(0, 15))

    lblMarcaDispositivo.grid(row=4, column=1, sticky="w", padx=(10, 0), pady=(0, 4))
    inputMarcaDispositivo.grid(row=5, column=1, sticky="ew", padx=(10, 0), pady=(0, 15))

    lblValorOS.grid(row=6, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
    inputValorOS.grid(row=7, column=0, sticky="ew", padx=(0, 10), pady=(0, 15))

    lblSituacaoDispositvo.configure(text="Situação inicial:")

    lblSituacaoDispositvo.grid(row=6,column=1,sticky="w",padx=(10, 0),pady=(0, 4))
 
    inputSituacao.grid(row=7,column=1,sticky="ew",padx=(10, 0),pady=(0, 15))

    lblProblemaDispositivo.grid(row=8, column=0, columnspan=2, sticky="w", pady=(0, 4))
    inputProblemaDispositivo.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(0, 15))

    
    btnCadastrarOS.grid(row=7, column=0, padx=10, pady=5)
    btnLimparCampos.grid(row=7, column=1, padx=10, pady=5)
    btnPaginaBusca.grid(row=7, column=2, padx=10, pady=10)
    ctnBtns.pack(pady=70, padx=30)
