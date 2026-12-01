# Nome do sistema: SocorrOS
### Nome dos integrantes do grupo: Christian, Gustav, Luís e Miguel

### Breve descrição sobre o projeto:
A SocorrOS é um sistema de Ordem de Serviço, ou seja, é basicamente um sistema para organizar as pedências e conclusões de aparelhos eletrônicos em manutenção. Nele temos algumas funções, como: inserir informações do cliente, qual aparelho está com defeito, se a manutenção está pendente, em andamento e/ou concluída, entre outras funções do sistema.
e
### Funcionalidades implementadas:
Dentro do sistema, implementamos uma aba de login única para cadastrar e/ou para criar uma conta. Um acesso é para o cliente, nele ele consegue visualizar o processo de manutenção de seu equipamento, se ele está pendente, em andamento, concluído e/ou entregue, além de conseguir visualizar outras informações sobre o equipamento. Já o outro acesso é para o administrador, onde ele consegue selecionar o perfil do cliente e editar o pedido do mesmo, como nome do cliente, telefone, equipamento, marca ou modelo, valor da manutenção, situação inicial e o problema do equipamento. Além disso o administrador também pode reeditar o equipamento já cadastrado. 

### Instruções para configurar o ambiente e executar a aplicação:

Se caso for cliente: Deve solicitar ao administrador para criar um conta nova, caso já haja uma conta existente na aba de login entre com sua conta, colocando seu email e senha nos respectivos espaços de preenchimento.

Se caso for administrador: Para acessar o sistema, o usuário deve preencher na aba de login o email e a senha já definido para o uso do administrador. A partir daí é aberta uma janela para editar as informações do cliente e para buscas de OS cadastradas.

Siga a ordem exata abaixo no seu terminal para configurar o ambiente corretamente e executar a aplicação.

## 1. Clonar o repositório e acessar a pasta
Baixe o projeto para a sua máquina e entre no diretório criado (substitua pelos dados reais, sem as aspas):

```bash
git clone <link-do-repositorio>
cd <nome-da-pasta-do-projeto>
```

## 2. Criar o ambiente virtual (`venv`)
Crie um ambiente isolado para as dependências do projeto:

```bash
python -m venv .venv
```

## 3. Ativar o ambiente virtual
Escolha o comando correspondente ao seu sistema operacional/terminal:

* **Windows (Git Bash):**
  ```bash
  source .venv/Scripts/activate
  ```
* **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
* **Windows (CMD):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
* **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

*(Nota: Você saberá que funcionou quando aparecer `(.venv)` no início da linha do seu terminal).*

## 4. Instalar as dependências
Com o ambiente virtual ativo, instale os pacotes listados no arquivo de requisitos:

```bash
pip install -r requirements.txt
```

## 5. Executar o projeto
Por fim, rode o arquivo principal da aplicação:

```bash
python main.py
```
