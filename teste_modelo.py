import os

from modelo.cooperativa import Cooperativa
from modelo.excecoes import (
    CooperativaError, ValorInvalidoError, QuantidadeInvalidaError,
    PrazoInvalidoError, PecaDuplicadaError, PecaNaoEncontradaError,
    VendaVaziaError,
)
from modelo.peca import Peca, PecaPronta, SobEncomenda, moeda

ARQ_PECAS = "teste_pecas.txt"
ARQ_VENDAS = "teste_vendas.txt"

def titulo(texto):
    print(f"\n=== {texto} ===")

def tentar(descricao, funcao, esperada):
    try:
        funcao()
    except esperada as erro:
        print(f"  [OK] {descricao}: {type(erro).__name__} -> {erro}")
    else:
        raise AssertionError(f"{descricao}: deveria lançar {esperada.__name__}")

def limpar():
    for arq in (ARQ_PECAS, ARQ_VENDAS):
        if os.path.exists(arq):
            os.remove(arq)

def testar_pecas():
    titulo("Peças: classe abstrata, herança e polimorfismo")
    tentar("Peca é abstrata", lambda: Peca("X", "x", 1, "y"), TypeError)

    rede = PecaPronta("A01", "Rede de dormir", 180.0, "Dona Socorro")
    bordado = SobEncomenda("A04", "Bordado personalizado", 120.0, "Seu Zé", 15)
    for peca in (rede, bordado):
        print(" ", peca)
        print("    tipo:", peca.tipo(), "| linha:", peca.para_linha())

    assert rede.calcular_valor(2) == 360.0
    assert rede.valor_agora(2) == 360.0
    assert bordado.calcular_valor(2) == 240.0
    assert bordado.valor_agora(2) == 72.0
    assert bordado.get_prazo_dias() == 15
    rede.set_preco(200)
    assert rede.get_preco() == 200.0
    print("  [OK] cálculos e set_preco")

    titulo("Exceções das peças")
    tentar("preço zero", lambda: PecaPronta("B1", "Pote", 0, "Ana"), ValorInvalidoError)
    tentar("preço negativo", lambda: rede.set_preco(-5), ValorInvalidoError)
    tentar("preço texto", lambda: rede.set_preco("abc"), ValorInvalidoError)
    tentar("quantidade 0", lambda: rede.calcular_valor(0), QuantidadeInvalidaError)
    tentar("quantidade fracionada", lambda: rede.calcular_valor(1.5), QuantidadeInvalidaError)
    tentar("prazo 0", lambda: SobEncomenda("B2", "Bordado personalizado", 50, "Ana", 0),
           PrazoInvalidoError)

def testar_venda():
    titulo("Venda: totais, desconto Pix e saldo na entrega")
    rede = PecaPronta("A01", "Rede de dormir", 180.0, "Dona Socorro")
    bordado = SobEncomenda("A04", "Bordado personalizado", 120.0, "Seu Zé", 15)

    from modelo.venda import Venda
    venda = Venda(6, "01/12/2026 11:40")
    venda.adicionar_item(rede, 1)
    venda.adicionar_item(bordado, 1)
    for item in venda.itens:
        print(" ", item)

    assert venda.total_bruto() == 300.0
    assert venda.a_pagar_agora() == 216.0
    assert venda.desconto() == 0.0
    assert venda.saldo_na_entrega() == 84.0

    venda.definir_pagamento("Pix")
    assert venda.desconto() == 10.8
    assert venda.a_pagar_agora() == 205.2
    assert venda.saldo_na_entrega() == 84.0
    assert venda.para_linha() == "6;01/12/2026 11:40;Pix;205.2;300.0;2"
    print("  [OK] linha do vendas.txt:", venda.para_linha())
    print("  [OK] total", moeda(venda.a_pagar_agora()), "| saldo", moeda(venda.saldo_na_entrega()))

    tentar("pagamento fora da tupla", lambda: venda.definir_pagamento("Boleto"),
           ValorInvalidoError)
    tentar("quantidade inválida no item", lambda: venda.adicionar_item(rede, 0),
           QuantidadeInvalidaError)
    venda.remover_item(0)
    assert len(venda.itens) == 1

