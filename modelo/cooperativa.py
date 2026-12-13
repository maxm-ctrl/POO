import os

from modelo.excecoes import (
    PecaDuplicadaError,
    PecaNaoEncontradaError,
    VendaVaziaError,
    CooperativaError,
)
from modelo.peca import PecaPronta, SobEncomenda
from modelo.venda import Venda

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Cooperativa:
    def __init__(self, nome_cooperativa="Mãos do Potengi",
                 arquivo_pecas=None, arquivo_vendas=None):
        self.nome_cooperativa = nome_cooperativa
        self.arquivo_pecas = arquivo_pecas or os.path.join(PASTA, "pecas.txt")
        self.arquivo_vendas = arquivo_vendas or os.path.join(PASTA, "vendas.txt")
        self.__pecas = {}
        self.vendas = []
        self.linhas_ignoradas = 0

    def cadastrar_peca(self, peca):
        if peca.get_codigo() in self.__pecas:
            raise PecaDuplicadaError(peca.get_codigo())
        self.__pecas[peca.get_codigo()] = peca
        self.salvar_pecas()

    def buscar_peca(self, codigo):
        if codigo not in self.__pecas:
            raise PecaNaoEncontradaError(codigo)
        return self.__pecas[codigo]

    def remover_peca(self, codigo):
        if codigo not in self.__pecas:
            raise PecaNaoEncontradaError(codigo)
        del self.__pecas[codigo]
        self.salvar_pecas()

    def listar_pecas(self):
        return list(self.__pecas.values())

    def buscar_por_nome(self, texto):
        texto = texto.strip().lower()
        return [p for p in self.__pecas.values() if texto in p.get_nome().lower()]

    def nova_venda(self):
        return Venda(self.qtd_vendas() + 1)

    def registrar_venda(self, venda):
        if len(venda.itens) == 0:
            raise VendaVaziaError()
        self.vendas.append(venda)
        self.salvar_venda(venda)

    def __linhas_vendas(self):
        try:
            with open(self.arquivo_vendas, "r", encoding="utf-8") as arq:
                return [l.strip() for l in arq if l.strip() != ""]
        except FileNotFoundError:
            return []

    def qtd_vendas(self):
        return len(self.__linhas_vendas())

    def total_vendido(self):
        total = 0.0
        for linha in self.__linhas_vendas():
            campos = linha.split(";")
            try:
                total += float(campos[4])
            except (IndexError, ValueError):
                pass
        return round(total, 2)

    def salvar_pecas(self):
        with open(self.arquivo_pecas, "w", encoding="utf-8") as arq:
            for peca in self.__pecas.values():
                arq.write(peca.para_linha() + "\n")

    def carregar_pecas(self):
        self.__pecas = {}
        self.linhas_ignoradas = 0
        codigos_lidos = set()
        try:
            with open(self.arquivo_pecas, "r", encoding="utf-8") as arq:
                for linha in arq:
                    linha = linha.strip()
                    if linha == "":
                        continue
                    try:
                        peca = self.__ler_linha(linha.split(";"))
                    except (CooperativaError, ValueError, IndexError):
                        self.linhas_ignoradas += 1
                        continue
                    if peca.get_codigo() in codigos_lidos:
                        self.linhas_ignoradas += 1
                        continue
                    codigos_lidos.add(peca.get_codigo())
                    self.__pecas[peca.get_codigo()] = peca
        except FileNotFoundError:
            pass
        return self.linhas_ignoradas

    @staticmethod
    def __ler_linha(campos):
        codigo, nome, preco, artesao, tipo = campos[:5]
        preco = float(preco)
        if tipo == "pronta" and len(campos) == 5:
            return PecaPronta(codigo, nome, preco, artesao)
        if tipo == "encomenda" and len(campos) == 6:
            return SobEncomenda(codigo, nome, preco, artesao, int(campos[5]))
        raise ValueError("linha estragada")

    def salvar_venda(self, venda):
        with open(self.arquivo_vendas, "a", encoding="utf-8") as arq:
            arq.write(venda.para_linha() + "\n")
