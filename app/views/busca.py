import os
import threading
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from dotenv import load_dotenv
from groq import Groq

from app.models.database import listar_os, buscar_os

# =====================================================
# CONFIGURAÇÕES DO GROQ
# =====================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
_env_model = os.getenv("GROQ_MODEL")

if not _env_model or not _env_model.strip():
    GROQ_MODEL = "llama-3.1-8b-instant"
else:
    GROQ_MODEL = _env_model.strip().rstrip(";")


# =====================================================
# TELA DE BUSCA
# =====================================================

def mostrar_tela_busca(window, listaDispositivos):

    # Limpa a janela
    for widget in window.winfo_children():
        widget.destroy()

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

    # Mantém referências aos ícones
    window.icone_voltar = icone_voltar
    window.icone_busca = icone_busca
    window.icone_usuario = icone_usuario

    # =================================================
    # FUNÇÃO DE GERAÇÃO DO RELATÓRIO COM GROQ
    # =================================================

    def gerar_relatorio_ia(os_obj, campo_resposta, botao):

        if not GROQ_API_KEY:
            messagebox.showerror(
                "Erro de configuração",
                "A chave GROQ_API_KEY não foi encontrada.\n\n"
                "Verifique o arquivo .env."
            )
            return

        descricao = str(os_obj.descricao).strip()

        if not descricao:
            messagebox.showwarning(
                "Atenção",
                "Esta ordem de serviço não possui descrição."
            )
            return

        # Desabilita o botão enquanto a IA trabalha
        botao.configure(
            state="disabled",
            text="Gerando relatório..."
        )

        # Limpa a área de resposta
        campo_resposta.configure(state="normal")
        campo_resposta.delete("1.0", "end")
        campo_resposta.insert(
            "1.0",
            "A Inteligência Artificial está analisando a ordem de serviço...\n\n"
            "Aguarde alguns instantes."
        )
        campo_resposta.configure(state="disabled")

        # =================================================
        # PROMPT ENVIADO À IA
        # =================================================

        prompt = f"""
Você é um assistente de inteligência artificial especializado
em manutenção e assistência técnica de equipamentos eletrônicos.

Sua tarefa é elaborar um RELATÓRIO TÉCNICO SIMULADO,
utilizando as informações dadas de uma ordem de serviço.

ATENÇÃO:
Você não acompanhou o conserto e não deve afirmar que
realizou ou presenciou qualquer procedimento.

Não invente peças substituídas, medições, resultados
de testes ou procedimentos efetivamente executados.

Quando não houver informações suficientes, apresente
possibilidades e deixe claro que são hipóteses.

DADOS DA ORDEM DE SERVIÇO:

Número: OS-{os_obj.numero}
Cliente: {os_obj.cliente}
Equipamento: {os_obj.equipamento}
Marca/Modelo: {os_obj.marca_modelo}
Descrição do problema: {descricao}

ELABORE O RELATÓRIO COM A SEGUINTE ESTRUTURA:

1. ANÁLISE DO PROBLEMA
Explique tecnicamente o defeito relatado.

2. POSSÍVEIS CAUSAS
Apresente as causas que poderiam explicar o problema.

3. DIAGNÓSTICO SUGERIDO
Explique quais verificações o técnico deveria realizar,
em uma sequência lógica.

4. PROCEDIMENTO DE REPARO SIMULADO
Descreva um possível passo a passo de reparo,
condicionado à confirmação do diagnóstico.

5. TESTES FINAIS
Apresente os testes recomendados para verificar
o funcionamento do equipamento.

6. RESULTADO ESPERADO
Explique qual seria o resultado esperado após
um reparo bem-sucedido.

7. OBSERVAÇÕES TÉCNICAS
Apresente cuidados e recomendações relevantes.

REGRAS:
- Utilize linguagem técnica, mas compreensível.
- Organize o conteúdo em tópicos.
- Seja detalhado e objetivo.
- Não invente informações que não estejam na OS.
- Não recomende procedimentos perigosos.
- Não instrua a realização de reparos energizados.
- Não trate hipóteses como fatos.
- Se não for possível determinar a causa do defeito,
  informe que é necessária uma avaliação técnica.

Finalize obrigatoriamente com:

"RELATÓRIO SIMULADO POR IA.
Este documento apresenta hipóteses e procedimentos
sugeridos. Não comprova que o serviço foi executado.
A validação do técnico responsável é obrigatória."
"""

        # =================================================
        # REQUISIÇÃO EM SEGUNDO PLANO (COM TENTATIVAS DE MODELOS)
        # =================================================

        def requisicao():
            try:
                cliente_groq = Groq(api_key=GROQ_API_KEY)
                
                # Lista de modelos para tentar caso o principal dê erro
                modelos_para_tentar = [GROQ_MODEL, "llama-3.1-8b-instant", "llama-3.3-70b-versatile"]
                
                resposta = None
                ultimo_erro = None

                for modelo in modelos_para_tentar:
                    try:
                        resposta = cliente_groq.chat.completions.create(
                            model=modelo,
                            messages=[
                                {
                                    "role": "system",
                                    "content": "Você é um assistente técnico especializado."
                                },
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            max_tokens=1800,
                            temperature=0.4
                        )
                        break # Se deu certo, sai do loop
                    except Exception as e:
                        ultimo_erro = e
                        continue

                if not resposta:
                    raise ultimo_erro

                # Extrai o texto gerado da resposta
                texto_gerado = resposta.choices[0].message.content

                if not texto_gerado:
                    raise ValueError(
                        "A IA não retornou nenhum texto."
                    )

                # Atualiza a interface na thread principal
                window.after(
                    0,
                    lambda: finalizar_geracao(
                        campo_resposta,
                        botao,
                        texto_gerado
                    )
                )

            except Exception as erro:
                mensagem = (
                    "Não foi possível gerar o relatório.\n\n"
                    f"Detalhes: {str(erro)}"
                )

                try:
                    window.after(
                        0,
                        lambda: finalizar_geracao(
                            campo_resposta,
                            botao,
                            mensagem
                        )
                    )
                except tk.TclError:
                    pass

        # Cria uma thread para não congelar a interface
        threading.Thread(
            target=requisicao,
            daemon=True
        ).start()

    # =================================================
    # FINALIZA A GERAÇÃO
    # =================================================

    def finalizar_geracao(campo, botao, texto):
        try:
            if not campo.winfo_exists():
                return

            campo.configure(state="normal")
            campo.delete("1.0", "end")
            campo.insert("1.0", texto)
            campo.configure(state="disabled")

            if botao.winfo_exists():
                botao.configure(
                    state="normal",
                    text="Gerar novamente com IA"
                )
        except tk.TclError:
            pass

    # =================================================
    # CRIA AS INFORMAÇÕES DE CADA OS
    # =================================================

    def criar_informacao(container, titulo, valor):
        linha = ctk.CTkFrame(
            container,
            fg_color="transparent"
        )
        linha.pack(
            fill="x",
            pady=4
        )

        lblTitulo = ctk.CTkLabel(
            linha,
            text=f"{titulo}:",
            font=("DM Sans", 12, "bold"),
            width=115,
            anchor="nw"
        )
        lblTitulo.pack(
            side="left",
            anchor="nw"
        )

        lblValor = ctk.CTkLabel(
            linha,
            text=str(valor),
            font=("DM Sans", 12),
            anchor="nw",
            justify="left",
            wraplength=500
        )
        lblValor.pack(
            side="left",
            fill="x",
            expand=True,
            anchor="nw"
        )

        def ajustar_largura(event):
            largura = max(event.width - 125, 150)
            lblValor.configure(wraplength=largura)

        linha.bind("<Configure>", ajustar_largura)

    # =================================================
    # CRIA O CARD DE CADA ORDEM DE SERVIÇO
    # =================================================

    def adicionar_os(os_obj):
        cardOS = ctk.CTkFrame(
            listaResultado,
            corner_radius=12,
            border_width=1,
            border_color=("gray75", "gray35")
        )
        cardOS.pack(
            fill="x",
            expand=True,
            padx=10,
            pady=8
        )

        conteudo = ctk.CTkFrame(
            cardOS,
            fg_color="transparent"
        )
        conteudo.pack(
            fill="x",
            expand=True,
            padx=15,
            pady=15
        )

        cabecalho = ctk.CTkFrame(
            conteudo,
            fg_color="transparent"
        )
        cabecalho.pack(
            fill="x",
            pady=(0, 10)
        )

        lblNumero = ctk.CTkLabel(
            cabecalho,
            text=f"OS-{os_obj.numero}",
            font=("DM Sans", 16, "bold")
        )
        lblNumero.pack(side="left")

        situacao = getattr(
            os_obj.situacao,
            "value",
            os_obj.situacao
        )

        lblStatus = ctk.CTkLabel(
            cabecalho,
            text=f"Status: {situacao}",
            font=("DM Sans", 12, "bold")
        )
        lblStatus.pack(side="right")

        try:
            valor = f"R$ {float(os_obj.valor):.2f}"
        except (ValueError, TypeError):
            valor = str(os_obj.valor)

        criar_informacao(conteudo, "Cliente", os_obj.cliente)
        criar_informacao(conteudo, "Telefone", os_obj.telefone)
        criar_informacao(conteudo, "Equipamento", os_obj.equipamento)
        criar_informacao(conteudo, "Marca/Modelo", os_obj.marca_modelo)
        criar_informacao(conteudo, "Descrição", os_obj.descricao)
        criar_informacao(conteudo, "Valor", valor)

        separador = ctk.CTkFrame(
            conteudo,
            height=2,
            fg_color=("gray80", "gray35")
        )
        separador.pack(
            fill="x",
            pady=12
        )

        lblTituloIA = ctk.CTkLabel(
            conteudo,
            text="Relatório técnico com inteligência artificial",
            font=("DM Sans", 14, "bold"),
            anchor="w"
        )
        lblTituloIA.pack(
            fill="x",
            pady=(0, 8)
        )

        campoResposta = ctk.CTkTextbox(
            conteudo,
            height=190,
            wrap="word",
            font=("DM Sans", 12),
            corner_radius=8
        )
        campoResposta.pack(
            fill="x",
            expand=True,
            pady=(5, 10)
        )
        campoResposta.insert(
            "1.0",
            "Clique no botão abaixo para gerar "
            "um relatório técnico simulado desta OS."
        )
        campoResposta.configure(state="disabled")

        btnIA = ctk.CTkButton(
            conteudo,
            text="Gerar diagnóstico com IA",
            height=38,
            font=("DM Sans", 12, "bold")
        )

        btnIA.configure(
            command=lambda o=os_obj, c=campoResposta, b=btnIA: gerar_relatorio_ia(o, c, b)
        )

        btnIA.pack(
            anchor="w",
            pady=(0, 5)
        )

    # =================================================
    # FUNÇÃO DE BUSCA
    # =================================================

    def limpar_resultados():
        for widget in listaResultado.winfo_children():
            widget.destroy()

    def buscaOS():
        limpar_resultados()
        termo = inputBusca.get().strip().lower()
        resultados = []

        for os_obj in listaDispositivos:
            numero = str(os_obj.numero).lower()
            cliente = str(os_obj.cliente).lower()

            if (
                not termo
                or termo in numero
                or termo in cliente
            ):
                resultados.append(os_obj)

        if not resultados:
            lblVazio = ctk.CTkLabel(
                listaResultado,
                text="Nenhuma ordem de serviço encontrada.",
                font=("DM Sans", 14)
            )
            lblVazio.pack(pady=30)
            return

        for os_obj in resultados:
            adicionar_os(os_obj)

    # =================================================
    # VOLTAR PARA CADASTRO
    # =================================================

    def voltar():
        from app.views.cadastroOS import mostrar_tela_cadastro
        mostrar_tela_cadastro(window, listaDispositivos)

    # =================================================
    # INTERFACE
    # =================================================

    ctnBusca = ctk.CTkFrame(window, fg_color="transparent")
    ctnBuscaResultado = ctk.CTkFrame(window, corner_radius=10)
    ctnVoltar = ctk.CTkFrame(window, fg_color="transparent")

    inputBusca = ctk.CTkEntry(
        ctnBusca,
        height=38,
        placeholder_text="Digite o número da OS ou cliente..."
    )

    btnBusca = ctk.CTkButton(
        ctnBusca,
        text="",
        width=40,
        height=38,
        image=icone_busca,
        command=buscaOS
    )

<<<<<<< HEAD
    listaResultado = ctk.CTkScrollableFrame(
        ctnBuscaResultado,
        orientation="vertical",
        corner_radius=10,
        fg_color="transparent"
    )

    btnVoltar = ctk.CTkButton(
        ctnVoltar,
        text="Tela de cadastro",
        width=170,
=======
    btnVoltar = ctk.CTkButton(
        ctnVoltar,
        text="Tela de cadastro",
        width=10,
>>>>>>> origin/develop
        command=voltar,
        image=icone_voltar,
        font=("DM Sans", 12, "bold"),
        compound="left"
    )

<<<<<<< HEAD
    ctnBusca.pack(fill="x", padx=30, pady=25)
    inputBusca.pack(side="left", fill="x", expand=True, padx=(0, 8))
    btnBusca.pack(side="left")

    ctnBuscaResultado.pack(fill="both", expand=True, padx=10, pady=5)
    listaResultado.pack(fill="both", expand=True, padx=5, pady=5)

    ctnVoltar.pack(pady=15)
    btnVoltar.pack()

    inputBusca.bind("<Return>", lambda event: buscaOS())
=======
    # Posicionamento
    ctnBusca.pack(pady=30, padx=30)
    ctnBuscaResultado.pack(pady=20, padx=10)
    ctnVoltar.pack()

    inputBusca.grid(row=0, column=1, padx=5, pady=10)
    btnBusca.grid(row=0, column=2, padx=5)

    listaResultado.pack()

    btnVoltar.pack(pady=10)

    # Carrega todas as OS ao abrir a tela
>>>>>>> origin/develop
    buscaOS()