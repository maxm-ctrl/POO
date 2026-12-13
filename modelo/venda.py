from datetime import datetime
from modelo.excecoes import ValorInvalidoError
from modelo.peca import moeda

class ItemVenda:

    def __init__(self, peca, quantidade):
        peca.calcular_valor(quantidade)
        self.peca = peca
        self.quantidade = quantidade

    def subtotal(self):
        return self.peca.calcular_valor(self.quantidade)

    def pagar_agora(self):

        return self.peca.valor_agora(self.quantidade)

    def __str__(self):
        return (f"{self.quantidade}x {self.peca.get_nome()} - "
                f"Subtotal: {moeda(self.subtotal())} "
                f"(agora: {moeda(self.pagar_agora())})")

class Venda:
    FORMAS_PAGAMENTO = ("Dinheiro", "Pix", "Cartão")
    DESCONTO_PIX = 0.05

    def __init__(self, numero, data=None):
        self.numero = numero
        self.data = data or datetime.now().strftime("%d/%m/%Y %H:%M")
        self.forma_pagamento = Venda.FORMAS_PAGAMENTO[0]
        self.itens = []

    def adicionar_item(self, peca, q):
        item = ItemVenda(peca, q)
        self.itens.append(item)
        return item

    def remover_item(self, posicao):
        if (isinstance(posicao, bool) or not isinstance(posicao, int)
                or not 0 <= posicao < len(self.itens)):
            raise ValorInvalidoError(posicao)
        return self.itens.pop(posicao)

    def definir_pagamento(self, forma):
        if forma not in Venda.FORMAS_PAGAMENTO:
            raise ValorInvalidoError(forma)
        self.forma_pagamento = forma

    def total_bruto(self):
        return round(sum(item.subtotal() for item in self.itens), 2)

    def __pago_agora_sem_desconto(self):
        return round(sum(item.pagar_agora() for item in self.itens), 2)

    def desconto(self):
        if self.forma_pagamento == "Pix":
            return round(self.__pago_agora_sem_desconto() * Venda.DESCONTO_PIX, 2)
        return 0.0

    def a_pagar_agora(self):
        return round(self.__pago_agora_sem_desconto() - self.desconto(), 2)

    def saldo_na_entrega(self):
        return round(self.total_bruto() - self.__pago_agora_sem_desconto(), 2)

    def para_linha(self):
        return (f"{self.numero};{self.data};{self.forma_pagamento};"
                f"{self.a_pagar_agora()};{self.total_bruto()};{len(self.itens)}")
