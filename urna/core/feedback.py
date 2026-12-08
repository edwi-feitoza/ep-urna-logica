"""Resposta padrão das jogadas.

Toda ação do jogador devolve uma `Resposta`: se foi aceita, o tipo de retorno
(para a interface escolher cor/formato) é a mensagem em portugues pronta para
exibir.

Os quatro tipos correspondem as cores do feedback descritas no enunciado:
`ok` (jogada aceita), `aviso` (aceita, mas com ressalva), `erro` (jogada
recusada) e `sucesso` (condição de vitoria atingida).

A seção 6.4 exige que uma jogada inválida explique o motivo e não corrompa
dados. Por isso a recusa e sempre um `Resposta` de tipo `erro` com mensagem,
nunca uma exceção.
"""

from __future__ import annotations

from dataclasses import dataclass, field

TIPO_OK = "ok"
TIPO_AVISO = "aviso"
TIPO_ERRO = "erro"
TIPO_SUCESSO = "sucesso"

TIPOS = (TIPO_OK, TIPO_AVISO, TIPO_ERRO, TIPO_SUCESSO)


@dataclass(frozen=True, slots=True)
class Resposta:
    """Resultado de uma jogada ou de um passo do jogo."""

    ok: bool
    tipo: str
    mensagem: str
    dados: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.tipo not in TIPOS:
            raise ValueError(f"tipo de resposta inválido: {self.tipo!r}")

    def __bool__(self) -> bool:
        return self.ok

    @classmethod
    def sucesso(cls, mensagem: str, **dados) -> "Resposta":
        return cls(True, TIPO_SUCESSO, mensagem, dados)

    @classmethod
    def aceita(cls, mensagem: str, **dados) -> "Resposta":
        return cls(True, TIPO_OK, mensagem, dados)

    @classmethod
    def aviso(cls, mensagem: str, **dados) -> "Resposta":
        return cls(True, TIPO_AVISO, mensagem, dados)

    @classmethod
    def recusa(cls, mensagem: str, **dados) -> "Resposta":
        return cls(False, TIPO_ERRO, mensagem, dados)