def testar_cooperativa():
    limpar()
    titulo("Cooperativa: cadastro, busca e exceções")
    coop = Cooperativa(arquivo_pecas=ARQ_PECAS, arquivo_vendas=ARQ_VENDAS)
    coop.cadastrar_peca(PecaPronta("A01", "Rede de dormir", 180.0, "Dona Socorro"))
    coop.cadastrar_peca(PecaPronta("A02", "Toalha bordada", 45.5, "Dona Lia"))
    coop.cadastrar_peca(SobEncomenda("A04", "Bordado personalizado", 120.0, "Seu Zé", 15))

    tentar("código duplicado",
           lambda: coop.cadastrar_peca(PecaPronta("A01", "Outra", 10, "Ana")),
           PecaDuplicadaError)
    tentar("buscar código inexistente", lambda: coop.buscar_peca("ZZZ"),
           PecaNaoEncontradaError)
    tentar("remover código inexistente", lambda: coop.remover_peca("ZZZ"),
           PecaNaoEncontradaError)
    assert [p.get_codigo() for p in coop.buscar_por_nome("REDE")] == ["A01"]
    assert len(coop.listar_pecas()) == 3
    print("  [OK] busca por nome (sem diferenciar maiúsculas):",
          [p.get_nome() for p in coop.buscar_por_nome("bord")])

    titulo("Arquivos: salvar e carregar")
    print(open(ARQ_PECAS, encoding="utf-8").read().rstrip())
    outra = Cooperativa(arquivo_pecas=ARQ_PECAS, arquivo_vendas=ARQ_VENDAS)
    assert outra.carregar_pecas() == 0
    assert len(outra.listar_pecas()) == 3
    assert outra.buscar_peca("A04").get_prazo_dias() == 15
    assert outra.buscar_peca("A04").tipo() == "encomenda"
    print("  [OK] 3 peças recarregadas, com prazo")

    titulo("Vendas: registrar e ler o vendas.txt")
    assert coop.qtd_vendas() == 0 and coop.total_vendido() == 0
    tentar("venda vazia", lambda: coop.registrar_venda(coop.nova_venda()), VendaVaziaError)
    venda = coop.nova_venda()
    venda.adicionar_item(coop.buscar_peca("A01"), 1)
    venda.adicionar_item(coop.buscar_peca("A04"), 1)
    venda.definir_pagamento("Pix")
    coop.registrar_venda(venda)
    venda2 = coop.nova_venda()
    venda2.adicionar_item(coop.buscar_peca("A02"), 2)
    coop.registrar_venda(venda2)
    assert venda2.numero == 2
    assert coop.qtd_vendas() == 2
    assert coop.total_vendido() == 391.0
    print("  [OK] 2 vendas gravadas, total vendido:", moeda(coop.total_vendido()))

    titulo("Remover peça regrava o arquivo")
    coop.remover_peca("A02")
    outra.carregar_pecas()
    assert len(outra.listar_pecas()) == 2

    titulo("Sem pecas.txt (FileNotFoundError) não quebra")
    os.remove(ARQ_PECAS)
    vazia = Cooperativa(arquivo_pecas=ARQ_PECAS, arquivo_vendas=ARQ_VENDAS)
    assert vazia.carregar_pecas() == 0 and vazia.listar_pecas() == []
    print("  [OK] começou vazio, sem erro")

    titulo("Linhas estragadas e códigos repetidos são ignorados")
    with open(ARQ_PECAS, "w", encoding="utf-8") as arq:
        arq.write("A01;Rede de dormir;180.0;Dona Socorro;pronta\n")
        arq.write("A01;Repetida;10.0;Ana;pronta\n")
        arq.write("A05;Pote de barro;abc;Ana;pronta\n")
        arq.write("A06;Panela;30.0;Ana;outro\n")
        arq.write("A07;Bordado;50.0;Ana;encomenda\n")
        arq.write("A08;Bordado;50.0;Ana;encomenda;0\n")
        arq.write("A09;Vaso;60.0;Ana;encomenda;10\n")
    ignoradas = vazia.carregar_pecas()
    assert ignoradas == 5 and len(vazia.listar_pecas()) == 2
    print(f"  [OK] {ignoradas} linhas ignoradas, 2 peças carregadas")

if __name__ == "__main__":
    try:
        testar_pecas()
        testar_venda()
        testar_cooperativa()
        print("\nTodos os testes do modelo passaram!")
    except CooperativaError as erro:
        print("Erro inesperado:", erro)
    finally:
        limpar()
