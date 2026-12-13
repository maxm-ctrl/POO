import math
from abc import ABC, abstractmethod

from modelo.excecoes import (
    ValorInvalidoError,
    QuantidadeInvalidaError,
    PrazoInvalidoError,
)

def moeda(valor):
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"

def _texto_valido(texto):
    if not isinstance(texto, str) or texto.strip() == "" or ";" in texto:
        raise ValorInvalidoError(texto)
    return texto.strip()

class Peca(ABC):

    def __init__(self, codigo, nome, preco, artesao):
        self.__codigo = _texto_valido(codigo)
        self.__nome = _texto_valido(nome)
        self.__artesao = _texto_valido(artesao)
        self.__preco = 0.0
        self.set_preco(preco)

    def get_codigo(self):
        return self.__codigo

    def get_nome(self):
        return self.__nome

    def get_preco(self):
        return self.__preco

    def get_artesao(self):
        return self.__artesao

    def set_preco(self, novo):
        if (isinstance(novo, bool) or not isinstance(novo, (int, float))
                or not math.isfinite(novo) or novo <= 0):
            raise ValorInvalidoError(novo)
        self.__preco = float(novo)

    def calcular_valor(self, q):
        if isinstance(q, bool) or not isinstance(q, int) or q < 1:
            raise QuantidadeInvalidaError(q)
        return round(self.__preco * q, 2)

    @abstractmethod
    def valor_agora(self, q):
        raise NotImplementedError

    @abstractmethod
    def tipo(self):
        raise NotImplementedError

    def para_linha(self):
        return (f"{self.__codigo};{self.__nome};{self.__preco};"
                f"{self.__artesao};{self.tipo()}")

    def __str__(self):
        return (f"{self.__codigo} - {self.__nome} ({self.__artesao}) - "
                f"{moeda(self.__preco)} [{self.tipo()}]")

class PecaPronta(Peca):

    def valor_agora(self, q):
        return self.calcular_valor(q)

    def tipo(self):
        return "pronta"

class SobEncomenda(Peca):

    SINAL = 0.30

    def __init__(self, codigo, nome, preco, artesao, prazo_dias):
        super().__init__(codigo, nome, preco, artesao)
        if (isinstance(prazo_dias, bool) or not isinstance(prazo_dias, int)
                or prazo_dias <= 0):
            raise PrazoInvalidoError(prazo_dias, self.get_nome())
        self.__prazo_dias = prazo_dias

    def get_prazo_dias(self):
        return self.__prazo_dias

    def valor_agora(self, q):
        return round(self.calcular_valor(q) * SobEncomenda.SINAL, 2)

    def tipo(self):
        return "encomenda"

    def para_linha(self):
        return f"{super().para_linha()};{self.__prazo_dias}"

    def __str__(self):
        return f"{super().__str__()} - prazo: {self.__prazo_dias} dias"
