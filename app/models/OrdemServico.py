from enum import Enum, auto

# Enum para impedir outros tipos de atribuição ao atributo 'situação', que não sejam: pendente, em andamento, concluido e entregue.
class StrSituacao(str,Enum):
    PENDENTE = 'Pendente'
    EM_ANDAMENTO = 'Em andamento'
    CONCLUIDO = 'Concluido'
    ENTREGUE = 'Entregue'

    def __str__(self):
        return str(self.value)

class OrdemServico:
    _contador_os = 1000
    def __init__(self,  cliente: str, telefone:str, equipamento:str, marca_modelo:str, descricao:str, valor:float, situacao: StrSituacao = StrSituacao.PENDENTE):
        OrdemServico._contador_os += 1
        self.numero = str(OrdemServico._contador_os)
        self.cliente = cliente
        self.telefone = telefone 
        self.equipamento = equipamento
        self.marca_modelo = marca_modelo
        self.descricao = descricao
        self.valor = valor
        self.situacao = StrSituacao(situacao)


    # Metodos da classe 
    def alterar_situacao(self, nova_situacao: StrSituacao):
        self.situacao = StrSituacao(nova_situacao)
    def exibir_informacoes(self):
        print(f"OS #{self.numero} - {self.cliente} ({self.telefone})")
        print(f"Equipamento: {self.equipamento} - {self.marca_modelo}")
        print(f"Descrição: {self.descricao}")
        print(f"Valor: R$ {self.valor:.2f}")
        print(f"Situação: {self.situacao}")

# teste
teste = OrdemServico("João Silva", "123456789", "Notebook", "Dell Inspiron", "Tela quebrada", 1500.00, StrSituacao.PENDENTE)
teste.exibir_informacoes()


# Atributos e metodos para serem implementados


# | numero: int                    |
# | cliente: str                   |
# | telefone: str                  |
# | equipamento: str               |
# | marca_modelo: str              |
# | descricao: str                 |
# | valor: float                   |
# | situacao: str                  |


# | alterar_situacao()             |
# | exibir_informacoes()           |
