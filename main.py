import os
import sys

from PySide6.QtCore import QFile, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QListWidgetItem, QMessageBox

from modelo.cooperativa import Cooperativa
from modelo.excecoes import CooperativaError
from modelo.peca import PecaPronta, SobEncomenda, moeda
from modelo.venda import Venda

PASTA = os.path.dirname(os.path.abspath(__file__))
PAGINA_INICIO, PAGINA_PECAS, PAGINA_VENDAS = 0, 1, 2


def carregar_janela():
    arquivo = QFile(os.path.join(PASTA, "telas", "janela_cooperativa.ui"))
    arquivo.open(QFile.ReadOnly)
    janela = QUiLoader().load(arquivo)
    arquivo.close()
    return janela


class ControleCooperativa:

    def __init__(self):
        self.coop = Cooperativa()
        self.janela = carregar_janela()
        self.venda = None
        
        self.paginas = self.janela.stk_paginas

        self.__configurar_visual()
        self.__ligar_botoes()

        ignoradas = self.coop.carregar_pecas()          
        self.venda = self.coop.nova_venda()
        self.atualizar_tudo()
        if ignoradas > 0:
            QMessageBox.warning(
                self.janela, "Atenção",
                f"{ignoradas} linha(s) do arquivo de peças estavam estragadas "
                "ou repetidas e foram ignoradas.")

    def __configurar_visual(self):
        j = self.janela
        caminho_logo = os.path.join(PASTA, "imagens", "logo.png")
        if os.path.exists(caminho_logo) and hasattr(j, "lbl_logo"):
            j.lbl_logo.setPixmap(QPixmap(caminho_logo))
        j.lbl_nome_cooperativa.setText(self.coop.nome_cooperativa)
        j.lbl_boas_vindas.setText(f"Bem-vindo(a) à Cooperativa {self.coop.nome_cooperativa}")
        j.cmb_pagamento.clear()                  
        j.cmb_pagamento.addItems(Venda.FORMAS_PAGAMENTO)
        j.spn_quantidade.setMinimum(1)
        j.spn_quantidade.setMaximum(999)
        j.spn_quantidade.setValue(1)
        j.spn_prazo.setMinimum(1)
        j.spn_prazo.setMaximum(365)

    def __ligar_botoes(self):
        j = self.janela
        j.btn_menu_inicio.clicked.connect(lambda: self.ir_para(PAGINA_INICIO))
        j.btn_menu_pecas.clicked.connect(lambda: self.ir_para(PAGINA_PECAS))
        j.btn_menu_vendas.clicked.connect(lambda: self.ir_para(PAGINA_VENDAS))
        j.btn_atalho_pecas.clicked.connect(lambda: self.ir_para(PAGINA_PECAS))
        j.btn_atalho_vendas.clicked.connect(lambda: self.ir_para(PAGINA_VENDAS))
        j.rad_pronta.toggled.connect(self.trocar_tipo)
        j.btn_cadastrar.clicked.connect(self.cadastrar_peca)
        j.txt_busca.textChanged.connect(self.atualizar_lista_pecas)
        j.btn_remover.clicked.connect(self.remover_peca)
        j.btn_adicionar_item.clicked.connect(self.adicionar_item)
        j.btn_remover_item.clicked.connect(self.remover_item)
        j.cmb_pagamento.currentIndexChanged.connect(self.mudar_pagamento)
        j.btn_finalizar.clicked.connect(self.finalizar_venda)
        j.btn_cancelar.clicked.connect(self.cancelar_venda)
        self.trocar_tipo()

    def ir_para(self, indice):
        self.paginas.setCurrentIndex(indice)

    def aviso(self, mensagem):
        QMessageBox.warning(self.janela, "Atenção", mensagem)

    def atualizar_tudo(self):
        self.atualizar_lista_pecas()
        self.atualizar_combo_pecas()
        self.atualizar_resumo()
        self.atualizar_venda()

    def atualizar_lista_pecas(self):
        j = self.janela
        texto = j.txt_busca.text()
        pecas = self.coop.buscar_por_nome(texto) if texto.strip() else self.coop.listar_pecas()
        j.lst_pecas.clear()
        for peca in pecas:
            item = QListWidgetItem(str(peca))
            item.setData(Qt.UserRole, peca.get_codigo())
            j.lst_pecas.addItem(item)

    def atualizar_combo_pecas(self):
        j = self.janela
        codigo_atual = j.cmb_peca.currentData()
        j.cmb_peca.clear()
        for peca in self.coop.listar_pecas():
            j.cmb_peca.addItem(
                f"{peca.get_codigo()} - {peca.get_nome()} ({moeda(peca.get_preco())})",
                peca.get_codigo())
        posicao = j.cmb_peca.findData(codigo_atual)
        if posicao >= 0:
            j.cmb_peca.setCurrentIndex(posicao)

    def atualizar_resumo(self):
        j = self.janela
        total = moeda(self.coop.total_vendido())
        j.lbl_qtd_pecas.setText(str(len(self.coop.listar_pecas())))
        j.lbl_qtd_vendas.setText(str(self.coop.qtd_vendas()))
        j.lbl_total_vendido_inicio.setText(total)
        if hasattr(j, "lbl_total_vendido"):
            j.lbl_total_vendido.setText(f"Total vendido: {total}")

    def atualizar_venda(self):
        j = self.janela
        j.lst_itens.clear()
        for item in self.venda.itens:
            linha = QListWidgetItem(
                f"{item.quantidade}x {item.peca.get_nome()} - {moeda(item.subtotal())}")
            linha.setToolTip(str(item))
            j.lst_itens.addItem(linha)
        j.lbl_total.setText(f"Total a pagar agora: {moeda(self.venda.a_pagar_agora())}")
        j.lbl_saldo.setText(f"Saldo na entrega: {moeda(self.venda.saldo_na_entrega())}")

    def trocar_tipo(self):
        self.janela.spn_prazo.setEnabled(self.janela.rad_encomenda.isChecked())

    def cadastrar_peca(self):
        j = self.janela
        codigo = j.txt_codigo.text().strip()
        nome = j.txt_nome.text().strip()
        artesao = j.txt_artesao.text().strip()
        texto_preco = j.txt_preco.text().strip()
        if not (codigo and nome and artesao and texto_preco):
            self.aviso("Preencha código, nome, preço e artesão.")
            return
        try:
            preco = float(texto_preco.replace(",", "."))
        except ValueError:
            self.aviso("O preço precisa ser um número (ex.: 180,00).")
            return
        try:
            if j.rad_encomenda.isChecked():
                peca = SobEncomenda(codigo, nome, preco, artesao, j.spn_prazo.value())
            else:
                peca = PecaPronta(codigo, nome, preco, artesao)
            self.coop.cadastrar_peca(peca)
        except CooperativaError as erro:
            self.aviso(str(erro))
            return
        for campo in (j.txt_codigo, j.txt_nome, j.txt_preco, j.txt_artesao):
            campo.clear()
        j.txt_codigo.setFocus()
        self.atualizar_tudo()

    def remover_peca(self):
        item = self.janela.lst_pecas.currentItem()
        if item is None:
            self.aviso("Selecione uma peça na lista para remover.")
            return
        codigo = item.data(Qt.UserRole)
        resposta = QMessageBox.question(
            self.janela, "Remover peça", f"Remover a peça {item.text()}?")
        if resposta != QMessageBox.Yes:
            return
        try:
            self.coop.remover_peca(codigo)
        except CooperativaError as erro:
            self.aviso(str(erro))
            return
        self.atualizar_tudo()

    def adicionar_item(self):
        j = self.janela
        codigo = j.cmb_peca.currentData()
        if codigo is None:
            self.aviso("Cadastre uma peça antes de montar a venda.")
            return
        try:
            peca = self.coop.buscar_peca(codigo)
            self.venda.adicionar_item(peca, j.spn_quantidade.value())
        except CooperativaError as erro:
            self.aviso(str(erro))
            return
        j.spn_quantidade.setValue(1)
        self.atualizar_venda()

    def remover_item(self):
        posicao = self.janela.lst_itens.currentRow()
        if posicao < 0:
            self.aviso("Selecione um item da venda para remover.")
            return
        try:
            self.venda.remover_item(posicao)
        except CooperativaError as erro:
            self.aviso(str(erro))
            return
        self.atualizar_venda()

    def mudar_pagamento(self):
        try:
            self.venda.definir_pagamento(self.janela.cmb_pagamento.currentText())
        except CooperativaError as erro:
            self.aviso(str(erro))
        self.atualizar_venda()

    def nova_venda(self):
        self.venda = self.coop.nova_venda()
        self.janela.cmb_pagamento.blockSignals(True)
        self.janela.cmb_pagamento.setCurrentIndex(0)
        self.janela.cmb_pagamento.blockSignals(False)
        self.janela.spn_quantidade.setValue(1)

    def finalizar_venda(self):
        try:
            self.coop.registrar_venda(self.venda)
        except CooperativaError as erro:
            self.aviso(str(erro))
            return
        QMessageBox.information(
            self.janela, "Venda registrada",
            f"Venda nº {self.venda.numero} registrada!\n"
            f"Pago agora: {moeda(self.venda.a_pagar_agora())}\n"
            f"Saldo na entrega: {moeda(self.venda.saldo_na_entrega())}")
        self.nova_venda()
        self.atualizar_tudo()

    def cancelar_venda(self):
        self.nova_venda()
        self.atualizar_venda()


def main():
    app = QApplication(sys.argv)
    controle = ControleCooperativa()
    controle.janela.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
