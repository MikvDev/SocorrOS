import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk



def mostrar_tela_busca(window, listaDispositivos):
    for widget in window.winfo_children():
        widget.destroy()
        
    def adicionar_os(os):
        
                   
                        texto_os = f"OS-{os.numero} | cliente: {os.cliente} | equipamento: {os.equipamento} | status: {os.situacao}"
                        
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
                            
                            
                        )
                        listaOS.pack()
    def voltar():
        from app.views.cadastroOS import mostrar_tela_cadastro
        mostrar_tela_cadastro(window, listaDispositivos)
    def buscaOS():
        for widget in listaResultado.winfo_children():
            widget.destroy()
        termo_busca = str(inputBusca.get().strip())
        
        existe = False
        for os in listaDispositivos:
            if termo_busca == os.cliente or termo_busca == os.numero:
                existe = True
                texto_os = f"OS-{os.numero} | cliente: {os.cliente} | equipamento: {os.equipamento} | status: {os.situacao}"
                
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
                    
                    
                )
                listaOS.pack()
        if not existe:
            messagebox.showwarning("Atenção", "OS não encontrada")
    
    # icones 
    icone_voltar = tk.PhotoImage(file="app/assets/chevron-left.png")
    icone_busca = tk.PhotoImage(file="app/assets/search.png")
    icone_usuario = tk.PhotoImage(file="app/assets/user-round.png")
    # Frames
    ctnBusca = ctk.CTkFrame(window,width=500, height=50)
    ctnBuscaResultado = ctk.CTkFrame(window, width=500, height=40)
    ctnVoltar = ctk.CTkFrame(window, width=500, height=40)
    # labels
    
    
    # inputs
    inputBusca = ctk.CTkEntry(ctnBusca,width=290)
    
    # lista
    listaResultado = ctk.CTkScrollableFrame(ctnBuscaResultado, width=400, height=200, corner_radius=10)
    # button
    btnBusca = ctk.CTkButton(ctnBusca,text="",width=30, height=30, image=icone_busca , command=buscaOS)
    btnVoltar = ctk.CTkButton(ctnVoltar,text="Tela de cadastro",width=10, command=voltar, image=icone_voltar, font=("DM Sans", 12, "bold"), compound="left")
    # position
    ctnBusca.pack(pady=40, padx=90)
    ctnBuscaResultado.pack(pady=40)
    ctnVoltar.pack()
    
    listaResultado.pack()
    btnVoltar.grid(row=0,column=0)
    
    
    inputBusca.grid(row=0, column=1)
    btnBusca.grid(row=0, column=2)
    
    for os in listaDispositivos:
        adicionar_os(os)