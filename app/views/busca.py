import json
import os
import threading
import urllib.error
import urllib.request
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from app.models.database import listar_os, buscar_os

# Função nova do banco (veja a seção 2). Se ainda não existir, o app não quebra.
try:
    from app.models.database import atualizar_situacao_os
except ImportError:
    atualizar_situacao_os = None

# Lê o .env se o python-dotenv estiver instalado (opcional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

GEMINI_MODELO = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models"
GEMINI_TIMEOUT = 60

# Ajuste esta lista para ficar igual às situações usadas no seu cadastro de OS
SITUACOES = [
    "Em andamento",
    "Concluido",
    "Entregue",
    "Pendente",
]

SYSTEM_PROMPT = (
    "Você é um técnico sênior de assistência técnica e conserto de equipamentos. "
    "Responda sempre em português do Brasil, de forma objetiva e prática."
    "Você deve analisar a descrição com extremo cuidado, levando em conta o modelo da máquina e o problema identificado. Informe como você fosse exatamente o técnico consertando. Informe como se você mesmo estivesse fazendo os consertos e falando o que se está sendo feito. Mande a resposta em formato de texto sem ser em markdown, sem aspas, sem emojis, sem listas numeradas ou com marcadores. Seja transparente e humanizado. Abaixo do passo a passo, informe o tempo estimado de serviço e se o conserto é simples, médio ou complexo, além do preço estimado do serviço. Sempre que possível, informe o diagnóstico provável do problema e as peças que podem ser necessárias para o conserto. Sempre que possível, informe os testes finais que devem ser realizados para validar o conserto."
)


