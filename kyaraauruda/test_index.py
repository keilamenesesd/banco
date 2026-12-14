import unittest

from index import Banco, Card, Mediator, PinPad, ValidadorLuhn


class MedTeste(Mediator):
    def __init__(self):
        self.req = None

    def processar_transacao(self, cartao, val):
        self.req = (cartao, val)
        return True


class ValidadorFake:
    def validar(self, numero):
        return False


class TestLuhn(unittest.TestCase):
    def test_aceita_numero_valido(self):
        self.assertTrue(ValidadorLuhn().validar('4532015112830366'))

    def test_rejeita_numero_invalido(self):
        self.assertFalse(ValidadorLuhn().validar('4532015112830367'))

    def test_rejeita_numero_curto(self):
        self.assertFalse(ValidadorLuhn().validar('123'))


class TestBanco(unittest.TestCase):
    def test_cria_cartao_com_numero_valido(self):
        banco = Banco()
        cartao = banco.criar_cartao('Ana', 100.00)

        self.assertEqual(cartao.titular, 'Ana')
        self.assertEqual(len(cartao.numero), 16)
        self.assertTrue(ValidadorLuhn().validar(cartao.numero))
        self.assertIn(cartao, banco.cartoes)

    def test_aprova_pagamento_e_tira_do_saldo(self):
        banco = Banco()
        cartao = banco.criar_cartao('Ana', 100.00)

        self.assertTrue(banco.processar_transacao(cartao, 25.00))
        self.assertEqual(cartao.saldo, 75.00)

    def test_recusa_pagamento_sem_saldo(self):
        banco = Banco()
        cartao = banco.criar_cartao('Ana', 20.00)

        self.assertFalse(banco.processar_transacao(cartao, 25.00))
        self.assertEqual(cartao.saldo, 20.00)

    def test_recusa_cartao_nao_cadastrado(self):
        banco = Banco()
        cartao = Card('Bruno', numero='4532015112830366')

        self.assertFalse(banco.processar_transacao(cartao, 10.00))

    def test_aceita_validador_recebido(self):
        banco = Banco(validador=ValidadorFake())
        cartao = Card('Ana', numero='4532015112830366')
        banco.cadastrar_cartao(cartao)

        self.assertFalse(banco.processar_transacao(cartao, 10.00))


class TestPinPad(unittest.TestCase):
    def test_pede_pagamento_ao_mediator(self):
        med = MedTeste()
        cartao = Card('Ana', numero='4532015112830366')

        self.assertTrue(PinPad(med).pagar(cartao, 10.00))
        self.assertEqual(med.req, (cartao, 10.00))


if __name__ == '__main__':
    unittest.main()
