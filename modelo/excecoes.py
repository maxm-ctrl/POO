class CooperativaError(Exception):
    pass

class ValorInvalidoError(CooperativaError):

    def __init__(self, valor):
        self.valor = valor
        super().__init__(f"Valor inválido: {valor}")

class QuantidadeInvalidaError(CooperativaError):

    def __init__(self, quantidade):
        self.quantidade = quantidade
        super().__init__(f"Quantidade inválida: {quantidade}")

class PrazoInvalidoError(CooperativaError):

    def __init__(self, prazo, nome=None):
        self.prazo = prazo
        if nome:
            super().__init__(f"Prazo inválido para {nome}: {prazo}")
        else:
            super().__init__(f"Prazo inválido: {prazo}")

class PecaDuplicadaError(CooperativaError):

    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Já existe uma peça com o código {codigo}")

class PecaNaoEncontradaError(CooperativaError):

    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Peça não encontrada: {codigo}")

class VendaVaziaError(CooperativaError):

    def __init__(self):
        super().__init__("A venda está vazia: adicione pelo menos um item")
