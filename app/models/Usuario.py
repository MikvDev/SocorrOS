class Usuario:

    def __init__(self, nome: str, email: str, senha_hash: str, cargo: str):

        self.id = None
        self.nome = nome
        self.email = email
        self.senha_hash = senha_hash
        self.cargo = cargo