def gerar_passo_a_passo(os_data):
    chave = os.getenv("GEMINI_API_KEY")
    if not chave:
        raise RuntimeError(
            "GEMINI_API_KEY não encontrada.\n"
            "Gere uma em aistudio.google.com e coloque no arquivo .env."
        )

    prompt = f"""Uma ordem de serviço foi aberta com os dados abaixo:

Equipamento: {os_data['equipamento']}
Marca/Modelo: {os_data['marca_modelo']}
Problema relatado pelo cliente: {os_data['descricao']}

Monte um passo a passo simulado do que o técnico deve fazer para consertar este problema.
Siga esta estrutura:
1. Diagnóstico provável (principais causas possíveis)
2. Ferramentas e peças que podem ser necessárias
3. Passo a passo do reparo (numerado)
4. Testes finais para validar o conserto
5. Tempo estimado de serviço

Seja direto e não ultrapasse 300 palavras."""

    corpo = json.dumps({
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 2000},
    }).encode("utf-8")

    requisicao = urllib.request.Request(
        f"{GEMINI_URL}/{GEMINI_MODELO}:generateContent",
        data=corpo,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": chave,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(requisicao, timeout=GEMINI_TIMEOUT) as resp:
            dados = json.loads(resp.read().decode("utf-8"))

    except urllib.error.HTTPError as erro:
        detalhe = erro.read().decode("utf-8", errors="ignore")
        if erro.code == 404:
            raise RuntimeError(
                f"Modelo '{GEMINI_MODELO}' não encontrado.\n"
                "Veja os modelos disponíveis no AI Studio e ajuste "
                "GEMINI_MODEL no .env."
            )
        if erro.code == 429:
            raise RuntimeError(
                "Limite gratuito atingido. Aguarde um pouco e tente novamente."
            )
        if erro.code in (400, 403):
            raise RuntimeError(
                f"Chave inválida ou sem permissão ({erro.code}).\n{detalhe}"
            )
        raise RuntimeError(f"Erro da API Gemini ({erro.code}):\n{detalhe}")

    except urllib.error.URLError:
        raise RuntimeError("Sem conexão com a internet ou com a API do Google.")

    except TimeoutError:
        raise RuntimeError("A IA demorou demais para responder. Tente novamente.")

    try:
        partes = dados["candidates"][0]["content"]["parts"]
        texto = "".join(p.get("text", "") for p in partes).strip()
    except (KeyError, IndexError):
        raise RuntimeError(
            "A IA não retornou uma resposta (possível bloqueio de conteúdo). "
            "Tente novamente."
        )

    return texto or "A IA retornou uma resposta vazia. Tente novamente."


# ======================================================================
# TELA DE BUSCA
# ======================================================================
def mostrar_tela_busca(window):

    for widget in window.winfo_children():
        widget.destroy()

    def voltar():
        from app.views.cadastroOS import mostrar_tela_cadastro
        mostrar_tela_cadastro(window)

    # ---------- Modal de detalhes + IA ----------
    def abrir_detalhes(os):
        modal = ctk.CTkToplevel(window)
        modal.title(f"Ordem de Serviço OS-{os['numero']}")
        modal.geometry("620x760")
        modal.transient(window)
        modal.after(100, modal.grab_set)  # bloqueia a janela principal

        # Informações, uma embaixo da outra
        info = ctk.CTkFrame(modal)
        info.pack(fill="x", padx=15, pady=(15, 10))

        campos = [
            ("OS", f"OS-{os['numero']}"),
            ("Cliente", os["cliente"]),
            ("Telefone", os["telefone"]),
            ("Equipamento", os["equipamento"]),
            ("Marca/Modelo", os["marca_modelo"]),
            ("Descrição", os["descricao"]),
            ("Valor", f"R$ {os['valor']:.2f}"),
        ]

        for rotulo, valor in campos:
            ctk.CTkLabel(
                info,
                text=f"{rotulo}: {valor}",
                font=("DM Sans", 12),
                anchor="w",
                justify="left",
                wraplength=560
            ).pack(fill="x", padx=10, pady=2)

        # ---------- Situação editável ----------
        linhaSituacao = ctk.CTkFrame(info, fg_color="transparent")
        linhaSituacao.pack(fill="x", padx=10, pady=(6, 8))

        ctk.CTkLabel(
            linhaSituacao,
            text="Situação:",
            font=("DM Sans", 12, "bold"),
            anchor="w"
        ).pack(side="left", padx=(0, 8))

        # Garante que a situação atual apareça na lista, mesmo se for diferente
        opcoes = list(SITUACOES)
        if os["situacao"] and os["situacao"] not in opcoes:
            opcoes.insert(0, os["situacao"])

        comboSituacao = ctk.CTkComboBox(
            linhaSituacao,
            values=opcoes,
            width=200,
            font=("DM Sans", 12)
        )
        comboSituacao.set(os["situacao"] or "")
        comboSituacao.pack(side="left", padx=(0, 8))

        def salvar_situacao():
            nova = comboSituacao.get().strip()

            if not nova:
                messagebox.showwarning(
                    "Atenção",
                    "Informe a situação da OS.",
                    parent=modal
                )
                return

            if nova == os["situacao"]:
                messagebox.showinfo(
                    "Situação",
                    "A situação não foi alterada.",
                    parent=modal
                )
                return

            if atualizar_situacao_os is None:
                messagebox.showerror(
                    "Erro",
                    "A função atualizar_situacao_os não existe em "
                    "app/models/database.py.\nAdicione-a para salvar no banco.",
                    parent=modal
                )
                return

            try:
                atualizar_situacao_os(os["numero"], nova)
            except Exception as erro:
                messagebox.showerror(
                    "Erro",
                    f"Não foi possível salvar a situação:\n{erro}",
                    parent=modal
                )
                return

            os["situacao"] = nova
            buscaOS()  # atualiza a lista atrás do modal
            messagebox.showinfo(
                "Situação",
                f"Situação da OS-{os['numero']} atualizada para: {nova}",
                parent=modal
            )

        ctk.CTkButton(
            linhaSituacao,
            text="Salvar situação",
            width=120,
            font=("DM Sans", 12, "bold"),
            command=salvar_situacao
        ).pack(side="left")

        # Área de resposta da IA
        ctk.CTkLabel(
            modal,
            text="Passo a passo do conserto (IA)",
            font=("DM Sans", 13, "bold"),
            anchor="w"
        ).pack(fill="x", padx=15)

        areaIA = ctk.CTkTextbox(modal, height=280, wrap="word")
        areaIA.pack(fill="both", expand=True, padx=15, pady=10)
        areaIA.insert("1.0", 'Clique em "Gerar passo a passo" para consultar a IA.')
        areaIA.configure(state="disabled")

        def escrever(texto):
            if not modal.winfo_exists():
                return
            areaIA.configure(state="normal")
            areaIA.delete("1.0", "end")
            areaIA.insert("1.0", texto)
            areaIA.configure(state="disabled")

        def finalizar(texto):
            if not modal.winfo_exists():
                return
            escrever(texto)
            btnIA.configure(state="normal", text="Gerar passo a passo")

        def gerar():
            btnIA.configure(state="disabled", text="Gerando...")
            escrever("Consultando a IA, aguarde...")

            def tarefa():
                try:
                    resposta = gerar_passo_a_passo(os)
                except Exception as erro:
                    resposta = f"Erro ao consultar a IA:\n{erro}"
                try:
                    modal.after(0, lambda: finalizar(resposta))
                except Exception:
                    pass  # modal foi fechado enquanto a IA respondia

            threading.Thread(target=tarefa, daemon=True).start()

        btnIA = ctk.CTkButton(
            modal,
            text="Gerar passo a passo",
            font=("DM Sans", 12, "bold"),
            command=gerar
        )
        btnIA.pack(pady=(0, 5))

        ctk.CTkButton(
            modal,
            text="Fechar",
            fg_color="gray40",
            hover_color="gray30",
            command=modal.destroy
        ).pack(pady=(0, 15))

    # ---------- Card de cada OS (informações empilhadas) ----------
    def exibir_os(os):
        texto_os = (
            f"OS-{os['numero']}\n"
            f"Cliente: {os['cliente']}\n"
            f"Equipamento: {os['equipamento']}\n"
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
            command=lambda: abrir_detalhes(os)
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
    icone_voltar = tk.PhotoImage(file="app/assets/chevron-left.png")
    icone_busca = tk.PhotoImage(file="app/assets/search.png")
    icone_usuario = tk.PhotoImage(file="app/assets/user-round.png")

    # Frames
    ctnBusca = ctk.CTkFrame(window, width=500, height=50)
    ctnBuscaResultado = ctk.CTkFrame(window, width=600, height=300)
    ctnVoltar = ctk.CTkFrame(window, width=500, height=40)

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