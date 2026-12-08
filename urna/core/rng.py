"""Gerador pseudoaleatorio com semente (mulberry32).

`random.Random` do Python já aceita semente, mas implementar o gerador aqui
torna explicito um requisito do enunciado: os dados ficticios e o embaralhamento
precisam ser reproduzíveis. A mesma semente produz sempre a mesma sequência,
em qualquer maquina e em qualquer versão da linguagem, porque todas as
operações são inteiras de 32 bits mascaradas com `0xFFFFFFFF`.

O algoritmo e o mulberry32, de Tommy Ettinger (domínio público). A versão em
JavaScript e:

    function mulberry32(a) {
      return function () {
        a = (a + 0x6D2B79F5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }

Em Python o inteiro não transborda, então cada resultado de multiplicação e
mascarado com 0xFFFFFFFF para reproduzir a aritmetica de 32 bits. Os testes
`tests/test_rng.py` comparam este gerador com a saida do algoritmo original.
"""

from __future__ import annotations

MASCARA = 0xFFFFFFFF


class Rng:
    """Gerador determinista de floats em [0, 1)."""

    __slots__ = ("_estado",)

    def __init__(self, semente: int) -> None:
        self._estado = semente & MASCARA

    def __call__(self) -> float:
        """Próximo float em [0, 1), avançando o estado interno."""
        self._estado = (self._estado + 0x6D2B79F5) & MASCARA
        t = self._estado
        t = ((t ^ (t >> 15)) * (t | 1)) & MASCARA
        t = ((t + ((t ^ (t >> 7)) * 61)) & MASCARA) ^ t
        t &= MASCARA
        return ((t ^ (t >> 14)) & MASCARA) / 4294967296.0

    def inteiro(self, minimo: int, maximo: int) -> int:
        """Inteiro uniforme no intervalo fechado [mínimo, máximo]."""
        if maximo < minimo:
            raise ValueError(f"intervalo inválido: [{minimo}, {maximo}]")
        return minimo + int(self() * (maximo - minimo + 1))

    def escolher(self, sequencia):
        """Escolhe um elemento da sequência."""
        if len(sequencia) == 0:
            raise ValueError("não é possível escolher de uma sequência vazia")
        return sequencia[int(self() * len(sequencia))]


def criar_rng(semente: int) -> Rng:
    """Cria o gerador a partir de uma semente inteira."""
    return Rng(semente)
