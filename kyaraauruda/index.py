import random
from abc import ABC, abstractmethod


class Mediator(ABC):
    @abstractmethod
    def processar_transacao(self, cartao: 'Card', val: float) -> bool:
        pass


class ValidadorCartao(ABC):
    @abstractmethod
    def validar(self, numero: str) -> bool:
        pass


class ValidadorLuhn(ValidadorCartao):
    def validar(self, numero: str) -> bool:
        digs = [int(d) for d in str(numero) if d.isdigit()]
        if len(digs) < 12:
            return False

        soma = 0
        for idx, dig in enumerate(reversed(digs)):
            val = dig
            if idx % 2 == 1:
                val *= 2
                if val > 9:
                    val -= 9
            soma += val

        return soma % 10 == 0


class GeradorNumeroCartao:
    def gerar(self) -> str:
        base = [random.randint(0, 9) for _ in range(15)]
        soma = 0

        for idx, dig in enumerate(reversed(base)):
            val = dig
            if idx % 2 == 0:
                val *= 2
                if val > 9:
                    val -= 9
            soma += val

        dig_ver = (10 - (soma % 10)) % 10
        return ''.join(str(d) for d in base + [dig_ver])


class Card:
    def __init__(
        self,
        titular: str,
        saldo_inicial: float = 0.0,
        numero: str | None = None,
        gerador: GeradorNumeroCartao | None = None,
    ):
        self.titular = titular
        self.saldo = saldo_inicial
        gen = gerador or GeradorNumeroCartao()
        self.numero = numero if numero is not None else gen.gerar()


class EmissorCartao(ABC):
    @abstractmethod
    def criar_cartao(self, titular: str, saldo_inicial: float = 0.0) -> 'Card':
        pass


class Banco(Mediator, EmissorCartao):
    def __init__(
        self,
        validador: ValidadorCartao | None = None,
        gerador: GeradorNumeroCartao | None = None,
    ):
        self.cartoes: list[Card] = []
        self.validador = validador or ValidadorLuhn()
        self.gen = gerador or GeradorNumeroCartao()

    def cadastrar_cartao(self, cartao: Card):
        self.cartoes.append(cartao)

    def criar_cartao(self, titular: str, saldo_inicial: float = 0.0) -> Card:
        cartao = Card(titular, saldo_inicial=saldo_inicial, gerador=self.gen)
        self.cadastrar_cartao(cartao)
        return cartao

    def validar_cartao(self, cartao: Card) -> bool:
        if not self.validador.validar(cartao.numero):
            print(f'Banco: cartão {cartao.numero} inválido pelo algoritmo de Luhn.')
            return False

        if not any(c.numero == cartao.numero for c in self.cartoes):
            print(f'Banco: cartão {cartao.numero} não está cadastrado.')
            return False

        print(f'Banco: cartão {cartao.numero} validado com sucesso.')
        return True

    def processar_transacao(self, cartao: Card, val: float) -> bool:
        if not self.validar_cartao(cartao):
            print('Banco: transação recusada.')
            return False

        if cartao.saldo < val:
            print(f'Banco: saldo insuficiente. Saldo atual: R$ {cartao.saldo:.2f}.')
            return False

        cartao.saldo -= val
        print(f'Banco: transação aprovada para {cartao.titular}. Novo saldo: R$ {cartao.saldo:.2f}.')
        return True


class PinPad:
    def __init__(self, mediator: Mediator):
        self.mediator = mediator

    def pagar(self, cartao: Card, val: float) -> bool:
        print('PinPad: solicitando autorização ao mediator...')
        return self.mediator.processar_transacao(cartao, val)


class Cliente:
    def __init__(self, nome: str, banco: EmissorCartao):
        self.nome = nome
        self.banco = banco
        self.cartoes = []

    def criar_cartao(self, saldo_inicial: float = 0.0) -> Card:
        cartao = self.banco.criar_cartao(self.nome, saldo_inicial)
        self.cartoes.append(cartao)
        print(f'Cliente {self.nome}: cartão criado com saldo inicial de R$ {saldo_inicial:.2f}.')
        return cartao

    def escolher_cartao(self, idx: int) -> Card:
        return self.cartoes[idx]


if __name__ == '__main__':
    banco = Banco()
    pinpad = PinPad(banco)
    cliente = Cliente('Ana', banco)

    cartao1 = cliente.criar_cartao(500.00)
    cartao2 = cliente.criar_cartao(250.00)
    cartao3 = Card('Bruno', saldo_inicial=100.00)

    print(f'Cartão 1: {cartao1.numero} | Saldo: R$ {cartao1.saldo:.2f}')
    print(f'Cartão 2: {cartao2.numero} | Saldo: R$ {cartao2.saldo:.2f}')
    print(f'Cartão 3: {cartao3.numero} | Saldo: R$ {cartao3.saldo:.2f}')

    print('\nTransação 1:')
    pinpad.pagar(cartao1, 120.50)

    print('\nTransação 2:')
    pinpad.pagar(cartao3, 50.00)

    print('\nSaldo restante do cartão 1:', f'R$ {cartao1.saldo:.2f}')